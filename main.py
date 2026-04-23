# main.py
# Entry point for the Media-to-Markdown Ingestion Pipeline.
#
# Execution flow:
#   Step 1: Detect the input file (from CLI arg or auto-detect in /data)
#   Step 2: Route to the correct extractor based on file extension
#   Step 3: Extract raw text content from the file
#   Step 4: Clean and convert the text to Markdown
#   Step 5: Save the Markdown output to /output
#
# Usage:
#   python main.py brand.pdf       # Process a specific file
#   python main.py                 # Auto-detect first PDF in /data

import sys
import os

# Load environment variables from .env file (if present)
from dotenv import load_dotenv
load_dotenv()

# Import pipeline components
from utils.file_handler import FileHandler
from extract.pdf_extractor import PDFExtractor
from transform.markdown_converter import MarkdownConverter

# Phase 2–5 extractors (new)
from extract.audio_extractor import AudioExtractor
from extract.video_extractor import VideoExtractor
from extract.image_extractor import ImageExtractor
from extract.web_extractor import WebExtractor

# Phase 6 extractor
from extract.pptx_extractor import PptxExtractor
from transform.text_cleaner import clean_text
from utils.logger import log_info, log_warning, log_error


# ---------------------------------------------------------------------------
# AUTO-DETECT INPUT
# Scans the /data folder for the first file whose extension is in the
# SUPPORTED_EXTENSIONS list and returns its path.  Called when the user
# runs `python main.py` with no CLI argument.
# ---------------------------------------------------------------------------
def auto_detect_input(data_folder="data"):
    SUPPORTED_EXTENSIONS = [
        '.pdf',
        '.mp3', '.wav', '.m4a', '.ogg',
        '.mp4', '.mov', '.avi', '.mkv',
        '.png', '.jpg', '.jpeg', '.tiff', '.bmp',
        '.ppt', '.pptx'
    ]

    if not os.path.exists(data_folder):
        os.makedirs(data_folder)
        print(f"📁 Created missing folder: {data_folder}/")
        print("❌ No input file found. Please drop a file into the data/ folder.")
        exit(1)

    for filename in os.listdir(data_folder):
        ext = os.path.splitext(filename)[1].lower()
        if ext in SUPPORTED_EXTENSIONS:
            detected_path = os.path.join(data_folder, filename)
            print(f"🔍 Auto-detected file: {detected_path}")
            return detected_path

    print("❌ No supported file found in data/ folder.")
    print("💡 Supported types: PDF, MP3, WAV, MP4, MOV, PNG, JPG, PPTX")
    exit(1)


# ---------------------------------------------------------------------------
# EXTRACTOR ROUTING TABLE
# Maps file extensions to their corresponding extractor classes.
# To add support for a new media type, simply add an entry here and create
# the matching extractor module inside the extract/ folder.
#
# Phase 1 : PDF   → PDFExtractor
# Phase 2 : Audio → AudioExtractor  (.mp3 .wav .m4a .ogg)
# Phase 3 : Video → VideoExtractor  (.mp4 .mov .avi .mkv)
# Phase 4 : Image → ImageExtractor  (.png .jpg .jpeg .tiff .bmp)
# Phase 5 : Web   → WebExtractor    (http:// or https:// URLs)
# ---------------------------------------------------------------------------
EXTRACTOR_REGISTRY = {
    ".pdf": PDFExtractor,
    # Phase 2–4 extensions are handled by the elif routing in get_extractor()
    # below, keeping the registry as the canonical Phase 1 reference.
}


