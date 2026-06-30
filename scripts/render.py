"""Render spoke of the any-to-any pipeline: take the faithful Markdown
intermediate (IR) — or any pandoc-readable source — and produce the requested
TARGET format.

    source / IR (.md, .docx, .html, ...)  --render-->  target (.docx/.pdf/.html/
                                                        .pptx/.epub/.tex/.rtf/
                                                        .odt/.csv/.xlsx/.json/.txt)

Doc-like targets go through pandoc (detected on this machine). PDF uses an
auto-detected LaTeX engine. Data targets (csv/xlsx) are built from the Markdown
tables in the IR. json emits a best-effort structural tree of the document.

Usage:
    python scripts/render.py --in output/converted/x.md --to docx
    python scripts/render.py --in output/converted/x.md --to pdf --out output/rendered/x.pdf
    python scripts/render.py --in input/report.docx --to pdf      # direct, bypassing IR
    python scripts/render.py --in output/converted/x.md --to xlsx # md tables -> sheets

Degrades gracefully: a missing backend prints SKIP + the one thing that unlocks
it, and exits 3 (the batch logs it and continues) — it never crashes.
"""
import argparse
import json
import os
import re
import subprocess
import sys
from shutil import which

PANDOC_TARGETS = {
    'docx': 'docx', 'html': 'html', 'htm': 'html', 'pdf': 'pdf', 'odt': 'odt',
    'epub': 'epub3', 'rst': 'rst', 'latex': 'latex', 'tex': 'latex',
    'pptx': 'pptx', 'beamer': 'beamer', 'rtf': 'rtf', 'org': 'org',
    'txt': 'plain', 'plain': 'plain', 'gfm': 'gfm', 'md': 'gfm',
    'markdown': 'gfm', 'commonmark': 'commonmark', 'mediawiki': 'mediawiki',
    'asciidoc': 'asciidoc',
}
DATA_TARGETS = {'csv', 'tsv', 'xlsx'}
PANDOC_INPUT = {
    '.md': 'markdown', '.markdown': 'markdown', '.docx': 'docx', '.html': 'html',
    '.htm': 'html', '.tex': 'latex', '.rst': 'rst', '.odt': 'odt', '.epub': 'epub',
    '.rtf': 'rtf', '.org': 'org', '.txt': 'markdown',
}


def pick_pdf_engine():
    for e in ('xelatex', 'pdflatex', 'lualatex', 'tectonic', 'wkhtmltopdf'):
        if which(e):
            return e
    return None


def parse_md_tables(md_text):
    """Extract GFM pipe tables -> list of tables, each a list of row-lists."""
    tables, cur = [], []
    sep = re.compile(r'^\s*\|?[\s:\-|]+\|?\s*$')
    row = re.compile(r'^\s*\|.*\|\s*$')
    for line in md_text.splitlines():
        if row.match(line):
            if sep.match(line):
                continue  # header separator
            cells = [c.strip() for c in line.strip().strip('|').split('|')]
            cur.append(cells)
        else:
            if cur:
                tables.append(cur)
                cur = []
    if cur:
        tables.append(cur)
    return tables


def render_pandoc(src, target, out, src_from, resource_paths):
    if not which('pandoc'):
        print('SKIP: pandoc not found — install pandoc to render doc-like targets.')
        sys.exit(3)
    to = PANDOC_TARGETS[target]
    cmd = ['pandoc', src, '-o', out, '-t', to, '--standalone']
    if src_from:
        cmd += ['-f', src_from]
    if resource_paths:
        cmd += ['--resource-path=' + os.pathsep.join(resource_paths)]
    if target == 'pdf':
        engine = pick_pdf_engine()
        if not engine:
            print('SKIP: no PDF engine (xelatex/pdflatex/lualatex/tectonic). '
                  'Install MiKTeX/TeX Live or tectonic to render PDF.')
            sys.exit(3)
        cmd += ['--pdf-engine=' + engine]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        print(f'ERROR: pandoc failed:\n{r.stderr[-1500:]}')
        sys.exit(1)
    print(f'OK -> {out}  (pandoc -t {to})')


