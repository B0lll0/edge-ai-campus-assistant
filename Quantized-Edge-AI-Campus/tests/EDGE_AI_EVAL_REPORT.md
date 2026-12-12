# Jarvis Offline Edge AI — Full Bilingual Evaluation Report

**Generated:** 2026-12-11 13:02 UTC
**Runtime:** 100% Offline Local Edge Stack (`http://127.0.0.1:5050/edge`)

## 1. Active Offline Model Stack

| Subsystem | Engine & Model | Key Specs |
|---|---|---|
| **Speech-to-Text (EN + AR)** | `whisper.cpp` (OpenBLAS `b5907`) · `ggml-small-q8_0.bin` | 244M params, lossless 8-bit (`252 MB`), shared warm server |
| **Wake Word ("Jarvis")** | `whisper.cpp` · `ggml-tiny.bin` | 39M params (`75 MB`), always-listening local VAD |
| **Vector RAG Store** | Persistent ChromaDB (`247` vectors) | `nomic-embed-text` (768-dim via Ollama) + bilingual lexical fallback |
| **Local LLM** | Ollama · `qwen2.5:1.5b-instruct-q4_K_M` | Strict grounding & anti-hallucination guardrail (`_is_grounded`) |
| **Arabic TTS (Egyptian)** | Nile-XTTS (`Damien Black` male) + `en_US-ryan-medium` EN stitch | `284` pre-recorded 24 kHz clips + live auto-caching XTTS server |
| **English TTS** | Piper Neural TTS · `en_US-ryan-medium.onnx` | Male voice only (`22.05 kHz`), robotic Kareem & female Lessac removed |

## 2. Executive Summary

| Benchmark | Result | Pass Rate | Avg Latency | P95 Latency |
|---|---:|---:|---:|---:|
| **Bilingual Q&A + Anti-Hallucination (EN + AR)** | **90 / 90** | **100.0%** | **207.1 ms** | **354.9 ms** |
| **Bilingual Speech-to-Text (Whisper `small-q8_0`)** | **24 / 24** | **100.0%** | **884.2 ms** | **1256 ms** |
| **Arabic Egyptian TTS (`Damien Black` 24 kHz)** | **284 clips** (`0` issues) | **100%** | **7.2 ms** | — |
| **English Male TTS (`en_US-ryan-medium`)** | **6 / 6** | **100%** | **433.3 ms** | — |

**Combined End-to-End Voice-to-Voice First Audio:** `1098 ms` avg (well under the `2,000 ms` target).

## 3. Bilingual Q&A Breakdown by Category

| Category | Passed | Accuracy | Avg Latency |
|---|---:|---:|---:|
| `faculties` | 6 / 6 | 100.0% | 202 ms |
| `tuition` | 16 / 16 | 100.0% | 161 ms |
| `rooms` | 22 / 22 | 100.0% | 155 ms |
| `services` | 12 / 12 | 100.0% | 235 ms |
| `rules` | 18 / 18 | 100.0% | 257 ms |
| `dialog` | 6 / 6 | 100.0% | 163 ms |
| `guardrail` | 10 / 10 | 100.0% | 301 ms |

## 4. Speech-to-Text (EN + Egyptian Arabic) Results

- **English Spoken → Whisper `small-q8_0` → `/api/ask` End-to-End:** **14 / 14**
- **Real Damien Black Egyptian Arabic Audio → Whisper `small-q8_0`:** **10 / 10**
- **Latency:** avg `884.2 ms`, median `853.5 ms`, p95 `1256 ms`

## 5. Text-to-Speech Voice Consistency Audit

- **Recorded Damien Black Egyptian Arabic Library:** `284` clips (`34.3 min` of studio-normalized audio)
- **Male Pitch Consistency:** median F0 = `96.4 Hz` (target male baritone range `95–148 Hz`), median RMS = `0.135`
- **Quality Issues (pitch drift / duration / sample rate):** `0`
- **Installed Piper Voices:** `en_US-ryan-medium-int8.onnx` (old slow `ar_JO-kareem-medium` and female `en_US-lessac-medium` deleted)
