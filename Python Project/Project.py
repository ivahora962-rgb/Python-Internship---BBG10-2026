"""
Smart Screenshot Organizer
--------------------------
Reads text from screenshots (OCR), prints it in CMD, sorts screenshots
into category folders, and lets you search screenshots by words.

Usage (CMD):
    python screenshot_organizer.py read  "C:\\path\\shot.png"
    python screenshot_organizer.py organize "C:\\path\\Screenshots" --dry-run
    python screenshot_organizer.py organize "C:\\path\\Screenshots"
    python screenshot_organizer.py organize "C:\\path\\Screenshots" --move
    python screenshot_organizer.py search "C:\\path\\Screenshots" "invoice"
"""

import argparse
import csv
import json
import os
import shutil
import sys
from datetime import datetime
from pathlib import Path

try:
    from PIL import Image
    import pytesseract
except ImportError:
    print("Missing packages. Run:  pip install pillow pytesseract")
    sys.exit(1)

# Make CMD print any language/emoji without crashing.
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".bmp", ".webp", ".tiff", ".gif"}
CACHE_NAME = ".ocr_cache.json"
OUTPUT_DIR_NAME = "Organized"

# Category -> keywords found in the screenshot text.
CATEGORIES = {
    "Coding": ["def ", "import ", "error", "traceback", "function", "class ",
               "github", "python", "console", "terminal", "stack overflow",
               "localhost", "npm", "exception", "visual studio"],
    "Finance": ["invoice", "payment", "upi", "bank", "balance", "transaction",
                "rs.", "inr", "total", "amount", "receipt", "paid", "gst",
                "credit", "debit", "account no"],
    "Shopping": ["cart", "order", "delivery", "buy now", "add to cart",
                 "amazon", "flipkart", "myntra", "discount", "price", "offer"],
    "Social Media": ["instagram", "whatsapp", "facebook", "twitter", "linkedin",
                     "followers", "likes", "story", "reels", "retweet", "dm"],
    "Chats": ["typing", "seen", "online", "last seen", "message", "forwarded"],
    "Travel": ["ticket", "pnr", "flight", "booking", "boarding", "irctc",
               "hotel", "train", "check-in", "seat"],
    "Study": ["assignment", "chapter", "exam", "lecture", "syllabus",
              "notes", "university", "course", "question", "answer"],
    "Documents": ["name:", "dob", "aadhaar", "pan", "certificate", "address",
                  "signature", "application", "form", "date of birth"],
}


def setup_tesseract():
    """Find tesseract.exe on Windows if it is not in PATH."""
    if shutil.which("tesseract"):
        return
    candidates = [
        r"C:\Program Files\Tesseract-OCR\tesseract.exe",
        r"C:\Program Files (x86)\Tesseract-OCR\tesseract.exe",
        os.path.expandvars(r"%LOCALAPPDATA%\Programs\Tesseract-OCR\tesseract.exe"),
    ]
    for path in candidates:
        if os.path.exists(path):
            pytesseract.pytesseract.tesseract_cmd = path
            return
    print("Tesseract OCR not found. Install it from:")
    print("  https://github.com/UB-Mannheim/tesseract/wiki")
    print("Then run this script again (see README.md).")
    sys.exit(1)


def extract_text(image_path, lang="eng"):
    """OCR one image and return its text."""
    with Image.open(image_path) as img:
        img = img.convert("L")  # grayscale helps OCR accuracy
        return pytesseract.image_to_string(img, lang=lang).strip()


def list_images(folder):
    folder = Path(folder)
    out_dir = folder / OUTPUT_DIR_NAME
    return sorted(
        p for p in folder.iterdir()
        if p.is_file() and p.suffix.lower() in IMAGE_EXTS and out_dir not in p.parents
    )


def load_cache(folder):
    path = Path(folder) / CACHE_NAME
    if path.exists():
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except Exception:
            return {}
    return {}


def save_cache(folder, cache):
    (Path(folder) / CACHE_NAME).write_text(
        json.dumps(cache, ensure_ascii=False), encoding="utf-8"
    )


def cached_text(image_path, cache, lang):
    """OCR with cache so repeated runs are fast."""
    key = image_path.name
    stamp = image_path.stat().st_mtime
    entry = cache.get(key)
    if entry and entry.get("mtime") == stamp:
        return entry["text"]
    text = extract_text(image_path, lang)
    cache[key] = {"mtime": stamp, "text": text}
    return text


