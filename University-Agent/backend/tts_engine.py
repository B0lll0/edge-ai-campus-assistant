"""Offline Text-to-Speech synthesizer for local workstation and Raspberry Pi.

Supports (in priority order):
- Piper neural TTS (offline, Arabic ar_JO-kareem + English en_US-lessac voices) - the
  engine recommended in the project brief; runs on Windows and Raspberry Pi
- Windows built-in SAPI via PowerShell System.Speech (zero external dependencies)
- Linux / Raspberry Pi: piper or espeak-ng when installed
Returns WAV bytes for local audio playback when browser SpeechSynthesis is unavailable
or when offline server TTS is explicitly selected.
"""

from __future__ import annotations

import os
import platform
import re
import queue
import shutil
import subprocess
import tempfile
import threading
from collections import OrderedDict
from functools import lru_cache
from pathlib import Path
from typing import Dict, Optional, Tuple

from backend.config import PIPER_DIR, PIPER_VOICES


@lru_cache(maxsize=1)
def _find_piper() -> Optional[str]:
    if PIPER_DIR.exists():
        for name in ("piper.exe", "piper"):
            hits = sorted(PIPER_DIR.rglob(name))
            hits = [h for h in hits if h.is_file()]
            if hits:
                return str(hits[0])
    return shutil.which("piper")


def _piper_voice(lang: str) -> Optional[Path]:
    voice = PIPER_VOICES.get("ar" if lang.startswith("ar") else "en")
    return voice if voice and voice.exists() else None


class _PiperWorker:
    """One Piper process that stays alive with its voice already loaded.

    Starting piper.exe and loading the .onnx voice costs about 2 s on every call, so the
    process is started once and fed one line of text per request (``--output_dir`` mode:
    Piper writes a WAV file and prints its path).
    """

    def __init__(self, piper_bin: str, voice: Path, length_scale: str) -> None:
        self.cmd = [piper_bin, "--model", str(voice), "--output_dir", "", "--length_scale", length_scale, "--quiet"]
        self.cwd = str(Path(piper_bin).parent)
        self.out_dir = Path(tempfile.mkdtemp(prefix="piper_"))
        self.cmd[4] = str(self.out_dir)
        self.lock = threading.Lock()
        self.proc: Optional[subprocess.Popen] = None
        self.lines: "queue.Queue[str]" = queue.Queue()

    def _start(self) -> None:
        self.proc = subprocess.Popen(
            self.cmd,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            cwd=self.cwd,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
        )
        self.lines = queue.Queue()
        proc, lines = self.proc, self.lines

        def _reader() -> None:
            for raw in proc.stdout:  # type: ignore[union-attr]
                lines.put(raw.decode("utf-8", "replace").strip())

        threading.Thread(target=_reader, daemon=True).start()

    def _stop(self) -> None:
        if self.proc is not None:
            try:
                self.proc.kill()
            except Exception:
                pass
        self.proc = None

    def synthesize(self, text: str, timeout: float = 30.0) -> Optional[bytes]:
        one_line = " ".join(text.split())
        with self.lock:
            for _attempt in range(2):
                if self.proc is None or self.proc.poll() is not None:
                    self._start()
                try:
                    self.proc.stdin.write((one_line + "\n").encode("utf-8"))  # type: ignore[union-attr]
                    self.proc.stdin.flush()  # type: ignore[union-attr]
                    path = Path(self.lines.get(timeout=timeout))
                    data = path.read_bytes()
                    path.unlink(missing_ok=True)
                    if len(data) > 44:
                        return data
                except Exception:
                    self._stop()  # broken pipe or timeout: restart once
            return None


_WORKERS: Dict[Tuple[str, str], _PiperWorker] = {}
_WORKERS_LOCK = threading.Lock()
_CACHE: "OrderedDict[Tuple[str, str, str], bytes]" = OrderedDict()
_CACHE_MAX = 96


def _length_scale(rate: float) -> str:
    # length_scale > 1 = slower speech, < 1 = faster
    return f"{max(0.6, min(1.6, 1.0 / max(0.5, rate))):.2f}"


def _piper_worker(lang: str, rate: float) -> Optional[_PiperWorker]:
    piper_bin, voice = _find_piper(), _piper_voice(lang)
    if not piper_bin or not voice:
        return None
    key = (str(voice), _length_scale(rate))
    with _WORKERS_LOCK:
        if key not in _WORKERS:
            _WORKERS[key] = _PiperWorker(piper_bin, voice, key[1])
        return _WORKERS[key]


