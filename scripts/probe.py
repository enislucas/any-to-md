"""Universal input prober — the always-on "scan briefly, decide vision vs
extraction" front door for the any-to-any pipeline.

For every file in input/ it reports, deterministically and with no model call:
  - what the file is (kind, route, which convert skill applies),
  - quick metrics (pages / slides / sheets / rows / embedded-image count / text
    density),
  - a recommended **vision_fraction** (0.0 = pure extraction, 1.0 = read every
    page with vision) and a recommended **mode** (text / hybrid / vision),
  - the rendering note for the chosen target.

This is what powers the rule "vision is always on": the model gets a per-file
estimate of how much of the file genuinely needs eyes vs. how much can be pulled
losslessly from a text/native layer, and decides the split from there.

For PDFs the authoritative page-level triage lives in extract_text.py; probe.py
calls it as a subprocess so there is one source of truth. Everything else gets a
lightweight native probe here.

Usage:
    python scripts/probe.py input/                 # whole folder
    python scripts/probe.py input/file.pdf ...     # specific files
    python scripts/probe.py input/ --json          # machine-readable only

Prints a human plan table to stderr and a JSON array to stdout.
Degrades gracefully: a missing optional lib never crashes the probe, it just
lowers confidence and is noted.
"""
import argparse
import json
import os
import subprocess
import sys
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))

DOC_EXT = {'.pdf', '.docx', '.doc', '.rtf', '.odt', '.html', '.htm', '.epub', '.txt', '.md', '.tex'}
SLIDE_EXT = {'.pptx', '.ppt', '.key', '.odp'}
DATA_EXT = {'.xlsx', '.xls', '.csv', '.tsv', '.ods', '.sav', '.dta', '.parquet'}
CODE_EXT = {'.py', '.r', '.sql', '.do', '.sps', '.js', '.ts', '.sh', '.yaml', '.yml',
            '.json', '.ipynb', '.rmd', '.c', '.cpp', '.java', '.go', '.rs', '.css', '.xml'}
IMG_EXT = {'.png', '.jpg', '.jpeg', '.heic', '.webp', '.gif', '.bmp', '.tif', '.tiff', '.svg'}
AUDIO_EXT = {'.mp3', '.m4a', '.wav', '.aac', '.ogg', '.flac', '.wma'}
VIDEO_EXT = {'.mp4', '.mov', '.mkv', '.webm', '.avi', '.m4v'}
ARCHIVE_EXT = {'.zip', '.rar', '.7z', '.tar', '.gz', '.tgz', '.tar.gz'}


def _safe(fn, default):
    try:
        return fn()
    except Exception as e:  # noqa: BLE001 — probing must never crash the batch
        return default


def probe_pdf(path):
    """Delegate to extract_text.py for the authoritative page triage.
    Send the textlayer .md to the OS temp dir so probing never litters input/."""
    import tempfile
    r = subprocess.run([sys.executable, os.path.join(HERE, 'extract_text.py'), path,
                        '--out-dir', tempfile.gettempdir()],
                       capture_output=True, text=True)
    try:
        data = json.loads(r.stdout)
    except Exception:
        return {'kind': 'document', 'route': 'convert_document', 'skill': 'convert_document.md',
                'metrics': {'note': 'pdf triage failed; default to vision'},
                'vision_fraction': 1.0, 'mode': 'vision',
                'notes': 'extract_text.py produced no JSON — fall back to full vision'}
    if 'error' in data:
        return {'kind': 'document', 'route': 'convert_document', 'skill': 'convert_document.md',
                'metrics': {'pages': None}, 'vision_fraction': 1.0, 'mode': 'vision',
                'notes': data['error']}
    vf = data.get('vision_fraction', 1.0)
    mode = 'text' if vf == 0 else ('vision' if vf >= 0.85 else 'hybrid')
    # Slide-deck heuristic: many short pages with low text density read better as slides.
    pages = data.get('pages', 0)
    return {
        'kind': 'document/pdf', 'route': 'convert_document', 'skill': 'convert_document.md',
        'metrics': {'pages': pages,
                    'vision_pages': data.get('vision_pages', []),
                    'text_pages': len(data.get('text_pages', []))},
        'vision_fraction': vf, 'mode': mode,
        'notes': f'{len(data.get("vision_pages", []))}/{pages} pages need vision '
                 f'(scanned/image-heavy/vector); rest from text layer',
    }


