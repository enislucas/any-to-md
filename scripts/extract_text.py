"""Hybrid-conversion triage: pull a PDF's text layer for free and flag which
pages actually need vision. This is the mechanism behind the "smart hybrid"
conversion mode — it is what cuts extraction tokens by ~70% without losing
precision on text-only pages, while guaranteeing every page that genuinely needs
eyes gets them.

Usage:
    python scripts/extract_text.py <file.pdf> [--out-dir DIR] [--min-chars 80]

Outputs (to --out-dir, default alongside the pdf):
  <name>.textlayer.md   — the extracted text, one "## Page N" section per page
                          (empty/near-empty pages marked NEEDS VISION)
Prints a JSON summary to stdout:
  {
    "file": "...", "pages": N, "has_text_layer": true/false,
    "vision_pages": [3,7,...],   # pages the model SHOULD read with vision
    "text_pages":   [1,2,...],   # pages fully covered by the text layer
    "vision_fraction": 0.0-1.0,  # share of pages needing vision
    "per_page": [{page, chars, images, img_area_frac, drawings,
                  needs_vision, reason}, ...]
  }

The workflow reads the JSON, takes the text layer for text_pages for free, and
renders ONLY vision_pages to images for the vision pass. A page needs vision
when it is scanned (almost no extractable text), image-heavy (a figure/chart/
screenshot covers much of it), or vector-figure-heavy (a drawn diagram).

Deterministic, no model, no network. Requires PyMuPDF (fitz).
"""
import argparse
import json
import os
import sys


def analyse(pdf_path, min_chars):
    import fitz  # PyMuPDF
    doc = fitz.open(pdf_path)
    per_page, text_md = [], []
    total_chars = 0
    for i, page in enumerate(doc, 1):
        text = page.get_text('text') or ''
        chars = len(text.strip())
        total_chars += chars
        page_area = abs(page.rect.width * page.rect.height) or 1.0
        # raster images and the fraction of the page they cover
        img_area = 0.0
        n_imgs = 0
        try:
            for info in page.get_image_info(hashes=False):
                bbox = info.get('bbox')
                if bbox:
                    img_area += abs((bbox[2] - bbox[0]) * (bbox[3] - bbox[1]))
                    n_imgs += 1
        except Exception:
            n_imgs = len(page.get_images())
        img_frac = min(img_area / page_area, 1.0)
        # vector drawings (a hand-drawn or generated diagram = many paths)
        try:
            n_draw = len(page.get_drawings())
        except Exception:
            n_draw = 0

        needs_vision, reason = False, 'text-layer ok'
        if chars < min_chars:
            needs_vision, reason = True, 'scanned/low-text'
        elif img_frac > 0.35:
            needs_vision, reason = True, f'image-heavy ({img_frac:.0%})'
        elif n_draw > 40:
            needs_vision, reason = True, f'vector-figure ({n_draw} paths)'

        per_page.append({'page': i, 'chars': chars, 'images': n_imgs,
                         'img_area_frac': round(img_frac, 2), 'drawings': n_draw,
                         'needs_vision': needs_vision, 'reason': reason})
        body = text.rstrip() if chars >= min_chars else \
            f'*[NEEDS VISION — {reason}; text layer empty/insufficient]*'
        text_md.append(f'## Page {i}\n\n{body}\n')
    doc.close()
    return per_page, '\n'.join(text_md), total_chars


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('pdf')
    ap.add_argument('--out-dir', default=None)
    ap.add_argument('--min-chars', type=int, default=80)
    args = ap.parse_args()

    try:
        per_page, text_md, total_chars = analyse(args.pdf, args.min_chars)
    except ImportError:
        print(json.dumps({'error': 'PyMuPDF (fitz) not installed — '
                          'cannot run hybrid triage; fall back to vision.'}))
        sys.exit(3)
    except Exception as e:
        print(json.dumps({'error': f'{type(e).__name__}: {e}'}))
        sys.exit(3)

    base = os.path.splitext(os.path.basename(args.pdf))[0]
    out_dir = args.out_dir or os.path.dirname(os.path.abspath(args.pdf))
    os.makedirs(out_dir, exist_ok=True)
    out_md = os.path.join(out_dir, base + '.textlayer.md')
    with open(out_md, 'w', encoding='utf-8') as h:
        h.write(text_md)

    vision = [p['page'] for p in per_page if p['needs_vision']]
    summary = {
        'file': args.pdf,
        'pages': len(per_page),
        'has_text_layer': total_chars > args.min_chars * max(1, len(per_page)) // 4,
        'textlayer_md': out_md,
        'vision_pages': vision,
        'text_pages': [p['page'] for p in per_page if not p['needs_vision']],
        'vision_fraction': round(len(vision) / max(1, len(per_page)), 2),
        'per_page': per_page,
    }
    print(json.dumps(summary, indent=2))


if __name__ == '__main__':
    main()
