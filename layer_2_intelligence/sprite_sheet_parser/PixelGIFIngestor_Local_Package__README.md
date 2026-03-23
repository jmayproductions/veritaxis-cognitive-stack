# PixelGIFIngestor v3.1
Adds time-normalized flow, flow NPZ saves, palette limiting, gutters, and audits.

## Quick examples
```bash
# GIF → time-normalized flow + NPZ
python ingest_gif.py --gif in/walk.gif --out out --name walk --tile 8 8   --alpha-thresh 160 --dedupe-threshold 0.995 --min-mse 5.0 --flow-save npz --skip-invalid

# Sheet with gutters and auto-margins
python ingest_sheet.py --sheet in/sheet.png --out out --name sheet_auto   --auto --auto-margins --gutters-x 2 --gutters-y 2 --min-nonempty-ratio 0.85 --alpha-thresh 160 --skip-invalid

# Validate dataset
python tools/validate_dataset.py --root out
```
