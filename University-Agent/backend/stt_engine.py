"""Offline Speech-to-Text with Whisper.cpp (tiny / base models).

The browser records the student's voice, converts it to a 16 kHz mono WAV file and
posts it to /api/stt. This module hands that WAV to the local `whisper-cli` program
(the official whisper.cpp command-line tool) and returns the recognised text.
No audio ever leaves the device.

Install (done by scripts/setup_offline_speech.ps1 on Windows or
scripts/deploy_raspberry_pi.sh on the Pi):
    tools/whisper/whisper-cli(.exe)       <- whisper.cpp binary
    tools/models/ggml-base.bin            <- 142 MB multilingual model (Arabic + English)
    tools/models/ggml-tiny.bin            <- 75 MB, faster, less accurate (Pi 3/4)
    tools/models/ggml-small-q5_1.bin      <- 182 MB, used for Arabic questions (base mishears
                                             Egyptian Arabic and spoken numbers badly)
"""

from __future__ import annotations

import os
import re
import shutil
import subprocess
import tempfile
import threading
import time
from pathlib import Path
from typing import Dict, Optional

import requests

from backend.campus_map import spoken_room_codes
from backend.config import TOOLS_DIR, WHISPER_BIN_DIR, WHISPER_MODEL

# A short Egyptian-Arabic / English prompt nudges Whisper toward campus vocabulary.
_INITIAL_PROMPT = {
    "ar": "سؤال طالب عن جامعة MSA: المصاريف، الكليات، القاعات، البوابة، شؤون الطلاب.",
    "en": "A student asks about MSA University: tuition fees, faculties, rooms, gates, student affairs.",
}


def _find_whisper_binary() -> Optional[str]:
    names = ["whisper-cli.exe", "whisper-cli", "main.exe", "main"]
    if WHISPER_BIN_DIR.exists():
        for name in names:
            hits = sorted(WHISPER_BIN_DIR.rglob(name))
            if hits:
                return str(hits[0])
    for name in ("whisper-cli", "whisper-cpp", "whisper.cpp"):
        found = shutil.which(name)
        if found:
            return found
    return None


def _find_model() -> Optional[Path]:
    if WHISPER_MODEL.exists():
        return WHISPER_MODEL
    for fallback in ("ggml-base.bin", "ggml-tiny.bin", "ggml-small.bin"):
        p = TOOLS_DIR / "models" / fallback
        if p.exists():
            return p
    return None


# Arabic questions use a bigger model when it is installed (WHISPER_AR_MODEL overrides).
ARABIC_MODEL = Path(os.environ.get("WHISPER_AR_MODEL", TOOLS_DIR / "models" / "ggml-small-q5_1.bin"))


def _arabic_model() -> Optional[Path]:
    return ARABIC_MODEL if ARABIC_MODEL.exists() else None


def get_stt_capabilities() -> Dict[str, object]:
    binary = _find_whisper_binary()
    model = _find_model()
    ar_model = _arabic_model()
    return {
        "available": bool(binary and model),
        "engine": "whisper.cpp" if binary else "missing",
        "model": model.name if model else None,
        "arabic_model": (ar_model or model).name if (ar_model or model) else None,
    }


_THREADS = str(max(2, min(8, (os.cpu_count() or 4))))
_SERVER_PORTS = {"base": 8178, "tiny": 8179, "small-q5_1": 8180}
_servers: Dict[str, subprocess.Popen] = {}
_servers_lock = threading.Lock()


# Egyptian-Arabic words Whisper small often misspells, for the key words the answer matcher
# needs (seen in tests/latency_benchmark.py): a misspelled key word sends a question that has
# a ready answer (~0.2 s) to the LLM (2-4 s) or to "not in my records".
_AR_FIXES = [
    # "فين شؤون الطلاب" heard as "في نشؤون" / "فينا جناح": the ن of فين glued to the next word
    (r"(^|\s)(?:في\s+ن|فينا\s+)(?=(?:شؤون|جناح|قاع|مكتب|مبن|مكان|الم))", r"\1فين "),
    (r"مساريف|مصارف(?=\s+(?:كلي|قلي|الكلي|الجامع))", "مصاريف"),
    (r"(^|\s)قلي(?=ة|ات)", r"\1كلي"),
    (r"(ال)?سيدل(?=ة)", lambda m: (m.group(1) or "") + "صيدل"),
    (r"الي?ن[ذظغز]ار", "الإنذار"),
    (r"الإ?كادي?مي", "الأكاديمي"),
    (r"(^|\s)(?:ل|ال)نش[تط]ة", r"\1الأنشطة"),
    (r"الحد\s+ال[يإا]?دن[اى]", "الحد الأدنى"),
    (r"\sكان\s*([؟?]?)\s*$", r" كام\1"),  # question ending "... كان" = "... كام" (how much)
]