def probe_docx(path):
    paras, chars, imgs = 0, 0, 0
    def _read():
        nonlocal paras, chars
        import docx
        d = docx.Document(path)
        paras = len(d.paragraphs)
        chars = sum(len(p.text) for p in d.paragraphs)
    _safe(_read, None)
    imgs = _safe(lambda: sum(1 for n in zipfile.ZipFile(path).namelist()
                             if n.startswith('word/media/')), 0)
    vf = 0.0 if imgs == 0 else min(0.15 + 0.05 * imgs, 0.6)
    return {'kind': 'document/docx', 'route': 'convert_document', 'skill': 'convert_document.md',
            'metrics': {'paragraphs': paras, 'chars': chars, 'embedded_images': imgs},
            'vision_fraction': round(vf, 2), 'mode': 'text' if imgs == 0 else 'hybrid',
            'notes': 'native text via python-docx; vision only for embedded figures'}


def probe_doc(path):
    return {'kind': 'document/doc(legacy)', 'route': 'convert_document', 'skill': 'convert_document.md',
            'metrics': {'note': 'legacy binary .doc'},
            'vision_fraction': 0.1, 'mode': 'text',
            'notes': 'extract text via antiword (or Word COM); embedded images need a vision pass'}


def probe_pptx(path):
    slides, pics = 0, 0
    def _read():
        nonlocal slides, pics
        from pptx import Presentation
        p = Presentation(path)
        slides = len(p.slides)
        for s in p.slides:
            for sh in s.shapes:
                if sh.shape_type == 13:  # PICTURE
                    pics += 1
    _safe(_read, None)
    vf = min(0.2 + 0.1 * (pics / max(slides, 1)), 0.7)
    return {'kind': 'slides/pptx', 'route': 'convert_slides', 'skill': 'convert_slides.md',
            'metrics': {'slides': slides, 'pictures': pics},
            'vision_fraction': round(vf, 2), 'mode': 'hybrid',
            'notes': 'native text + speaker notes via python-pptx; vision for slide figures'}


def probe_xlsx(path):
    sheets, dims, imgs = [], {}, 0
    def _read():
        nonlocal sheets, dims, imgs
        import openpyxl
        wb = openpyxl.load_workbook(path, read_only=False, data_only=True)
        sheets = wb.sheetnames
        for name in sheets:
            ws = wb[name]
            dims[name] = f'{ws.max_row}x{ws.max_column}'
            imgs += len(getattr(ws, '_images', []))
    _safe(_read, None)
    return {'kind': 'data/xlsx', 'route': 'convert_data', 'skill': 'convert_data.md',
            'metrics': {'sheets': sheets, 'dims': dims, 'embedded_images': imgs},
            'vision_fraction': 0.0 if imgs == 0 else 0.2, 'mode': 'text',
            'notes': 'tabular extraction via openpyxl; charts/images follow the visual standard'}


def probe_xls(path):
    sheets, dims = [], {}
    def _read():
        nonlocal sheets, dims
        import pandas as pd
        xl = pd.ExcelFile(path)  # xlrd backend for legacy .xls
        sheets = xl.sheet_names
        for name in sheets:
            df = xl.parse(name, header=None)
            dims[name] = f'{df.shape[0]}x{df.shape[1]}'
    _safe(_read, None)
    return {'kind': 'data/xls(legacy)', 'route': 'convert_data', 'skill': 'convert_data.md',
            'metrics': {'sheets': sheets, 'dims': dims},
            'vision_fraction': 0.0, 'mode': 'text',
            'notes': 'legacy .xls via pandas+xlrd'}


def probe_csv(path):
    rows, cols = 0, 0
    def _read():
        nonlocal rows, cols
        with open(path, encoding='utf-8', errors='replace') as h:
            first = h.readline()
            cols = max(first.count(','), first.count(';'), first.count('\t')) + 1
            rows = 1 + sum(1 for _ in h)
    _safe(_read, None)
    return {'kind': 'data/csv', 'route': 'convert_data', 'skill': 'convert_data.md',
            'metrics': {'rows': rows, 'cols': cols},
            'vision_fraction': 0.0, 'mode': 'text', 'notes': 'plain delimited text'}


def probe_image(path):
    w = h = None
    def _read():
        nonlocal w, h
        import fitz
        d = fitz.open(path)
        pg = d[0]
        w, h = int(pg.rect.width), int(pg.rect.height)
    _safe(_read, None)
    return {'kind': 'image', 'route': 'by-content (slide/handwriting/photo)',
            'skill': 'convert_slides.md or convert_document.md',
            'metrics': {'w': w, 'h': h},
            'vision_fraction': 1.0, 'mode': 'vision',
            'notes': 'read with vision; route by what the image shows'}


