# Quantized Edge AI Campus — Memory, Speed & ESP32-S3 Transfer Report

**Folder:** `E:\Quantized edge Ai campus` (`494.2 MB` total on disk)  
**Target:** Minimum laptop RAM & minimum Wi-Fi transfer latency to the ESP32-S3 hardware node while keeping **100% accuracy** across English & Arabic Q&A, STT, and TTS.

---

## 1. Before vs. After Laptop Footprint

| Component | Before (Standard Build) | After (`Quantized edge Ai campus`) | Savings |
|---|---|---|---|
| **`xtts_ar_server.py` (Nile-XTTS)** | `3,606 MB` RAM (stayed resident) | **`0 MB` RAM idle** (60 s auto-unload after caching) | **-3,606 MB RAM** |
| **Whisper Main STT (EN + AR)** | `ggml-small-q8_0.bin` (`252.2 MB`, `413 MB` RAM) | **`ggml-small-q5_1.bin`** (`181.3 MB`, **`331.5 MB` RAM**) | **-81 MB RAM / -71 MB disk** |
| **Whisper Wake Word** | `ggml-tiny.bin` FP16 (`74.1 MB`, `163 MB` RAM) | **`ggml-tiny-q5_1.bin`** (`30.7 MB`, **`117.9 MB` RAM**, lazy — **`0 MB`** on ESP32 PTT!) | **-45 to -163 MB RAM** |
| **Piper English TTS** | `en_US-ryan-medium.onnx` FP32 (`60.3 MB`) | **`en_US-ryan-medium-int8.onnx`** INT8 (`17.8 MB`, 17% faster) | **-42.5 MB (3.4× smaller)** |
| **Damien Black Arabic Cache (284 clips)** | 24 kHz 16-bit WAV (`94.2 MB`) | **16 kHz 16-bit WAV (`62.8 MB`)** — native ESP32 I2S rate | **-31.4 MB (-33%)** |
| **Unused Whisper Models Removed** | `large-v3-turbo-q5_0` + `base` (`688.5 MB`) | Removed | **-688.5 MB disk** |
| **Ollama LLM + Embeddings (GTX 1050)** | `qwen2.5:1.5b-instruct-q4_K_M` + `nomic-embed-text` (`1.38 GB` VRAM, `149 MB` RAM) | Kept 4-bit on GPU (`149 MB` RAM) | Optimal Arabic accuracy |
| **TOTAL SYSTEM RAM** | **`~4,660 MB` (4.66 GB)** | **`970 MB` (browser wake) / `852 MB` (ESP32 PTT)** | **-79% to -82% RAM** |

---

## 2. Verified Accuracy & Latency After Quantization

| Benchmark | Result | Pass Rate | Avg Latency | P95 Latency |
|---|---:|---:|---:|---:|
| **Bilingual Q&A + Anti-Hallucination (EN + AR)** | **90 / 90** | **100.0%** | **207 ms** | **355 ms** |
| **Bilingual STT (`ggml-small-q5_1.bin` + OpenBLAS)** | **24 / 24** (`14 EN`, `10 AR`) | **100.0%** | **884 ms** | **1,256 ms** |
| **Egyptian Arabic TTS (284 × 16 kHz Damien Black)** | **284 / 284** (`0` issues, `96.4 Hz` F0) | **100.0%** | **7 ms** | — |
| **English TTS (`en_US-ryan-medium-int8.onnx`)** | **6 / 6** | **100.0%** | **433 ms** (uncached) | — |

- **Combined Voice-to-Voice First Audio:** **`1.10 s`** avg (`884 + 207 + 7 ms`).

---

## 3. ESP32-S3 Low-Latency Transfer Endpoints (Ready for Step 2)

The server binds `0.0.0.0:5050` so any ESP32-S3 on the same local Wi-Fi / hotspot can connect directly to `http://<laptop-ip>:5050`:

| Endpoint | Purpose | Measured Size / Reduction |
|---|---|---|
| `POST /api/esp32/ask` | Compact JSON (`q`, `ans`, `spoken`, `lang`, `room`, `ms`) | **`731 B`** vs `2,840 B` (**3.9× smaller**) |
| `POST /api/esp32/tts?format=pcm16` | Raw 16 kHz 16-bit PCM chunked stream (`32 KB/s`) | Starts playing on ESP32 I2S in **< 50 ms** |
| `POST /api/esp32/tts?format=adpcm` | 16 kHz 4-bit IMA-ADPCM (`8 KB/s`, `ADPC` 15-byte header) | **`18.8 KB`** vs `113 KB` 24 kHz WAV (**6.0× smaller**) |
| `POST /api/esp32/voice?lang=ar&format=adpcm` | Single-hop voice: ESP32 uploads raw PCM/WAV/ADPCM mic audio → Laptop runs STT + Answer + TTS → returns ADPCM audio + metadata in headers | **`14.2 KB`** upload (< 10 ms over Wi-Fi), 1 TCP round-trip |
