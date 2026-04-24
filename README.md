# 🗂️ Media-to-Markdown Ingestion Pipeline

A local, zero-API-key pipeline that converts **any media type** — PDF, audio, video, image, or web page — into clean, structured **Markdown files**.

All processing runs entirely on your machine. No cloud services, no API keys, no data leaves your computer.

---

## ✨ Supported File Types

| Phase | Input Type | Extensions | Technology |
|-------|-----------|------------|------------|
| **Phase 1** | PDF Document | `.pdf` | pdfplumber |
| **Phase 2** | Audio File | `.mp3` `.wav` `.m4a` `.ogg` | OpenAI Whisper (local) |
| **Phase 3** | Video File | `.mp4` `.mov` `.avi` `.mkv` | moviepy + Whisper |
| **Phase 4** | Image / Screenshot | `.png` `.jpg` `.jpeg` `.tiff` `.bmp` | EasyOCR (local) |
| **Phase 5** | Web Page | `https://...` any URL | requests + BeautifulSoup |
| **Phase 6** | PowerPoint | `.ppt` `.pptx` | python-pptx |

---

## 📁 Project Structure

```
project/
├── main.py                        ← Pipeline entry point (run this)
├── requirements.txt               ← All Python dependencies
├── .env.example                   ← Environment variable template
├── README.md                      ← This file
│
├── extract/
│   ├── __init__.py
│   ├── base_extractor.py          ← Abstract base class for all extractors
│   ├── pdf_extractor.py           ← Phase 1: PDF → text (pdfplumber)
│   ├── audio_extractor.py         ← Phase 2: Audio → text (Whisper)
│   ├── video_extractor.py         ← Phase 3: Video → audio → text
│   ├── image_extractor.py         ← Phase 4: Image → text (EasyOCR)
│   ├── web_extractor.py           ← Phase 5: URL → text (BeautifulSoup)
│   └── pptx_extractor.py          ← Phase 6: PowerPoint → text
│
├── transform/
│   ├── __init__.py
│   ├── text_cleaner.py            ← Normalises raw text before conversion
│   └── markdown_converter.py      ← Converts cleaned text to Markdown
│
├── utils/
│   ├── __init__.py
│   ├── file_handler.py            ← File I/O, directory management
│   └── logger.py                  ← Dual-output logger (terminal + pipeline.log)
│
├── data/                          ← Drop your input files here
└── output/                        ← Markdown files are saved here
```

---

## 🚀 Installation

### 1. Clone / download the project

```bash
git clone <your-repo-url>
cd project
```

### 2. (Recommended) Create a virtual environment

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS / Linux
source venv/bin/activate
```

### 3. Install all dependencies

```bash
pip install -r requirements.txt
```

> **Note:** On first run, Whisper (~140 MB) and EasyOCR (~100 MB) will automatically download their model weights and cache them locally. Subsequent runs are instant.

### 4. (Optional) Set up environment variables

```bash
cp .env.example .env
# Edit .env if needed — no keys are required for Phase 1–6
```

### 5. Install Phase 6 dependency (PowerPoint)

```bash
# Phase 6: PowerPoint
pip install python-pptx
```

### 6. Install FFmpeg (required for audio/video phases)

FFmpeg must be installed separately as a system binary:

- **Windows:** Download from [ffmpeg.org](https://ffmpeg.org/download.html) and add to PATH
- **macOS:** `brew install ffmpeg`
- **Linux:** `sudo apt install ffmpeg`

---

## ▶️ How to Run

All commands are run from inside the `project/` directory.

### Phase 1 — PDF

```bash
python main.py brand.pdf
```

Place `brand.pdf` inside the `data/` folder first.  
Auto-detect mode (no argument) picks the first PDF in `data/`:

```bash
python main.py
```

**Expected output:**
```
🚀 Starting Media-to-Markdown Ingestion Pipeline...

📂 Input file detected: data/brand.pdf
📂 Input detected: brand.pdf (type: PDF)
   ✅ Page 1 extracted
   ✅ Page 2 extracted
🧹 Cleaning text...
✍️  Converting to Markdown...
💾 Saving output to: output/brand.md
🎉 Done! Markdown file saved at: output/brand.md
```

---

### Phase 2 — Audio

```bash
python main.py podcast.mp3
```

Place `podcast.mp3` inside the `data/` folder first.

**Expected output:**
```
🚀 Starting Media-to-Markdown Ingestion Pipeline...

📂 Input detected: podcast.mp3 (type: audio)
🎙️ Transcribing audio... (this may take a moment)
   Loading Whisper model: 'base'
   ✅ Transcription complete
🧹 Cleaning text...
✍️  Converting to Markdown...
💾 Saving output to: output/podcast.md
🎉 Done! Markdown file saved at: output/podcast.md
```

---

### Phase 3 — Video

```bash
python main.py lecture.mp4
```

Place `lecture.mp4` inside the `data/` folder first.

**Expected output:**
```
🚀 Starting Media-to-Markdown Ingestion Pipeline...

📂 Input detected: lecture.mp4 (type: video)
🎬 Extracting audio from video...
   ✅ Audio extracted to temp file
🎙️ Transcribing audio... (this may take a moment)
   Loading Whisper model: 'base'
   ✅ Transcription complete