def get_extractor(input_path: str):
    """
    Route the input to the correct extractor based on file extension or URL.

    Routing priority:
        1. URL (http/https)  → WebExtractor
        2. .pdf              → PDFExtractor   (Phase 1, registry-based)
        3. audio extensions  → AudioExtractor (Phase 2)
        4. video extensions  → VideoExtractor (Phase 3)
        5. image extensions  → ImageExtractor (Phase 4)
        6. anything else     → log error and exit

    Args:
        input_path (str): Path to the input file, or a full http/https URL.

    Returns:
        An instantiated extractor object with an .extract(input_path) method.
    """
    # Determine the file extension (empty string for URLs)
    _, ext = os.path.splitext(input_path)
    ext = ext.lower()

    # ------------------------------------------------------------------
    # Phase 1: PDF
    # ------------------------------------------------------------------
    if ext == ".pdf":
        return PDFExtractor(input_path)

    # ------------------------------------------------------------------
    # Phase 2: Audio
    # ------------------------------------------------------------------
    elif ext in (".mp3", ".wav", ".m4a", ".ogg"):
        return AudioExtractor()

    # ------------------------------------------------------------------
    # Phase 3: Video
    # ------------------------------------------------------------------
    elif ext in (".mp4", ".mov", ".avi", ".mkv"):
        return VideoExtractor()

    # ------------------------------------------------------------------
    # Phase 4: Image
    # ------------------------------------------------------------------
    elif ext in (".png", ".jpg", ".jpeg", ".tiff", ".bmp"):
        return ImageExtractor()

    # ------------------------------------------------------------------
    # Phase 5: Web URL
    # ------------------------------------------------------------------
    elif input_path.startswith("http://") or input_path.startswith("https://"):
        return WebExtractor()

    # ------------------------------------------------------------------
    # Phase 6: PowerPoint
    # ------------------------------------------------------------------
    elif ext in ('.ppt', '.pptx'):
        extractor = PptxExtractor()
        return extractor

    # ------------------------------------------------------------------
    # Unsupported type
    # ------------------------------------------------------------------
    else:
        log_error(
            f"Unsupported file type: '{ext or input_path}'. "
            "Supported: .pdf | .mp3 .wav .m4a .ogg | "
            ".mp4 .mov .avi .mkv | .png .jpg .jpeg .tiff .bmp | https://..."
        )
        sys.exit(1)


