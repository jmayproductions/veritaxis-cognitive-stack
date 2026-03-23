 (cd "$(git rev-parse --show-toplevel)" && git apply --3way <<'EOF' 
diff --git a//dev/null b/pdf_to_markdown.py
index 0000000000000000000000000000000000000000..ee41a589b1982ad230f25d5577e015596cd216bd 100644
--- a//dev/null
+++ b/pdf_to_markdown.py
@@ -0,0 +1,186 @@
+import argparse
+import logging
+import os
+import re
+import sqlite3
+from collections import Counter
+from io import StringIO
+from itertools import tee
+from typing import Dict, Iterable, Iterator, List
+
+try:
+    import fitz  # PyMuPDF
+except Exception as e:
+    fitz = None
+    IMPORT_ERROR = e
+else:
+    IMPORT_ERROR = None
+
+
+logging.basicConfig(
+    filename="pdf_to_markdown.log",
+    level=logging.INFO,
+    format="%(asctime)s - %(levelname)s - %(message)s",
+)
+
+
+def extract_pages(pdf_path: str) -> Iterator[Dict]:
+    """Yield pages as dictionaries using PyMuPDF."""
+    if fitz is None:
+        raise RuntimeError(f"PyMuPDF is not available: {IMPORT_ERROR}")
+    with fitz.open(pdf_path) as doc:
+        for page in doc:
+            yield page.get_text("dict")
+
+
+def body_font_size(pages: Iterable[Dict]) -> float:
+    """Heuristically determine the body font size."""
+    sizes: List[int] = []
+    for page in pages:
+        for block in page.get("blocks", []):
+            for line in block.get("lines", []):
+                for span in line.get("spans", []):
+                    sizes.append(round(span.get("size", 0)))
+    if not sizes:
+        return 12.0
+    return Counter(sizes).most_common(1)[0][0]
+
+
+def parse_chunks(pages: Iterable[Dict]) -> List[Dict]:
+    """Parse pages into markdown chunks based on headings and lists."""
+    pages, pages_copy = tee(pages)
+    base_size = body_font_size(pages_copy)
+    chunks: List[Dict[str, str]] = []
+    current_chunk = {"title": "Introduction", "md": StringIO()}
+
+    def flush() -> None:
+        if current_chunk["md"].getvalue().strip():
+            chunks.append(
+                {"title": current_chunk["title"], "md": current_chunk["md"].getvalue()}
+            )
+
+    for page in pages:
+        for block in page.get("blocks", []):
+            lines = block.get("lines", [])
+            if not lines:
+                continue
+            text_lines: List[str] = []
+            max_size = 0
+            for line in lines:
+                line_text = "".join(span.get("text", "") for span in line.get("spans", []))
+                if line.get("spans"):
+                    max_size = max(max_size, max(span.get("size", 0) for span in line.get("spans")))
+                text_lines.append(line_text)
+            block_text = "\n".join(text_lines).strip()
+            if not block_text:
+                continue
+
+            # Determine if this block is a heading
+            if max_size > base_size + 5:
+                # New top-level heading
+                flush()
+                current_chunk = {
+                    "title": block_text,
+                    "md": StringIO(f"# {block_text}\n\n"),
+                }
+                continue
+            elif max_size > base_size + 2:
+                # Sub-heading
+                flush()
+                current_chunk = {
+                    "title": block_text,
+                    "md": StringIO(f"## {block_text}\n\n"),
+                }
+                continue
+
+            # Lists or paragraphs
+            if any(re.match(r"^(\s*[-*•]|\d+\.)\s+", line) for line in text_lines):
+                for line in text_lines:
+                    line = line.strip()
+                    if re.match(r"^\d+\.\s+", line):
+                        content = re.sub(r"^\d+\.\s+", "", line)
+                        current_chunk["md"].write(f"1. {content}\n")
+                    else:
+                        content = re.sub(r"^(?:[-*•])\s+", "", line)
+                        current_chunk["md"].write(f"- {content}\n")
+                current_chunk["md"].write("\n")
+            else:
+                current_chunk["md"].write(block_text + "\n\n")
+
+    flush()
+    return chunks
+
+
+def save_chunks(chunks: List[Dict], output_dir: str) -> List[tuple]:
+    os.makedirs(output_dir, exist_ok=True)
+    records = []
+    for i, chunk in enumerate(chunks, 1):
+        file_path = os.path.join(output_dir, f"chunk_{i}.md")
+        with open(file_path, "w", encoding="utf-8") as f:
+            f.write(chunk["md"].strip() + "\n")
+        records.append((chunk["title"], chunk["md"], file_path))
+    return records
+
+
+def save_metadata(records: List[tuple], db_path: str) -> None:
+    with sqlite3.connect(db_path) as conn:
+        conn.execute("PRAGMA journal_mode=WAL")
+        cur = conn.cursor()
+        cur.execute(
+            """
+            CREATE TABLE IF NOT EXISTS chunks (
+                id INTEGER PRIMARY KEY AUTOINCREMENT,
+                title TEXT NOT NULL,
+                content TEXT NOT NULL,
+                file_path TEXT NOT NULL UNIQUE
+            )
+            """
+        )
+        cur.executemany(
+            "INSERT INTO chunks (title, content, file_path) VALUES (?, ?, ?)",
+            records,
+        )
+        cur.execute("CREATE INDEX IF NOT EXISTS idx_file_path ON chunks (file_path)")
+        cur.execute("CREATE INDEX IF NOT EXISTS idx_title ON chunks (title)")
+        conn.commit()
+
+
+def validate_inputs(pdf_path: str, output_dir: str, db_path: str) -> None:
+    if not os.path.isfile(pdf_path):
+        raise FileNotFoundError(f"PDF file not found: {pdf_path}")
+    if os.path.splitext(pdf_path)[1].lower() != ".pdf":
+        raise ValueError("Input file must be a PDF")
+    os.makedirs(output_dir, exist_ok=True)
+    if not db_path.lower().endswith(".db"):
+        raise ValueError("Database path must end with .db")
+
+
+def main() -> None:
+    parser = argparse.ArgumentParser(description="Convert PDF to Markdown chunks.")
+    parser.add_argument("pdf", nargs="?", help="Path to the PDF file")
+    parser.add_argument("output", nargs="?", help="Directory to save Markdown files")
+    parser.add_argument("--db", help="SQLite database path")
+    args = parser.parse_args()
+
+    pdf_path = args.pdf or input("PDF path: ").strip()
+    if not pdf_path:
+        print("Error: PDF path is required")
+        return
+
+    output_dir = args.output or input("Output directory [./]: ").strip() or "."
+    db_path = args.db or input("SQLite database path [chunks.db]: ").strip() or "chunks.db"
+
+    try:
+        validate_inputs(pdf_path, output_dir, db_path)
+        pages = extract_pages(pdf_path)
+        chunks = parse_chunks(pages)
+        records = save_chunks(chunks, output_dir)
+        save_metadata(records, db_path)
+        logging.info("Successfully processed %s", pdf_path)
+    except (FileNotFoundError, ValueError, RuntimeError, sqlite3.Error) as exc:
+        logging.exception("Error processing %s", pdf_path)
+        print(f"Error: {exc}")
+
+
+if __name__ == "__main__":
+    main()
 
