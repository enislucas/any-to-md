# Skill: Convert Audio / Video to Markdown (IR)

## Use for
Recordings, recorded meetings/tutorials, voice memos, Zoom/Panopto/Teams
exports, podcasts, screencasts — any `.mp3/.m4a/.wav/.aac/.ogg/.mp4/.mov/.mkv/
.webm` file. Often the single richest source available (the speaker says far
more than any slide shows).

## Pipeline
1. **Transcribe** with the helper (ffmpeg + faster-whisper):
       python scripts/extract_media.py <file> --model small --out output/converted/<name>.md
   - `--model`: small (default) → medium/large-v3 for accented or jargon-heavy
     speech; tiny only for quick drafts.
   - `--lang nl` (or en, …) to force; omit to auto-detect (mixed NL/EN handled).
   - Output is timestamped `[HH:MM:SS]` Markdown — keep the timestamps; they let
     a moment be cited like a page.
2. **Structure pass (model):** read the raw transcript and add `##` section
   headings at topic shifts, fix obvious ASR errors in technical terms using the
   material's own vocabulary (only correct terms you are confident about, and
   never change numbers/claims), and mark `> **[unclear audio HH:MM:SS]**`
   where garbled. Do NOT summarise — faithful transcript with light structuring.
3. **Paired deck + recording:** if both a deck and its recording exist, convert
   each separately, then note the pairing in the manifest so a later step can
   merge the spoken explanation with the slide content.

## Video specifics
- The helper transcribes the AUDIO track. If the video also shows board-work,
  code, or slides NOT in a separate deck, additionally sample frames and apply
  the visual standard:
      ffmpeg -i <file> -vf fps=1/30 output/assets/<name>_frame_%03d.png
  (one frame per 30 s; raise the rate for fast-changing board-work) then read
  the frames per transcribe_visuals.md and weave the visuals into the transcript
  at the matching timestamps.

## Degradation (never crash the batch)
If `extract_media.py` prints SKIP (ffmpeg or faster-whisper absent), log it in
the manifest as `<file>: media — transcription tool unavailable, skipped` and
continue. Note that installing `faster-whisper` + ffmpeg unlocks these files.

## Quality
Report duration transcribed and detected language. Spot-check one passage
against the audio if anything reads implausibly. A 90-minute recording →
roughly 8,000–12,000 words of transcript; that is expected, not bloat.