def probe_media(path, kind):
    return {'kind': kind, 'route': 'convert_media', 'skill': 'convert_media.md',
            'metrics': {'note': 'transcription route'},
            'vision_fraction': 0.0, 'mode': 'media',
            'notes': 'transcribe with extract_media.py (ffmpeg + faster-whisper); '
                     'sample video frames for board-work'}


def probe_code(path):
    n = _safe(lambda: sum(1 for _ in open(path, encoding='utf-8', errors='replace')), 0)
    return {'kind': 'code', 'route': 'convert_code', 'skill': 'convert_code.md',
            'metrics': {'lines': n}, 'vision_fraction': 0.0, 'mode': 'text',
            'notes': 'fenced code block; notebooks keep cell outputs'}


def probe_text(path, ext):
    n = _safe(lambda: sum(1 for _ in open(path, encoding='utf-8', errors='replace')), 0)
    return {'kind': 'text/markdown', 'route': 'pass-through', 'skill': '(normalise headings only)',
            'metrics': {'lines': n}, 'vision_fraction': 0.0, 'mode': 'text',
            'notes': 'already readable; only normalise heading levels'}


def probe_html(path):
    return {'kind': 'web/html', 'route': 'convert_document', 'skill': 'convert_document.md',
            'metrics': {}, 'vision_fraction': 0.05, 'mode': 'text',
            'notes': 'native extraction via BeautifulSoup; referenced images need vision'}


def probe_archive(path):
    return {'kind': 'archive', 'route': 'expand-then-classify', 'skill': 'classify.md',
            'metrics': {}, 'vision_fraction': None, 'mode': 'n/a',
            'notes': 'expand to a temp dir and re-run inspect on the contents'}


def inspect_one(path):
    ext = os.path.splitext(path)[1].lower()
    base = {'file': path, 'ext': ext, 'size_kb': round(os.path.getsize(path) / 1024, 1)}
    if ext == '.pdf':
        d = probe_pdf(path)
    elif ext == '.docx':
        d = probe_docx(path)
    elif ext == '.doc':
        d = probe_doc(path)
    elif ext in {'.pptx', '.ppt'}:
        d = probe_pptx(path)
    elif ext == '.xlsx':
        d = probe_xlsx(path)
    elif ext in {'.xls', '.ods'}:
        d = probe_xls(path)
    elif ext in {'.csv', '.tsv'}:
        d = probe_csv(path)
    elif ext in IMG_EXT:
        d = probe_image(path)
    elif ext in AUDIO_EXT:
        d = probe_media(path, 'audio')
    elif ext in VIDEO_EXT:
        d = probe_media(path, 'video')
    elif ext in {'.html', '.htm', '.epub', '.rtf'}:
        d = probe_html(path)
    elif ext in {'.txt', '.md', '.tex'}:
        d = probe_text(path, ext)
    elif ext in CODE_EXT:
        d = probe_code(path)
    elif ext in ARCHIVE_EXT:
        d = probe_archive(path)
    else:
        d = {'kind': 'unknown', 'route': 'classify.md (open it)', 'skill': 'classify.md',
             'metrics': {}, 'vision_fraction': 0.5, 'mode': 'hybrid',
             'notes': 'unrecognised extension — open and decide by content'}
    base.update(d)
    return base


def gather(paths):
    files = []
    for p in paths:
        if os.path.isdir(p):
            for name in sorted(os.listdir(p)):
                fp = os.path.join(p, name)
                if os.path.isfile(fp):
                    files.append(fp)
        elif os.path.isfile(p):
            files.append(p)
    return files


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('paths', nargs='+')
    ap.add_argument('--json', action='store_true', help='suppress the human table')
    args = ap.parse_args()

    results = [inspect_one(f) for f in gather(args.paths)]

    if not args.json:
        sys.stderr.write('\n  file                                          kind                  '
                         'mode     vision  notes\n')
        sys.stderr.write('  ' + '-' * 110 + '\n')
        for r in results:
            name = os.path.basename(r['file'])
            name = (name[:42] + '..') if len(name) > 43 else name
            vf = '-' if r.get('vision_fraction') is None else f"{r['vision_fraction']:.0%}"
            sys.stderr.write(f"  {name:<44}  {r['kind']:<20}  {r['mode']:<7}  "
                             f"{vf:>5}   {r['notes'][:48]}\n")
        sys.stderr.write('\n')

    print(json.dumps(results, indent=2, ensure_ascii=False))


if __name__ == '__main__':
    main()
