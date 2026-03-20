<div align="center">

# 🔍 ImageInsight

**AI-powered image analysis toolkit — extract text, describe scenes, and structure data from any image.**

[![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![License](https://img.shields.io/badge/License-MIT-yellow?style=for-the-badge)](LICENSE)

---

Upload diagrams, charts, handwritten notes, or photos — and instantly get extracted text, AI descriptions, structured tables, or word-frequency analysis.

</div>

## ✨ Features

| Feature | Description |
|---|---|
| **📝 Text Extraction (OCR)** | Extracts readable text from printed or handwritten images using EasyOCR |
| **🔍 Image Description** | Generates natural-language descriptions via a cloud Vision Language Model |
| **📊 Auto-Structure** | Converts image data into structured tables or hierarchical bullet lists |
| **📈 Word Analysis** | Runs OCR + word-frequency analysis with a visual bar chart |
| **🔦 Keyword Highlighting** | Type keywords to instantly highlight them inside extracted text |
| **⬇ Download Output** | One-click download of any result as a `.txt` file |
| **📋 Processing History** | Keeps a timestamped log of every analysis you've run |
| **⚡ Demo Mode** | Returns sample outputs instantly — perfect for demos or low-spec machines |
| **🖼 Smart Resize** | Auto-resizes large images before OCR for faster processing |

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────┐
│              Frontend (HTML / CSS / JS)                  │
│         Dashboard UI  ·  Sidebar  ·  Cards Grid         │
└────────────────────────┬────────────────────────────────┘
                         │  /api/*
                         ▼
┌─────────────────────────────────────────────────────────┐
│                  FastAPI Server (Python)                 │
│                                                         │
│  /api/ocr ──────► TextExtractor (EasyOCR)               │
│  /api/describe ──► VisionAI  ──► Cloud VLM (Colab)      │
│  /api/structure ─► VisionAI  ──► Cloud VLM (Colab)      │
│  /api/analyze ──► OCR + TextAnalyzer (word frequency)   │
│                                                         │
│  Fallback: OCR + Ollama (local LLM)                     │
└─────────────────────────────────────────────────────────┘
```

---

## 📂 Project Structure

```
ImageInsight/
├── app/
│   ├── server.py                 # FastAPI app factory + lifecycle
│   ├── routes/
│   │   └── api.py                # All API endpoints (/api/*)
│   ├── services/
│   │   ├── ocr_engine.py         # EasyOCR text extraction
│   │   ├── vision_ai.py          # VLM describe + structure + fallback
│   │   ├── text_analyzer.py      # Word frequency + keyword search
│   │   └── image_processor.py    # Image resize / optimise
│   └── utils/
│       ├── config.py             # Settings + mock mode toggle
│       └── file_handler.py       # File I/O helpers
│
├── static/
│   ├── index.html                # Dashboard UI
│   ├── css/styles.css            # Indigo/violet dark theme
│   └── js/app.js                 # Frontend logic
│
├── data/                         # Uploaded images (gitignored)
├── run.py                        # Entry point — python run.py
├── requirements.txt
├── .gitignore
└── README.md
```

---

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| **Frontend** | HTML5, CSS3, Vanilla JS |
| **Backend** | Python 3.10+, FastAPI, Uvicorn |
| **OCR** | EasyOCR (CPU) |
| **Image Processing** | Pillow |
| **Local LLM (fallback)** | Ollama (`qwen2.5:1.5b`) |
| **Cloud VLM** | Qwen2.5-VL-3B on Google Colab (T4 GPU) via ngrok |

---

## 🚀 Getting Started

### Prerequisites

- [Python 3.10+](https://www.python.org/downloads/)
- [Ollama](https://ollama.com/) (optional — needed only for fallback mode)

### Installation

```bash
# Clone the repository
git clone https://github.com/Gbhanuteja22/ImageInsight.git
cd ImageInsight

# Create a virtual environment
python -m venv venv
source venv/bin/activate        # Linux / macOS
venv\Scripts\activate           # Windows

# Install dependencies
pip install -r requirements.txt
```

### Running the App

```bash
python run.py
```

Open **http://127.0.0.1:8000** in your browser.

> **Tip:** Enable **Demo Mode** from the sidebar to try the app without any AI backend — it returns sample outputs instantly.

---

### (Optional) Connect the Cloud VLM

1. Upload `vlm.ipynb` to [Google Colab](https://colab.research.google.com/) (select **T4 GPU** runtime).
2. Add your ngrok token in Colab Secrets as `NGROK_AUTH_TOKEN`.
3. Run all cells — copy the ngrok URL from the output.
4. Set the URL in `app/utils/config.py`:
   ```python
   VLM_ENDPOINT = "https://your-ngrok-url.ngrok-free.app/"
   ```
5. Restart the server.

---

## 📡 API Reference

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/` | Serves the dashboard UI |
| `POST` | `/api/ocr` | Extract text from an image |
| `POST` | `/api/describe` | Generate an AI description of an image |
| `POST` | `/api/structure` | Auto-structure image data (table / bullet list) |
| `POST` | `/api/analyze` | OCR + word frequency analysis |
| `GET` | `/api/history` | Retrieve processing history |
| `DELETE` | `/api/history` | Clear processing history |

---

## ⚙️ Configuration

All settings are in [`app/utils/config.py`](app/utils/config.py) and can be overridden via environment variables:

| Variable | Default | Description |
|---|---|---|
| `MOCK_MODE` | `false` | Enable demo mode (no OCR/VLM needed) |
| `OLLAMA_URL` | `http://localhost:11434` | Ollama server address |
| `LLM_MODEL` | `qwen2.5:1.5b` | Local fallback LLM model |
| `VLM_ENDPOINT` | *(ngrok URL)* | Cloud VLM endpoint |
| `MAX_IMAGE_WIDTH` | `1920` | Images wider than this are auto-resized |
| `JPEG_QUALITY` | `85` | Quality for resized JPEG images |

---

## 📸 Screenshots

> *Screenshots will be added after the first deployment.*

---

## 📄 License

This project is open source and available under the [MIT License](LICENSE).

---

<div align="center">
  <sub>Built with ❤️ by <a href="https://github.com/Gbhanuteja22">Gbhanuteja22</a></sub>
</div>
