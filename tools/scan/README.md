# Scanned-PDF helpers (optional)

For course sources that are image-only scans (no text layer), so a reviewer can search them and cite pages.
Text-layer PDFs need only `pdftotext` (ships with Git for Windows / poppler): `python3 tools/study.py sources --extract`.

1. `python3 -I tools/scan/pdf_ccitt_extract.py <pdf> <outdir>` writes page images `pNNNN.tif` (CCITT fax scans only; stdlib).
2. `powershell -File tools/scan/ocr_spreads.ps1 -Dir <outdir> -Out <pdf>.ocr.txt [-Rotate 270] [-Split 2]` runs OCR with the
   engine built into Windows 10/11 (no install). Add `-KeepPng -Only 30` to render one page image for visual checking.

3. `python3 -I tools/scan/pdf_figure.py <pdf> <page> --list` lists the images on a PDF page;
   `python3 -I tools/scan/pdf_figure.py <pdf> <page> <out.png> [--image N] [--crop x,y,w,h] [--scale K]` decodes one
   (CCITT G4, stdlib decoder; works on TM 9-8000, where `pdf_ccitt_extract.py` fails) to PNG for looking at it. The page
   builder uses the same code to inline a figure into a lesson page at build time (`figures.json` photo entry with
   `"pdf": {"file", "page", "image"}`), so nothing extracted has to be kept next to the source.

OCR text is a search index, not a citation source of truth. Confirm every number, symbol and formula on the page image.
Keep all outputs inside the course's untracked `sources/files/<id>/` folder.
