# Edge AI Avatar Campus Assistant for New Student Onboarding
**An Offline LLM-Powered Voice Interactive System**

![Edge AI Avatar System Architecture](./assets/architecture_banner.png)

## 📦 Two Editions Included (Standard vs. Quantized & ESP32-Ready)

| Edition | Folder | Port | STT / TTS Stack | Live RAM | Verified Accuracy |
|---|---|---|---|---:|---|
| **Standard (Non-Quantized)** | [`University-Agent/`](./University-Agent) | `5050` | OpenBLAS Whisper `small-q8_0` · 24 kHz Damien Black Egyptian AR (284 clips) · Male Ryan EN | ~`1.0 GB` (XTTS on-demand) | **90/90 Q&A (100%)** · **24/24 STT (100%)** · **284/284 TTS** |
| **Quantized + ESP32-S3 Ready** | [`Quantized-Edge-AI-Campus/`](./Quantized-Edge-AI-Campus) | `5051` | OpenBLAS Whisper `small-q5_1` + lazy `tiny-q5_1` · 16 kHz Damien Black AR (284 clips, 60 s XTTS auto-unload) · INT8 Piper Ryan EN (`17.8 MB`) · ESP32 ADPCM (`6×` smaller) & chunked PCM endpoints | **`852–970 MB`** (**-79% to -82% RAM**) | **90/90 Q&A (100%)** · **24/24 STT (100%)** · **284/284 TTS** · **`1.10 s` avg** |

- **Before vs. After Word Report:** [`Quantized-Edge-AI-Campus/Jarvis_Before_After_Quantization_Report.docx`](./Quantized-Edge-AI-Campus/Jarvis_Before_After_Quantization_Report.docx)
- **Quantization Summary:** [`Quantized-Edge-AI-Campus/QUANTIZATION_REPORT.md`](./Quantized-Edge-AI-Campus/QUANTIZATION_REPORT.md)
- **Full Bilingual Evaluation Report:** [`University-Agent/tests/EDGE_AI_EVAL_REPORT.md`](./University-Agent/tests/EDGE_AI_EVAL_REPORT.md)

## 🚀 Download & Run Locally (New Users)

### What you need
* A Windows 10 / 11 PC with **8 GB RAM** or more (an NVIDIA GPU is optional; it makes answers faster)
* About **4 GB** of free disk space
* Internet **only during setup** (about 3 GB of downloads). After that, Jarvis runs fully offline.
* A microphone and speakers for voice, or just type your questions

### Option 1: Easy install (recommended)

1. Open the **Start menu**, type `PowerShell`, and open **Windows PowerShell**.
2. Copy this line, paste it into PowerShell, and press **Enter**:

   ```powershell
   irm https://raw.githubusercontent.com/B0lll0/edge-ai-campus-assistant/main/install.ps1 | iex
   ```

   *(Or click **Code → Download ZIP** above, unzip it, and double-click **`Install-Jarvis.cmd`**.)*
3. Wait for the 7 steps to finish (about 10 to 20 minutes, depending on your internet). The installer does the following:
   * Downloads the Jarvis app into `%USERPROFILE%\Jarvis`
   * Installs **Python 3.12** and **Ollama** if they are missing, then the Python packages
   * Downloads the AI models (`qwen2.5:1.5b-instruct-q4_K_M` and `nomic-embed-text`) and the offline speech tools: Whisper.cpp, and Piper voices for Arabic and English
   * Creates a **Jarvis** icon on the Desktop and in the Start menu
4. Double-click the **Jarvis** icon. A loading screen appears, and Jarvis opens in its own window after about 30 seconds.
5. Allow the **microphone** when asked. Then say **"Jarvis"** or tap **Speak**, and ask in Arabic or English.

To **update** later, run the same command again. Models you already downloaded are kept.
To **close** Jarvis, close its window; everything it started stops too.

### Option 2: Manual setup (for developers)

```powershell
# 1. Download the code
git clone https://github.com/B0lll0/edge-ai-campus-assistant.git
cd edge-ai-campus-assistant\University-Agent

# 2. Python environment (Python 3.10 - 3.14)
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt

# 3. AI models (install Ollama first: https://ollama.com/download)
ollama pull nomic-embed-text
ollama pull qwen2.5:1.5b-instruct-q4_K_M

# 4. Offline speech tools (Whisper.cpp + Piper voices, one time)
powershell -ExecutionPolicy Bypass -File scripts\setup_offline_speech.ps1

# 5. Run Jarvis
python app.py
```

Then open **http://127.0.0.1:5050/edge** in your browser (or http://127.0.0.1:5050/ for the admin studio).
To get the desktop icon after a manual setup, double-click `launcher\Jarvis.vbs`, or run the installer once.