🧹 Cleaning text...
✍️  Converting to Markdown...
💾 Saving output to: output/lecture.md
🎉 Done! Markdown file saved at: output/lecture.md
```

---

### Phase 4 — Image / Screenshot

```bash
python main.py screenshot.png
```

Place `screenshot.png` inside the `data/` folder first.

**Expected output:**
```
🚀 Starting Media-to-Markdown Ingestion Pipeline...

📂 Input detected: screenshot.png (type: image)
🔍 Running OCR on image...
   ✅ Text extracted
🧹 Cleaning text...
✍️  Converting to Markdown...
💾 Saving output to: output/screenshot.md
🎉 Done! Markdown file saved at: output/screenshot.md
```

---

### Phase 5 — Web Page / URL

```bash
python main.py https://openai.com
```

No file needed — just pass the full URL directly.

**Expected output:**
```
🚀 Starting Media-to-Markdown Ingestion Pipeline...

🌐 Input detected: https://openai.com (type: web)
🌐 Scraping web page...
   ✅ Page scraped successfully
🧹 Cleaning text...
✍️  Converting to Markdown...
💾 Saving output to: output/openai.md
🎉 Done! Markdown file saved at: output/openai.md
```

### Phase 6 — PowerPoint

```bash
# PowerPoint
python main.py presentation.pptx
```

Place `presentation.pptx` inside the `data/` folder first.

**Expected output:**
```
🚀 Starting Media-to-Markdown Ingestion Pipeline...

📂 Input detected: presentation.pptx (type: file)
📊 Extracting text from PowerPoint...
   ✅ Slide 1 extracted: Introduction
   ✅ Slide 2 extracted: Brand Colors
   ✅ Total 2 slides processed
🧹 Cleaning text...
✍️  Converting to Markdown...
💾 Saving output to: output/presentation.md
🎉 Done! Markdown file saved at: output/presentation.md
```

---

## 📋 Logs

Every run appends structured log entries to `pipeline.log` in the project root:

```
[2024-01-15 14:32:01] INFO - Starting pipeline for: podcast.mp3
[2024-01-15 14:32:45] INFO - Transcription complete
[2024-01-15 14:32:45] INFO - Saved: output/podcast.md
```

---

## ➕ How to Add a New Media Type

The pipeline is designed to be extended with minimal effort:

1. **Create a new extractor** in `extract/`:

```python
# extract/spreadsheet_extractor.py
from extract.base_extractor import BaseExtractor

class SpreadsheetExtractor(BaseExtractor):
    def extract(self, input_path: str) -> str:
        # your extraction logic here
        return "extracted text"
```

2. **Import it** in `main.py`:

```python
from extract.spreadsheet_extractor import SpreadsheetExtractor
```

3. **Add a routing block** in `get_extractor()` in `main.py`:

```python
elif ext in (".xlsx", ".csv"):
    return SpreadsheetExtractor()
```

4. **Add the library** to `requirements.txt`.

That's it — no other files need to change.

---

### Phase 6: PowerPoint (.ppt / .pptx)

Extracts text from PowerPoint files slide by slide using python-pptx library.

**How it works:**
1. Reads each slide using python-pptx
2. Extracts slide title and body text
3. Converts each slide to Markdown with slide numbers
4. Adds `---` separator between slides
5. Saves as `.md` file

**Example output:**
```markdown
## Slide 1: Introduction
Welcome to our brand guidelines

---

## Slide 2: Brand Colors
Primary: Blue #0033CC
Secondary: White #FFFFFF
```

---

## 🔧 Configuration

| Setting | Where | Default |
|---------|-------|---------|
| Whisper model size | `audio_extractor.py` → `MODEL_SIZE` | `"base"` |
| OCR languages | `image_extractor.py` → `OCR_LANGUAGES` | `["en"]` |
| Web request timeout | `web_extractor.py` → `REQUEST_TIMEOUT` | `10` seconds |
| Log file location | `utils/logger.py` → `LOG_FILE_PATH` | `pipeline.log` |
| Input folder | `utils/file_handler.py` → `DATA_DIR` | `data/` |
| Output folder | `utils/file_handler.py` → `OUTPUT_DIR` | `output/` |

### Whisper model sizes

| Model | Speed | Accuracy | RAM needed |
|-------|-------|----------|------------|
| `tiny` | Fastest | Lower | ~1 GB |
| `base` | Fast | Good ✅ | ~1 GB |
| `small` | Medium | Better | ~2 GB |
| `medium` | Slow | High | ~5 GB |
| `large` | Slowest | Best | ~10 GB |

---

## 📦 Dependencies Summary

```
pdfplumber       — PDF text extraction
python-dotenv    — .env file loading
openai-whisper   — Local audio/video transcription
moviepy          — Video audio extraction
ffmpeg-python    — Codec support for moviepy
easyocr          — Local image OCR
requests         — HTTP web page fetching
beautifulsoup4   — HTML parsing
python-pptx      — PowerPoint text extraction
```

---

## 🛠️ Troubleshooting

| Error | Likely Cause |
|-------|-------------|
| `No text in PPT` | File may have image-only slides with no text |

---

## 📄 License

MIT — free to use, modify, and distribute.
