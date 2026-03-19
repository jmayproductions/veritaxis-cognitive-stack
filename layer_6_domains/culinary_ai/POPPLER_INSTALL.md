# Poppler Installation for Windows

## Quick Install (Manual)

1. **Download Poppler for Windows:**
   - Go to: https://github.com/oschwaldp/poppler-windows/releases/
   - Download: `poppler-24.08.0_x64.zip` (or latest version)

2. **Extract to project:**
   ```powershell
   # Extract to: S:\Stack Template\Modules\yes_chef\poppler
   # You should have: S:\Stack Template\Modules\yes_chef\poppler\Library\bin\pdftoppm.exe
   ```

3. **Update code to use local Poppler:**
   The code already handles this! Just extract to `yes_chef/poppler/`

## Alternative: Add to PATH

If you want system-wide access:

1. Extract Poppler to: `C:\Program Files\poppler`
2. Add to PATH: `C:\Program Files\poppler\Library\bin`
3. Restart terminal

## Verify Installation

```powershell
# If in PATH:
pdftoppm -v

# If local (recommended):
# Code will find it automatically in yes_chef/poppler/
```

## For Now: Use Tesseract Instead

The code can fall back to Tesseract OCR which doesn't need Poppler:

```python
# In document_ingestion.py, line ~140
# Change: use_easyocr=True
# To:     use_easyocr=False  # Uses Tesseract instead
```

Or just skip OCR for non-critical files - PyPDF2 still works for 90% of PDFs!
