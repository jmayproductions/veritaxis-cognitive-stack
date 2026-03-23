
import os
import json
import pdfplumber
import zipfile
from openai import OpenAI
from pathlib import Path
from tqdm import tqdm

# === CONFIG ===
API_KEY = os.environ.get("OPENAI_API_KEY", "")  # Set via environment variable
INPUT_DIR = "raw_pdfs"
OUTPUT_DIR = "logic_output"
ZIP_NAME = "logic_bundle.zip"
ROUTER_MAP_FILE = "router_map.json"
CHUNK_LENGTH_THRESHOLD = 40

client = OpenAI(api_key=API_KEY)

# === CHUNKER ===
def extract_chunks_from_pdf(file_path):
    chunks = []
    try:
        with pdfplumber.open(file_path) as pdf:
            for page in pdf.pages:
                try:
                    text = page.extract_text()
                    if not text:
                        continue
                    blocks = [b.strip() for b in text.split("\n\n") if len(b.strip()) > CHUNK_LENGTH_THRESHOLD]
                    for block in blocks:
                        chunks.append({"text": block, "page": page.page_number})
                except Exception as e:
                    print(f"⚠️ Could not extract page {page.page_number} in {file_path}: {e}")
    except Exception as e:
        print(f"⚠️ Failed to read {file_path}: {e}")
    return chunks

# === TAGGER ===
def label_with_gpt(chunk_text):
    prompt = f"""
You are a logic classifier. Analyze the following block and tag:
- title
- type: Logic, Schema, Rubric, Narrative, Algorithm, Unknown
- domain: Religion, Genocide, FX Logic, Ethics, etc.
- version (if present)
- format: markdown, pseudocode, table, etc.

TEXT:
"""{chunk_text}"""

Return ONLY JSON.
"""
    try:
        res = client.chat.completions.create(
            model="gpt-4o",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.1
        )
        return json.loads(res.choices[0].message.content)
    except Exception as e:
        print(f"⚠️ GPT tag error: {e}")
        return {
            "title": "Untitled",
            "type": "Unknown",
            "domain": "Unsorted",
            "version": "",
            "format": "plaintext",
            "text": chunk_text
        }

# === FILE SAVER ===
def save_labeled_chunk(chunk, index, output_base):
    domain = chunk.get("domain", "unsorted").lower().replace(" ", "_")
    ctype = chunk.get("type", "unknown").lower()
    domain_path = Path(output_base) / domain
    domain_path.mkdir(parents=True, exist_ok=True)
    base_name = f"{index:03}_{ctype}"

    # Save JSON
    with open(domain_path / f"{base_name}.json", "w", encoding="utf-8") as f_json:
        json.dump(chunk, f_json, indent=2)

    # Save Markdown
    with open(domain_path / f"{base_name}.md", "w", encoding="utf-8") as f_md:
        f_md.write(f"# {chunk.get('title', 'Untitled')}\n\n{chunk['text']}")

    # Save raw text (optional)
    with open(domain_path / f"{base_name}.txt", "w", encoding="utf-8") as f_txt:
        f_txt.write(chunk['text'])

# === ROUTER MAP GENERATOR ===
def generate_router_map(output_dir, router_file):
    router = {}
    for root, _, files in os.walk(output_dir):
        for file in files:
            if file.endswith(".json"):
                full_path = os.path.join(root, file)
                with open(full_path, "r", encoding="utf-8") as f:
                    try:
                        data = json.load(f)
                        domain = data.get("domain", "unsorted")
                        type_ = data.get("type", "unknown")
                        rel_path = os.path.relpath(full_path, os.path.dirname(output_dir))
                        entry = {
                            "path": f"{output_dir}/{rel_path.replace(os.sep, '/')}",
                            "title": data.get("title", "Untitled"),
                            "version": data.get("version", ""),
                            "format": data.get("format", "")
                        }
                        router.setdefault(domain, {}).setdefault(type_, []).append(entry)
                    except:
                        print(f"⚠️ Failed to read JSON in {file}")
    with open(router_file, "w", encoding="utf-8") as f:
        json.dump(router, f, indent=2)
    print(f"🗺️ Router map saved to {router_file}")

# === ZIP BUNDLER ===
def zip_output_folder(folder_path, zip_name):
    with zipfile.ZipFile(zip_name, "w", zipfile.ZIP_DEFLATED) as zipf:
        for root, _, files in os.walk(folder_path):
            for file in files:
                full_path = os.path.join(root, file)
                rel_path = os.path.relpath(full_path, os.path.dirname(folder_path))
                zipf.write(full_path, arcname=rel_path)
    print(f"📦 Zipped to {zip_name}")

# === MAIN ===
def process_folder(input_dir, output_dir):
    index = 0
    for root, _, files in os.walk(input_dir):
        for file in tqdm(files):
            if file.lower().endswith(".pdf"):
                pdf_path = os.path.join(root, file)
                print(f"📘 Processing: {pdf_path}")
                chunks = extract_chunks_from_pdf(pdf_path)
                for chunk in chunks:
                    labeled = label_with_gpt(chunk["text"])
                    save_labeled_chunk(labeled, index, output_dir)
                    index += 1
    generate_router_map(output_dir, os.path.join(output_dir, ROUTER_MAP_FILE))
    zip_output_folder(output_dir, ZIP_NAME)
    print("✅ All done.")

if __name__ == "__main__":
    print("🔍 Starting Logic Forge...")
    process_folder(INPUT_DIR, OUTPUT_DIR)