def main():
    """
    Main pipeline orchestrator. Runs all steps in sequence and prints
    progress to the terminal so the user can follow along.
    """
    print("🚀 Starting Media-to-Markdown Ingestion Pipeline...")
    print()

    # -----------------------------------------------------------------------
    # STEP 1: Detect the input source (file path or URL)
    # -----------------------------------------------------------------------
    # Always initialise FileHandler so /data and /output directories exist.
    file_handler = FileHandler()

    # Read optional CLI argument — could be a filename, a full path, or a URL
    cli_arg = sys.argv[1] if len(sys.argv) > 1 else None

    # ------------------------------------------------------------------
    # Routing for STEP 1:
    #
    # Case A — URL (http/https): use the URL directly; no file lookup needed.
    # Case B — Filename/path for non-PDF media: resolve against /data folder.
    # Case C — PDF filename or no arg: use the original FileHandler logic.
    # ------------------------------------------------------------------
    if cli_arg and (cli_arg.startswith("http://") or cli_arg.startswith("https://")):
        # Case A: Web URL — pass through as-is
        input_filepath = cli_arg
        print(f"🌐 Input detected: {input_filepath} (type: web)")

    elif cli_arg and not cli_arg.lower().endswith(".pdf"):
        # Case B: Non-PDF file (audio / video / image)
        # If the user gave just a filename, look for it in /data.
        # If they gave a full/relative path that already exists, use it directly.
        if os.path.isfile(cli_arg):
            input_filepath = cli_arg
        else:
            candidate = os.path.join(FileHandler.DATA_DIR, cli_arg)
            if os.path.isfile(candidate):
                input_filepath = candidate
            else:
                print(f"❌ Error: File '{cli_arg}' not found in current directory "
                      f"or '{FileHandler.DATA_DIR}/' folder.")
                sys.exit(1)

    else:
        # Case C: No argument — auto-detect ANY supported file in /data
        input_filepath = auto_detect_input(FileHandler.DATA_DIR)

    # -----------------------------------------------------------------------
    # STEP 2: Route to the correct extractor based on file extension / URL
    # -----------------------------------------------------------------------
    # get_extractor() handles its own error logging and sys.exit() for
    # unsupported types, so no try/except is needed here.
    extractor = get_extractor(input_filepath)

    # -----------------------------------------------------------------------
    # STEP 3: Extract raw text from the input source
    # -----------------------------------------------------------------------
    # Determine media type label for the progress message
    _, _ext = os.path.splitext(input_filepath)
    _ext = _ext.lower()
    if _ext == ".pdf":
        _media_label = "PDF"
    elif _ext in (".mp3", ".wav", ".m4a", ".ogg"):
        _media_label = "audio"
    elif _ext in (".mp4", ".mov", ".avi", ".mkv"):
        _media_label = "video"
    elif _ext in (".png", ".jpg", ".jpeg", ".tiff", ".bmp"):
        _media_label = "image"
    elif input_filepath.startswith("http://") or input_filepath.startswith("https://"):
        _media_label = "web"
    else:
        _media_label = "file"

    print(f"📂 Input detected: {os.path.basename(input_filepath)} (type: {_media_label})")

    try:
        # ------------------------------------------------------------------
        # Phase 1 (PDFExtractor): extract() takes NO arguments — it uses
        # self.filepath set during __init__. Returns list[str] (one per page).
        #
        # Phase 2–5 extractors: extract(input_path) takes the path/URL as an
        # argument and returns a single str.
        #
        # We detect which calling convention to use by checking the extension.
        # ------------------------------------------------------------------
        if _ext == ".pdf":
            # Phase 1 — original interface, returns list[str]
            extraction_result = extractor.extract()
        else:
            # Phase 2–5 — new interface, returns str
            extraction_result = extractor.extract(input_filepath)

    except FileNotFoundError as e:
        log_error(f"Could not open '{input_filepath}'. File not found.", e)
        sys.exit(1)
    except Exception as e:
        log_error(f"Extraction failed: {e}", e)
        sys.exit(1)

    # Guard: if no text was extracted at all, warn and exit gracefully
    if not extraction_result or (
        isinstance(extraction_result, str) and not extraction_result.strip()
    ):
        log_warning("No extractable text found. The source may be empty or unreadable.")
        sys.exit(0)

    # -----------------------------------------------------------------------
    # STEP 4: Clean the raw text, then convert to Markdown
    # -----------------------------------------------------------------------
    print("🧹 Cleaning text...")

    # Normalise to a list of strings for MarkdownConverter (Phase 1 convention)
    if isinstance(extraction_result, list):
        # Phase 1: list of per-page strings — clean each page individually
        pages_for_converter = [clean_text(page) for page in extraction_result]
    else:
        # Phase 2–5: single string — clean it and wrap in a list
        pages_for_converter = [clean_text(extraction_result)]

    # Get the document title from the filename or URL
    if input_filepath.startswith("http://") or input_filepath.startswith("https://"):
        # Derive a slug from the URL hostname (e.g., "openai" from openai.com)
        from urllib.parse import urlparse
        _hostname = urlparse(input_filepath).hostname or "webpage"
        doc_title = _hostname.replace("www.", "").split(".")[0]
    else:
        doc_title = FileHandler.get_base_name(input_filepath)

    print("✍️  Converting to Markdown...")

    try:
        converter = MarkdownConverter(title=doc_title)
        markdown_content = converter.convert(pages_for_converter)
    except Exception as e:
        log_error(f"Markdown conversion failed: {e}", e)
        sys.exit(1)

    # -----------------------------------------------------------------------
    # STEP 5: Save the Markdown output to /output
    # -----------------------------------------------------------------------
    output_filepath = file_handler.get_output_filepath(input_filepath)
    print(f"💾 Saving output to: {output_filepath}")

    try:
        file_handler.save_markdown(markdown_content, output_filepath)
    except IOError as e:
        print(e)
        sys.exit(1)

    # -----------------------------------------------------------------------
    # Done!
    # -----------------------------------------------------------------------
    print(f"🎉 Done! Markdown file saved at: {output_filepath}")


# Run the pipeline when this script is executed directly
if __name__ == "__main__":
    main()
