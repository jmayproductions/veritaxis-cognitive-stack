import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

import csv
import os
import faiss
import json
import numpy as np
from tqdm import tqdm

def build_faiss_index(csv_path, output_index_path, mapping_path):
    vectors = []
    mapping = []

    with open(csv_path, newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in tqdm(reader, desc="📦 Loading embeddings"):
            embed_path = row.get('embedding_path', '')
            if os.path.exists(embed_path):
                vec = np.load(embed_path).astype(np.float32)
                vectors.append(vec)
                mapping.append({
                    'path': row['full_path'],
                    'label': row.get('parent_folder', ''),
                    'tags': {
                        'bpm': row.get('bpm'),
                        'key': row.get('key'),
                        'duration': row.get('duration_sec')
                    }
                })

    if not vectors:
        print("❌ No valid embeddings found.")
        return

    dim = vectors[0].shape[0]
    index = faiss.IndexFlatL2(dim)
    index.add(np.stack(vectors))

    faiss.write_index(index, output_index_path)

    with open(mapping_path, 'w', encoding='utf-8') as f:
        json.dump(mapping, f, indent=2)

    print(f"✅ FAISS index saved to {output_index_path}")
    print(f"📓 Mapping JSON saved to {mapping_path}")

if __name__ == "__main__":
    print("📊 FAISS Index Builder")
    csv_path = input("Enter path to embedded CSV: ").strip()
    output_index_path = input("Enter FAISS index output path (e.g., index.faiss): ").strip()
    mapping_path = input("Enter mapping JSON output path (e.g., index_map.json): ").strip()
    build_faiss_index(csv_path, output_index_path, mapping_path)