_PY_VOICES: Dict[str, object] = {}
_PY_LOCKS: Dict[str, threading.Lock] = {"ar": threading.Lock(), "en": threading.Lock()}
_PY_FAILED = False


def _synthesize_python_piper(text: str, lang: str, rate: float) -> Optional[bytes]:
    """In-process Piper (pip package piper-tts): the voice AND the Arabic diacritics (tashkeel)
    model stay in memory. piper.exe reloads the tashkeel model on every call, which costs
    ~1.1 s per Arabic phrase; in-process it is ~0.1-0.5 s."""
    global _PY_FAILED
    if _PY_FAILED:
        return None
    key = "ar" if lang.startswith("ar") else "en"
    voice_path = _piper_voice(key)
    if not voice_path:
        return None
    try:
        import io
        import wave

        from piper_tts import PiperVoice, SynthesisConfig  # type: ignore

        with _PY_LOCKS[key]:
            if key not in _PY_VOICES:
                _PY_VOICES[key] = PiperVoice.load(str(voice_path))
            buf = io.BytesIO()
            with wave.open(buf, "wb") as wav_file:
                _PY_VOICES[key].synthesize_wav(  # type: ignore[attr-defined]
                    text, wav_file, syn_config=SynthesisConfig(length_scale=float(_length_scale(rate)))
                )
        data = buf.getvalue()
        return data if len(data) > 44 else None
    except ImportError:
        _PY_FAILED = True  # package not installed: use piper.exe
        return None
    except Exception:
        return None


def _synthesize_piper_fast(text: str, lang: str, rate: float) -> Optional[bytes]:
    key = ("ar" if lang.startswith("ar") else "en", _length_scale(rate), text)
    if key in _CACHE:
        _CACHE.move_to_end(key)
        return _CACHE[key]
    data = _synthesize_python_piper(text, lang, rate)
    if not data:
        worker = _piper_worker(lang, rate)
        data = worker.synthesize(text) if worker else None
    if data:
        _CACHE[key] = data
        while len(_CACHE) > _CACHE_MAX:
            _CACHE.popitem(last=False)
    return data


def warm_up_piper() -> None:
    """Load both voices in the background when the app starts, so the first answer is fast."""

    def _run() -> None:
        for lang, text in (("en", "Hello."), ("ar", "أهلاً.")):
            try:
                _synthesize_piper_fast(text, lang, 1.0)
            except Exception:
                pass

    threading.Thread(target=_run, daemon=True).start()


def _synthesize_piper(text: str, lang: str, rate: float, wav_path: Path) -> bool:
    piper_bin, voice = _find_piper(), _piper_voice(lang)
    if not piper_bin or not voice:
        return False
    length_scale = _length_scale(rate)
    res = subprocess.run(
        [piper_bin, "--model", str(voice), "--output_file", str(wav_path), "--length_scale", length_scale],
        input=text.encode("utf-8"),
        capture_output=True,
        timeout=30,
        check=False,
        cwd=str(Path(piper_bin).parent),
    )
    return res.returncode == 0 and wav_path.exists() and wav_path.stat().st_size > 44


def get_tts_capabilities() -> Dict[str, object]:
    system = platform.system().lower()
    if _find_piper() and (_piper_voice("en") or _piper_voice("ar")):
        voices = [k for k in ("ar", "en") if _piper_voice(k)]
        return {"available": True, "engine": "piper", "voices": voices}
    if system == "windows":
        return {"available": True, "engine": "windows_sapi"}
    if shutil.which("espeak-ng") or shutil.which("espeak"):
        return {"available": True, "engine": "espeak"}
    return {"available": False, "engine": "browser_only"}


# Recently spoken pieces (the opening of every prepared answer is added at start-up), so a
# repeated answer starts playing in ~10 ms instead of the 0.2-0.5 s Piper needs.
_WAV_CACHE: "OrderedDict[Tuple[str, str, float], bytes]" = OrderedDict()
_WAV_CACHE_MAX = 600
_WAV_CACHE_LOCK = threading.Lock()

# Said at once when an answer needs the LLM and nothing is ready after ~0.7 s (see app.js).
THINKING_PHRASES = {"en": "One moment.", "ar": "لحظة واحدة."}