def render_data(src, target, out):
    md = open(src, encoding='utf-8', errors='replace').read()
    tables = parse_md_tables(md)
    if not tables:
        print('SKIP: no Markdown tables found in source — nothing to write as data. '
              'For real datasets convert from the original via convert_data, not the IR.')
        sys.exit(3)
    if target in ('csv', 'tsv'):
        delim = '\t' if target == 'tsv' else ','
        import csv
        with open(out, 'w', newline='', encoding='utf-8') as h:
            w = csv.writer(h, delimiter=delim)
            for ti, t in enumerate(tables):
                if ti:
                    w.writerow([])  # blank line between tables
                w.writerows(t)
        print(f'OK -> {out}  ({len(tables)} table(s))')
    elif target == 'xlsx':
        import openpyxl
        wb = openpyxl.Workbook()
        wb.remove(wb.active)
        for ti, t in enumerate(tables, 1):
            ws = wb.create_sheet(f'Table{ti}')
            for r in t:
                ws.append(r)
        wb.save(out)
        print(f'OK -> {out}  ({len(tables)} sheet(s))')


def render_json(src, out):
    """Best-effort structural tree: headings -> nested sections, with body text
    and tables attached. Lossy by nature; for data use --to csv/xlsx instead."""
    md = open(src, encoding='utf-8', errors='replace').read()
    root = {'title': None, 'sections': []}
    stack = [(0, root)]
    buf = []

    def flush():
        if buf and stack:
            txt = '\n'.join(buf).strip()
            if txt:
                stack[-1][1].setdefault('text', '')
                stack[-1][1]['text'] = (stack[-1][1]['text'] + '\n' + txt).strip()
        buf.clear()

    for line in md.splitlines():
        m = re.match(r'^(#{1,6})\s+(.*)$', line)
        if m:
            flush()
            level, title = len(m.group(1)), m.group(2).strip()
            node = {'heading': title, 'level': level, 'sections': []}
            while stack and stack[-1][0] >= level:
                stack.pop()
            if not stack:
                stack = [(0, root)]
            stack[-1][1]['sections'].append(node)
            stack.append((level, node))
            if root['title'] is None and level == 1:
                root['title'] = title
        else:
            buf.append(line)
    flush()
    root['tables'] = parse_md_tables(md)
    with open(out, 'w', encoding='utf-8') as h:
        json.dump(root, h, indent=2, ensure_ascii=False)
    print(f'OK -> {out}  (structural JSON; lossy — prefer csv/xlsx for data)')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--in', dest='src', required=True)
    ap.add_argument('--to', dest='target', required=True)
    ap.add_argument('--out', default=None)
    ap.add_argument('--from', dest='src_from', default=None,
                    help='override pandoc input format (else inferred from extension)')
    ap.add_argument('--resource-path', action='append', default=None,
                    help='dir(s) where ![](...) assets live (repeatable)')
    args = ap.parse_args()

    target = args.target.lower().lstrip('.')
    src = args.src
    base = os.path.splitext(os.path.basename(src))[0]
    out = args.out or os.path.join('output', 'rendered', f'{base}.{target}')
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)

    src_from = args.src_from or PANDOC_INPUT.get(os.path.splitext(src)[1].lower())
    # default resource paths: the source's own dir + output/assets
    rp = args.resource_path or [os.path.dirname(os.path.abspath(src)),
                                os.path.join('output', 'assets')]

    if target in PANDOC_TARGETS:
        render_pandoc(src, target, out, src_from, rp)
    elif target in DATA_TARGETS:
        render_data(src, target, out)
    elif target == 'json':
        render_json(src, out)
    else:
        print(f'SKIP: unknown target "{target}". '
              f'Known: {", ".join(sorted(set(PANDOC_TARGETS) | DATA_TARGETS | {"json"}))}')
        sys.exit(3)


if __name__ == '__main__':
    main()