### Troubleshooting
| Problem | Fix |
|---|---|
| `irm` is blocked or the script will not run | Use **Option 1** with the downloaded ZIP and `Install-Jarvis.cmd` |
| "Unable to connect" in the browser | The server is still starting. Wait about 30 s and refresh (the Jarvis icon waits for you) |
| Jarvis answers but does not speak | Check that **Mute** is off and the speakers are on; re-run the installer to restore the voices |
| No microphone | Allow the microphone in the Jarvis window, or type the question instead |
| `winget` not found | Install Python from https://www.python.org/downloads/ and Ollama from https://ollama.com/download, then run the installer again |

---

## Project Overview
This project is an intelligent, 100% offline, Edge AI-powered campus assistant designed to welcome and guide new students. Acting as a virtual receptionist, it understands student inquiries in both **voice and text (Egyptian Arabic & English)** and provides instant, grounded responses about admission, departments, schedules, campus facilities, and academic regulations without requiring an internet connection.

Unlike cloud-based chatbots, all AI inference runs locally on edge hardware (**Raspberry Pi 3/4/5**), ensuring student data privacy, low latency (**<2s**), and 24/7 availability.

---

## Problem Statement & Objectives
* **Problem:** First-batch students face a lack of guidance and overload administrative staff with repeated questions (*Where is my lecture hall? What are the required documents? What is the difference between departments?*).
* **Objectives:**
  1. Design an offline AI assistant using a quantized Large Language Model (LLM) running on edge hardware.
  2. Implement a multimodal interface supporting Voice-to-Text and Text-to-Voice interaction.
  3. Deliver accurate, context-aware answers using Retrieval-Augmented Generation (RAG) to prevent hallucinations.
  4. Deploy on a standalone, low-cost, low-power smart kiosk.

---

## System Architecture

### Hardware Layer
* **Main Edge Server:** Raspberry Pi 4B / 5 (8GB RAM)
* **Peripherals:** 7-inch Touch Display + USB Microphone & Speaker
* **Optional Distributed Nodes:** ESP32-S3 modules connected via MQTT

### Software Layer (Full Edge AI Stack)
* **Speech-to-Text (STT):** ``whisper.cpp`` (``tiny`` / ``base`` model) for offline Arabic & English transcription
* **LLM Brain:** ``qwen2.5:1.5b-instruct-q4_K_M`` (4-bit quantized, custom ``campus-assistant`` model via Ollama / ``llama.cpp``)
* **Knowledge Base (RAG):** Faculty bylaws, FAQs, and lecture materials embedded with ``nomic-embed-text`` inside a local **ChromaDB** vector store
* **Text-to-Speech (TTS):** Offline Arabic & English voice synthesis consuming sentence-level token streams
* **Interface:** Python Flask API & Kiosk Web UI

### End-to-End Workflow
``Student Asks (Voice/Text)`` → ``Whisper STT`` → ``ChromaDB RAG Search`` → ``Ollama LLM Generates Grounded Answer`` → ``TTS Voice + Touch Display``

---

## Key Features & Expected Outcomes
* **100% Offline & Privacy-Preserving:** Zero cloud API calls; student queries never leave the device.
* **Bilingual Multimodal Support:** Understands and responds in both Egyptian Arabic and English via voice or touch.
* **Low Latency (<2s):** Sentence-chunked HTTP streaming starts speaking immediately while remaining tokens generate.
* **Expected Outcomes:** Autonomous student onboarding at the faculty entrance, reducing administrative workload by ~60%.

---

## Repository Structure & Quick Start
* ``University-Agent/`` — **latest full kiosk app (Jarvis)**: Flask server, bilingual avatar kiosk UI, ChromaDB RAG + Qwen 2.5 streaming, Whisper.cpp STT, cached Piper TTS, campus wall-map wayfinding, prepared answers (fees, bus, admission papers), ESP32-S3 MQTT node, Windows launcher and latency benchmark. See [`University-Agent/README.md`](University-Agent/README.md)
* ``install.ps1`` / ``Install-Jarvis.cmd`` — one-command Windows installer (app, models, speech, Jarvis icon)
* ``campus_assistant/llm_server.py`` — Local Flask streaming API (``/health``, ``/ask_stream``, ``/chat``)
* ``campus_assistant/rag_inference.py`` — ChromaDB semantic search + sentence-level Ollama streaming
* ``campus_assistant/ingest_data.py`` — Recursive PDF/JSON/CSV/TXT chunker and ``nomic-embed-text`` indexer
* ``campus_assistant/Modelfile.txt`` — Custom ``campus-assistant`` guardrail & bilingual system prompt

### Run the original `campus_assistant` prototype (older, API only)
````bash
cd campus_assistant
pip install ollama chromadb flask pypdf requests
ollama pull nomic-embed-text
ollama pull qwen2.5:1.5b-instruct-q4_K_M
ollama create campus-assistant -f Modelfile.txt
python ingest_data.py
python llm_server.py
````
