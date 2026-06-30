"""Extract a timestamped transcript from an audio or video file.

For lecture recordings, voice memos, recorded meetings, Panopto/Zoom/Teams
exports, podcasts, screencasts. Uses ffmpeg (to pull/normalise the audio track)
+ faster-whisper (transcription).

Usage:
    python scripts/extract_media.py <audio_or_video> [--model small] [--lang nl] \
        [--out output/converted/<name>.md]

- Models (accuracy vs speed): tiny < base < small < medium < large-v3.
  Default "small" is a good trade-off; use "medium"/"large-v3" for accented
  speech or technical vocab if time allows. Models download once and cache.
- --lang: force a language (e.g. nl, en) or omit to auto-detect.
- Output is Markdown with `[HH:MM:SS]` timestamps every segment, so the
  transcript can be cited and navigated by time.

Degrades gracefully: if faster-whisper or ffmpeg is missing, prints a clear
SKIP message the workflow logs (it does NOT crash the batch).
"""
import argparse
import os
import subprocess
import sys
import tempfile


def have(cmd):
    from shutil import which
    return which(cmd) is not None


def to_wav(src):
    """ffmpeg: extract mono 16 kHz wav (whisper's preferred input)."""
    wav = os.path.join(tempfile.gettempdir(), 'extract_media_tmp.wav')
    r = subprocess.run(
        ['ffmpeg', '-y', '-i', src, '-ac', '1', '-ar', '16000', '-vn', wav],
        capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(f'ffmpeg failed: {r.stderr[-500:]}')
    return wav


def ts(seconds):
    s = int(seconds)
    return f'{s//3600:02d}:{(s%3600)//60:02d}:{s%60:02d}'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('media')
    ap.add_argument('--model', default='small')
    ap.add_argument('--lang', default=None)
    ap.add_argument('--out', default=None)
    args = ap.parse_args()

    if not have('ffmpeg'):
        print('SKIP: ffmpeg not found — cannot extract audio. '
              'Install ffmpeg or convert the file to .wav first.')
        sys.exit(3)
    try:
        from faster_whisper import WhisperModel
    except ImportError:
        print('SKIP: faster-whisper not installed '
              '(`pip install faster-whisper`). Logged; continuing batch.')
        sys.exit(3)

    wav = to_wav(args.media)
    model = WhisperModel(args.model, device='cpu', compute_type='int8')
    segments, info = model.transcribe(wav, language=args.lang, vad_filter=True)

    base = os.path.splitext(os.path.basename(args.media))[0]
    lines = [f'# Transcript — {base}',
             f'*(audio language: {info.language}, '
             f'duration: {ts(info.duration)}, model: {args.model})*', '']
    for seg in segments:
        lines.append(f'**[{ts(seg.start)}]** {seg.text.strip()}')
    text = '\n\n'.join(lines) + '\n'

    out = args.out or (base + '_transcript.md')
    with open(out, 'w', encoding='utf-8') as h:
        h.write(text)
    print(f'OK — transcript ({info.language}, {ts(info.duration)}) -> {out}')


if __name__ == '__main__':
    main()
