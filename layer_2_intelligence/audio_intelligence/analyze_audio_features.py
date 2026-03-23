import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

import csv
import soundfile as sf

def analyze_audio(file_path):
    try:
        with sf.SoundFile(file_path) as f:
            return {
                'sample_rate': f.samplerate,
                'channels': f.channels,
                'duration_sec': round(len(f) / f.samplerate, 3),
                'bit_depth': f.subtype
            }
    except Exception as e:
        return {
            'sample_rate': None,
            'channels': None,
            'duration_sec': None,
            'bit_depth': None,
            'error': str(e)
        }

def enrich_csv(input_csv, output_csv):
    rows = []

    with open(input_csv, newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            ext = row['extension'].lower()
            if ext in ['.wav', '.mp3', '.aif', '.flac', '.ogg']:
                analysis = analyze_audio(row['full_path'])
                row.update(analysis)
            else:
                row.update({'sample_rate': None, 'channels': None, 'duration_sec': None, 'bit_depth': None})
            rows.append(row)

    with open(output_csv, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)

    print(f"✅ Audio features saved to: {output_csv}")

if __name__ == "__main__":
    print("🔍 Audio Feature Analyzer")
    input_csv = input("Enter path to input CSV (from index_folder_tree): ").strip()
    output_csv = input("Enter path to save enriched CSV: ").strip()
    enrich_csv(input_csv, output_csv)