def categorize(text):
    """Pick the category with the most keyword hits."""
    low = text.lower()
    best, best_score = "Other", 0
    for category, words in CATEGORIES.items():
        score = sum(low.count(w) for w in words)
        if score > best_score:
            best, best_score = category, score
    return best


def unique_path(dest):
    """If file exists, add _1, _2 ... so nothing is overwritten."""
    if not dest.exists():
        return dest
    i = 1
    while True:
        candidate = dest.with_name(f"{dest.stem}_{i}{dest.suffix}")
        if not candidate.exists():
            return candidate
        i += 1


# ----------------------------- commands -----------------------------

def cmd_read(args):
    path = Path(args.image)
    if not path.is_file():
        print(f"File not found: {path}")
        return
    text = extract_text(path, args.lang)
    print("=" * 60)
    print(f"Text in: {path.name}")
    print("=" * 60)
    print(text if text else "(No text found in this image)")
    if text:
        print("-" * 60)
        print(f"Words: {len(text.split())}   Category: {categorize(text)}")


def cmd_organize(args):
    folder = Path(args.folder)
    if not folder.is_dir():
        print(f"Folder not found: {folder}")
        return
    images = list_images(folder)
    if not images:
        print("No screenshots found in this folder.")
        return

    cache = load_cache(folder)
    out_root = folder / OUTPUT_DIR_NAME
    rows, counts, skipped = [], {}, []

    for i, img in enumerate(images, 1):
        try:
            text = cached_text(img, cache, args.lang)
        except Exception as e:
            skipped.append((img.name, str(e)))
            print(f"[{i}/{len(images)}] SKIPPED {img.name}  ({e})")
            continue

        category = categorize(text)
        counts[category] = counts.get(category, 0) + 1
        target = unique_path(out_root / category / img.name)
        action = "MOVE" if args.move else "COPY"
        print(f"[{i}/{len(images)}] {img.name}  ->  {category}")

        if not args.dry_run:
            target.parent.mkdir(parents=True, exist_ok=True)
            if args.move:
                shutil.move(str(img), str(target))
            else:
                shutil.copy2(str(img), str(target))
        rows.append([img.name, category, str(target), len(text.split())])

    save_cache(folder, cache)

    print("\n" + "=" * 60)
    print("SUMMARY" + ("  (dry run - nothing was changed)" if args.dry_run else ""))
    print("=" * 60)
    for cat, n in sorted(counts.items(), key=lambda x: -x[1]):
        print(f"  {cat:<15} {n}")
    print(f"  Skipped         {len(skipped)}")

    if rows and not args.dry_run:
        out_root.mkdir(exist_ok=True)
        report = out_root / f"report_{datetime.now():%Y%m%d_%H%M%S}.csv"
        with open(report, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["file", "category", "saved_to", "word_count"])
            w.writerows(rows)
        print(f"\nReport saved: {report}")


def cmd_search(args):
    folder = Path(args.folder)
    if not folder.is_dir():
        print(f"Folder not found: {folder}")
        return
    # Search inside Organized folder too, if it exists.
    images = list_images(folder)
    out_dir = folder / OUTPUT_DIR_NAME
    if out_dir.is_dir():
        images += [p for p in out_dir.rglob("*") if p.suffix.lower() in IMAGE_EXTS]

    cache = load_cache(folder)
    query = args.query.lower()
    found = 0
    for img in images:
        try:
            text = cached_text(img, cache, args.lang)
        except Exception:
            continue
        if query in text.lower():
            found += 1
            idx = text.lower().find(query)
            snippet = text[max(0, idx - 30): idx + len(query) + 30].replace("\n", " ")
            print(f"{img}\n    ...{snippet}...")
    save_cache(folder, cache)
    print(f"\n{found} screenshot(s) matched '{args.query}'.")


def main():
    setup_tesseract()
    parser = argparse.ArgumentParser(description="Smart Screenshot Organizer")
    parser.add_argument("--lang", default="eng",
                        help="OCR language, e.g. eng, hin, guj (needs language data)")
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("read", help="Print all text from one screenshot")
    p.add_argument("image")
    p.set_defaults(func=cmd_read)

    p = sub.add_parser("organize", help="Sort screenshots into category folders")
    p.add_argument("folder")
    p.add_argument("--dry-run", action="store_true", help="Preview only")
    p.add_argument("--move", action="store_true", help="Move instead of copy")
    p.set_defaults(func=cmd_organize)

    p = sub.add_parser("search", help="Find screenshots containing a word")
    p.add_argument("folder")
    p.add_argument("query")
    p.set_defaults(func=cmd_search)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