def first_speech_piece(text: str, arabic: bool) -> str:
    """Python copy of splitForSpeech(text)[0] in static/js/app.js (the piece played first)."""
    clean = re.sub(r"https?://\S+", "", text or "")
    clean = re.sub(r"[•*#_`]", " ", clean)
    clean = re.sub(r"\s+", " ", clean).strip()
    if not clean:
        return ""
    first = (re.findall(r"(?:[^.!?؟\n]|\.(?=\d))+[.!?؟]*", clean) or [clean])[0].strip()
    if len(first) > 140:
        cut = max(first.rfind("،", 0, 141), first.rfind(",", 0, 141), first.rfind(":", 0, 141), first.rfind(" ", 0, 141))
        first = first[: (cut + 1 if cut > 40 else 140)].strip()
    max_words = 5 if arabic else 8
    words = first.split(" ")
    if len(words) > max_words + 2:
        cut_at = max_words
        for i in range(2, max_words + 1):
            if re.search(r"[,،:;]$", words[i - 1]):
                cut_at = i
                break
        first = " ".join(words[:cut_at])
    return first


def prewarm_tts_cache(texts: "list[Tuple[str, str]]") -> None:
    """Synthesize (text, lang) pieces in the background so they are cached before anyone asks."""

    def _run() -> None:
        for text, lang in texts:
            try:
                synthesize_wav(text, lang=lang, rate=1.0)
            except Exception:
                pass

    threading.Thread(target=_run, daemon=True).start()


def synthesize_wav(text: str, lang: str = "en", rate: float = 1.0) -> Optional[bytes]:
    """Generate offline WAV audio bytes for the given text."""
    clean = " ".join((text or "").split()).strip()
    if not clean:
        return None
    clean = clean[:700]
    key = (clean, "ar" if lang.startswith("ar") else "en", round(float(rate), 2))
    with _WAV_CACHE_LOCK:
        hit = _WAV_CACHE.get(key)
        if hit is not None:
            _WAV_CACHE.move_to_end(key)
            return hit

    fast = _synthesize_piper_fast(clean, lang, rate)
    if fast:
        with _WAV_CACHE_LOCK:
            _WAV_CACHE[key] = fast
            while len(_WAV_CACHE) > _WAV_CACHE_MAX:
                _WAV_CACHE.popitem(last=False)
        return fast

    system = platform.system().lower()
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
        wav_path = Path(tmp.name)

    try:
        if _synthesize_piper(clean, lang, rate, wav_path):
            return wav_path.read_bytes()

        if system == "windows":
            sapi_rate = max(-5, min(5, int(round((rate - 1.0) * 6))))
            lang_prefix = "ar" if lang.startswith("ar") else "en"
            ps_script = (
                "Add-Type -AssemblyName System.Speech; "
                "$s = New-Object System.Speech.Synthesis.SpeechSynthesizer; "
                f"$s.Rate = {sapi_rate}; "
                f"$v = $s.GetInstalledVoices() | Where-Object {{ $_.VoiceInfo.Culture.TwoLetterISOLanguageName -eq '{lang_prefix}' }} | Select-Object -First 1; "
                "if ($v) { $s.SelectVoice($v.VoiceInfo.Name) }; "
                "$s.SetOutputToWaveFile($env:CAMPUS_TTS_OUT); "
                "$s.Speak($env:CAMPUS_TTS_TEXT); "
                "$s.Dispose();"
            )
            env = os.environ.copy()
            env["CAMPUS_TTS_OUT"] = str(wav_path)
            env["CAMPUS_TTS_TEXT"] = clean
            res = subprocess.run(
                ["powershell", "-NoProfile", "-Command", ps_script],
                env=env,
                capture_output=True,
                timeout=12,
                check=False,
            )
            if res.returncode == 0 and wav_path.exists() and wav_path.stat().st_size > 44:
                return wav_path.read_bytes()
            return None

        espeak_bin = shutil.which("espeak-ng") or shutil.which("espeak")
        if espeak_bin:
            voice = "ar" if lang.startswith("ar") else "en"
            wpm = str(max(110, min(240, int(165 * rate))))
            res = subprocess.run(
                [espeak_bin, "-v", voice, "-s", wpm, "-w", str(wav_path), clean],
                capture_output=True,
                timeout=10,
                check=False,
            )
            if res.returncode == 0 and wav_path.exists() and wav_path.stat().st_size > 44:
                return wav_path.read_bytes()
        return None
    except Exception:
        return None
    finally:
        try:
            wav_path.unlink(missing_ok=True)
        except Exception:
            pass
