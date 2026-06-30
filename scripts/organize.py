"""Organize the converted Markdown files into category groups — the mechanical
join into output/organized/, so content is never retyped through a model.

Rules (match skills/organize.md):
  - NO CONTENT LOSS — every source reproduced in full.
  - HEADING SHIFT — each source heading gains one '#' (source ## -> ###) so it
    nests under the emitted "## <source title>" section header.
  - CLEAR BOUNDARIES — between sources: a rule and `<!-- Source: name.md -->`.
  - The source's own leading H1 is dropped (the section header replaces it).
  - A `_manifest.md` index is always written last.

Grouping:
  - Default (no --groups): one file `output/organized/all.md` with every
    converted file in name order.
  - With --groups groups.json: honour explicit category groups/order. Schema:
      {"groups":[
         {"file":"01_intro.md","title":"Introduction",
          "sources":[{"src":"a.md","title":"A"},{"src":"b.md","title":"B"}]},
         ...]}

Usage:
    python scripts/organize.py --groups groups.json   # group by category
    python scripts/organize.py                         # single combined file
    python scripts/organize.py --in-dir output/converted --out-dir output/organized
"""
import argparse
import json
import os
import re
import sys

HEADING = re.compile(r'^(#{1,6})\s')


def shift_and_strip(md_text):
    """Drop a leading H1, then add one '#' to every heading line."""
    lines = md_text.splitlines()
    # drop leading blank lines
    while lines and not lines[0].strip():
        lines.pop(0)
    if lines and lines[0].startswith('# ') and not lines[0].startswith('##'):
        lines.pop(0)
        while lines and not lines[0].strip():
            lines.pop(0)
    out = []
    in_fence = False
    for ln in lines:
        if ln.lstrip().startswith('```'):
            in_fence = not in_fence
            out.append(ln)
            continue
        if not in_fence and HEADING.match(ln):
            out.append('#' + ln)
        else:
            out.append(ln)
    return '\n'.join(out).strip()


def append_source(parts, src_path, section_title, src_name):
    parts.append(f'## {section_title}\n')
    body = open(src_path, encoding='utf-8', errors='replace').read()
    parts.append(shift_and_strip(body))
    parts.append(f'\n\n---\n<!-- Source: {src_name} -->\n')


def title_from(md_path, fallback):
    try:
        for ln in open(md_path, encoding='utf-8', errors='replace'):
            if ln.startswith('# '):
                return ln[2:].strip()
    except Exception:
        pass
    return fallback


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--in-dir', default=os.path.join('output', 'converted'))
    ap.add_argument('--out-dir', default=os.path.join('output', 'organized'))
    ap.add_argument('--groups', default=None)
    ap.add_argument('--single-name', default='all.md')
    args = ap.parse_args()

    os.makedirs(args.out_dir, exist_ok=True)
    manifest_rows = []
    written = []

    if args.groups:
        spec = json.load(open(args.groups, encoding='utf-8'))
        for g in spec['groups']:
            out_file = os.path.join(args.out_dir, g['file'])
            parts = [f'# {g["title"]}\n']
            srcs = []
            for s in g['sources']:
                src_path = os.path.join(args.in_dir, s['src'])
                if not os.path.exists(src_path):
                    sys.stderr.write(f'  ! missing source, skipped: {s["src"]}\n')
                    continue
                append_source(parts, src_path, s.get('title', s['src']), s['src'])
                srcs.append(s['src'])
            open(out_file, 'w', encoding='utf-8').write('\n'.join(parts) + '\n')
            written.append(out_file)
            manifest_rows.append((g['file'], ', '.join(srcs)))
    else:
        srcs = sorted(f for f in os.listdir(args.in_dir)
                      if f.endswith('.md') and not f.endswith('.textlayer.md'))
        out_file = os.path.join(args.out_dir, args.single_name)
        parts = ['# Merged Conversion Output\n']
        for f in srcs:
            append_source(parts, os.path.join(args.in_dir, f),
                          title_from(os.path.join(args.in_dir, f), f), f)
        open(out_file, 'w', encoding='utf-8').write('\n'.join(parts) + '\n')
        written.append(out_file)
        manifest_rows.append((args.single_name, ', '.join(srcs)))

    # Manifest
    man = [os.path.join(args.out_dir, '_manifest.md')]
    lines = ['# Manifest\n', '| file | sources |', '|---|---|']
    for fname, srcs in manifest_rows:
        lines.append(f'| {fname} | {srcs} |')
    open(man[0], 'w', encoding='utf-8').write('\n'.join(lines) + '\n')

    print('Merge complete. Wrote:')
    for w in written + man:
        print('  ' + w)


if __name__ == '__main__':
    main()