def fix_arabic_transcript(text: str) -> str:
    if not text or not re.search(r"[؀-ۿ]", text):
        return text
    for pattern, repl in _AR_FIXES:
        text = re.sub(pattern, repl, text)
    return text


def _audio_ctx(wav_bytes: bytes, floor: int = 256) -> int:
    """Whisper normally encodes a full 30 s window (1500 frames, 50 per second) even for a
    2 s question. Encoding only the recorded length is 4-6x faster with the same words."""
    seconds = max(0.0, (len(wav_bytes) - 44) / (16000 * 2))
    # Floor of 256 frames for English: smaller windows made short questions less accurate
    # ("room E225" -> "Rumi 225"); 256 still runs in ~0.3 s on the laptop CPU. The Arabic
    # small model uses 192: same words on 10 test questions and ~0.25 s faster.
    return int(min(1500, max(floor, seconds * 50 + 64)))


def _server_url(size: str) -> str:
    return f"http://127.0.0.1:{_SERVER_PORTS[size]}"


def _server_alive(size: str) -> bool:
    try:
        requests.get(_server_url(size) + "/", timeout=0.5)
        return True
    except Exception:
        return False


def _ensure_server(size: str, wait_s: float = 20.0) -> bool:
    """Start whisper-server for this model once; it keeps the model loaded in memory."""
    if size not in _SERVER_PORTS:
        return False
    with _servers_lock:
        proc = _servers.get(size)
        if proc is not None and proc.poll() is None and _server_alive(size):
            return True
        if _server_alive(size):  # left running by an earlier app start: reuse it
            return True
        binary = _find_whisper_binary()
        model = TOOLS_DIR / "models" / f"ggml-{size}.bin"
        if not binary or not model.exists():
            return False
        server_bin = Path(binary).with_name("whisper-server.exe" if os.name == "nt" else "whisper-server")
        if not server_bin.exists():
            return False
        _servers[size] = subprocess.Popen(
            [str(server_bin), "-m", str(model), "--host", "127.0.0.1", "--port", str(_SERVER_PORTS[size]), "-t", _THREADS],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            cwd=str(server_bin.parent),
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
        )
        deadline = time.time() + wait_s
        while time.time() < deadline:
            if _server_alive(size):
                return True
            time.sleep(0.25)
        return False


def warm_up_whisper() -> None:
    """Load the base (English), tiny (wake word) and small (Arabic) models when the app starts."""
    sizes = ["base", "tiny"]
    ar_model = _arabic_model()
    if ar_model is not None:
        sizes.append(ar_model.stem.replace("ggml-", ""))
    for size in sizes:
        threading.Thread(target=_ensure_server, args=(size,), daemon=True).start()


def _transcribe_via_server(wav_bytes: bytes, lang: str, size: str, prompt: str) -> Optional[str]:
    if not _ensure_server(size, wait_s=8.0):
        return None
    data = {
        "language": lang,
        "response_format": "json",
        "temperature": "0.0",
        "audio_ctx": str(_audio_ctx(wav_bytes, 192 if lang.startswith("ar") and size.startswith("small") else 256)),
    }
    if prompt:
        data["prompt"] = prompt[:200]
    try:
        r = requests.post(
            _server_url(size) + "/inference",
            files={"file": ("speech.wav", wav_bytes, "audio/wav")},
            data=data,
            timeout=30,
        )
        if r.ok:
            return str(r.json().get("text", ""))
    except Exception:
        pass
    return None


def _clean_text(text: str) -> str:
    text = " ".join(line.strip() for line in (text or "").splitlines() if line.strip())
    # Whisper marks silence/noise like "[BLANK_AUDIO]" or "(music)"; treat those as empty.
    if not text or text.strip("[]() ").upper() in {"BLANK_AUDIO", "MUSIC", "NOISE", "SILENCE"}:
        return ""
    return text


