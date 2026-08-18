#!/usr/bin/env python3
"""
SecondSelf — Phase 1: Capture Pipeline (The Archivist)
Captures notes, URLs, and local files into the raw/ directory with timestamp and unique ID.
"""

import os
import sys
import uuid
import argparse
import datetime
import urllib.parse
from pathlib import Path
import requests
from bs4 import BeautifulSoup

RAW_DIR = Path(__file__).parent / "raw"


def ensure_directories():
    """Ensure raw/ directory exists."""
    RAW_DIR.mkdir(parents=True, exist_ok=True)


def is_url(string: str) -> bool:
    """Check if a string is a valid HTTP/HTTPS URL."""
    try:
        result = urllib.parse.urlparse(string.strip())
        return result.scheme in ("http", "https") and bool(result.netloc)
    except Exception:
        return False


def is_file_path(string: str) -> bool:
    """Check if a string points to an existing local file."""
    try:
        p = Path(string.strip())
        return p.is_file()
    except Exception:
        return False


def extract_content_from_url(url: str) -> tuple[str, str]:
    """
    Fetch and extract clean text content and title from a webpage URL.
    Returns: (title, text_content)
    """
    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/124.0.0.0 Safari/537.36"
        )
    }
    try:
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        response.encoding = response.apparent_encoding or "utf-8"
        
        soup = BeautifulSoup(response.text, "html.parser")
        
        # Remove unwanted script, style, nav, footer tags
        for element in soup(["script", "style", "nav", "footer", "header", "noscript", "aside"]):
            element.decompose()
            
        title = soup.title.string.strip() if soup.title and soup.title.string else url
        
        # Get readable text
        text = soup.get_text(separator="\n", strip=True)
        # Collapse multiple empty lines
        lines = [line.strip() for line in text.splitlines() if line.strip()]
        cleaned_text = "\n\n".join(lines)
        
        return title, cleaned_text or f"URL captured: {url} (No readable text found)"
    except Exception as e:
        print(f"[!] Warning: Could not fetch URL content ({e}). Saving link reference instead.")
        return url, f"Source URL: {url}\nFetch status: Failed ({str(e)})"


def extract_content_from_file(file_path: Path) -> tuple[str, str]:
    """
    Extract text content from a local file (.txt, .md, .pdf, .json, .py, etc.).
    Returns: (title, text_content)
    """
    title = file_path.name
    suffix = file_path.suffix.lower()

    if suffix == ".pdf":
        try:
            from pypdf import PdfReader
            reader = PdfReader(str(file_path))
            pages_text = []
            for i, page in enumerate(reader.pages):
                extracted = page.extract_text()
                if extracted:
                    pages_text.append(extracted.strip())
            content = "\n\n--- Page Break ---\n\n".join(pages_text)
            if not content:
                content = f"[Empty or scanned image PDF: {file_path.name}]"
            return title, content
        except ImportError:
            print("[!] Warning: 'pypdf' library not installed. Falling back to binary notice.")
            return title, f"PDF File: {file_path.name} (Install pypdf to extract full text)"
        except Exception as e:
            return title, f"PDF Extraction Error ({file_path.name}): {str(e)}"
    else:
        # Text-based files
        encodings = ["utf-8", "latin-1", "cp1252"]
        for enc in encodings:
            try:
                content = file_path.read_text(encoding=enc)
                return title, content
            except UnicodeDecodeError:
                continue
        # Fallback with replacement
        content = file_path.read_text(encoding="utf-8", errors="replace")
        return title, content


def capture_item(raw_input: str, source_type: str = "auto", custom_title: str = None) -> Path:
    """
    Capture raw input (text note, URL, or file path) and save it to raw/<ID>.md.
    """
    ensure_directories()
    raw_input_clean = raw_input.strip()
    
    if not raw_input_clean:
        raise ValueError("Cannot capture empty input.")

    # Determine input type
    detected_type = source_type
    source_uri = "cli"
    
    if source_type == "auto":
        if is_url(raw_input_clean):
            detected_type = "url"
        elif is_file_path(raw_input_clean):
            detected_type = "file"
        else:
            detected_type = "text"

    # Extract title and content
    if detected_type == "url":
        source_uri = raw_input_clean
        extracted_title, content = extract_content_from_url(raw_input_clean)
        title = custom_title or extracted_title
    elif detected_type == "file":
        file_p = Path(raw_input_clean)
        source_uri = str(file_p.resolve())
        extracted_title, content = extract_content_from_file(file_p)
        title = custom_title or extracted_title
    else:
        # Plain text
        lines = [l.strip() for l in raw_input_clean.splitlines() if l.strip()]
        first_line = lines[0] if lines else "Note"
        default_title = first_line[:50] + ("..." if len(first_line) > 50 else "")
        title = custom_title or default_title
        content = raw_input_clean

    # Generate metadata
    unique_id = uuid.uuid4().hex[:12]
    now = datetime.datetime.now(datetime.timezone.utc)
    timestamp_iso = now.isoformat()
    file_timestamp = now.strftime("%Y%m%d_%H%M%S")
    
    filename = f"{file_timestamp}_{unique_id}.md"
    file_path = RAW_DIR / filename

    # Markdown structure with frontmatter
    markdown_document = f"""---
id: "{unique_id}"
timestamp: "{timestamp_iso}"
source_type: "{detected_type}"
source_uri: "{source_uri}"
title: "{title.replace('"', "'")}"
---

# {title}

{content}
"""

    file_path.write_text(markdown_document, encoding="utf-8")
    return file_path


def main():
    parser = argparse.ArgumentParser(
        description="SecondSelf Capture Pipeline — Capture notes, URLs, and files instantly into raw/."
    )
    parser.add_argument(
        "input",
        nargs="?",
        help="Text content, URL (https://...), or path to a file to capture.",
    )
    parser.add_argument(
        "--type",
        choices=["auto", "text", "url", "file"],
        default="auto",
        help="Explicitly specify the capture type (default: auto).",
    )
    parser.add_argument(
        "--title",
        "-t",
        help="Optional custom title for the captured note.",
    )

    args = parser.parse_args()

    # Reconfigure stdout for UTF-8 compatibility on Windows
    if hasattr(sys.stdout, "reconfigure"):
        try:
            sys.stdout.reconfigure(encoding="utf-8")
            sys.stderr.reconfigure(encoding="utf-8")
        except Exception:
            pass

    # If no argument is provided on CLI, ask interactively
    if not args.input:
        print("[*] SecondSelf Archivist — Capture Mode")
        print("-" * 45)
        user_input = input("Enter note, URL, or file path: ").strip()
        if not user_input:
            print("[X] Error: Input cannot be empty.")
            sys.exit(1)
        raw_input = user_input
    else:
        raw_input = args.input

    try:
        saved_path = capture_item(raw_input, source_type=args.type, custom_title=args.title)
        print(f"[+] Successfully captured to: {saved_path}")
    except Exception as e:
        print(f"[X] Capture failed: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