def transcribe_wav(wav_bytes: bytes, lang: str = "auto", model_size: str = "", prompt: str = "") -> Dict[str, object]:
    """Transcribe a 16 kHz mono WAV. Returns {text, language, latency_ms, engine} or {error}.

    model_size: "tiny" or "base" to pick a specific Whisper model (the wake-word check uses the
    fast tiny model); prompt: optional hint text, e.g. "Jarvis" so the wake word is spelled right.
    """
    binary = _find_whisper_binary()
    model = _find_model()
    if model_size in {"tiny", "base"}:
        sized = TOOLS_DIR / "models" / f"ggml-{model_size}.bin"
        if sized.exists():
            model = sized
    elif not model_size and (lang or "").lower().startswith("ar") and _arabic_model() is not None:
        model = _arabic_model()
    if not binary or not model:
        return {"error": "Whisper.cpp is not installed. Run scripts/setup_offline_speech.ps1 (Windows) or deploy_raspberry_pi.sh."}
    if len(wav_bytes) < 1000:
        return {"error": "Recording was too short."}

    lang = (lang or "auto").lower()[:2]
    if lang not in {"ar", "en"}:
        lang = "auto"

    size = model.stem.replace("ggml-", "")
    # Measured with whisper-server + short audio_ctx: the English vocabulary prompt made
    # decoding slower (up to 6 s) and turned "room E225" into "Rumi 225", so only the
    # wake-word hint is passed here.
    hint = prompt
    started = time.perf_counter()
    served = _transcribe_via_server(wav_bytes, lang, size, hint) if size in _SERVER_PORTS else None
    if served is not None:
        text = spoken_room_codes(fix_arabic_transcript(_clean_text(served)))  # 'سي مية وحداشر' -> C111
        detected = "ar" if any("؀" <= ch <= "ۿ" for ch in text) else ("en" if text else lang)
        return {
            "text": text,
            "language": detected,
            "latency_ms": int((time.perf_counter() - started) * 1000),
            "engine": f"whisper.cpp server ({size})",
        }

    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
        tmp.write(wav_bytes)
        wav_path = Path(tmp.name)

    cmd = [
        binary,
        "-m", str(model),
        "-f", str(wav_path),
        "-l", lang,
        "-t", _THREADS,
        "-ac", str(_audio_ctx(wav_bytes)),
        "-nt",          # no timestamps, plain text only
        "-np",          # no progress / debug prints
    ]
    if prompt:
        cmd += ["--prompt", prompt[:200]]
    elif lang == "en":
        # Tested: the vocabulary prompt helps English, but makes the small models
        # return empty text for Arabic, so it is only used for English.
        cmd += ["--prompt", _INITIAL_PROMPT["en"]]
    started = time.perf_counter()
    try:
        res = subprocess.run(cmd, capture_output=True, timeout=60, check=False)
    except Exception as exc:  # pragma: no cover - depends on host
        wav_path.unlink(missing_ok=True)
        return {"error": f"Whisper.cpp failed to run: {exc}"}
    finally:
        latency_ms = int((time.perf_counter() - started) * 1000)
    wav_path.unlink(missing_ok=True)

    text = res.stdout.decode("utf-8", errors="ignore")
    text = " ".join(line.strip() for line in text.splitlines() if line.strip())
    # Whisper marks silence/noise like "[BLANK_AUDIO]" or "(music)"; treat those as empty.
    if not text or text.strip("[]() ").upper() in {"BLANK_AUDIO", "MUSIC", "NOISE", "SILENCE"}:
        return {"text": "", "language": lang, "latency_ms": latency_ms, "engine": "whisper.cpp"}
    if res.returncode != 0 and not text:
        return {"error": res.stderr.decode("utf-8", errors="ignore")[-400:] or "Whisper.cpp returned an error."}

    text = spoken_room_codes(fix_arabic_transcript(text))
    detected = "ar" if any("؀" <= ch <= "ۿ" for ch in text) else "en"
    return {
        "text": text,
        "language": detected,
        "latency_ms": latency_ms,
        "engine": f"whisper.cpp ({model.stem.replace('ggml-', '')})",
    }
