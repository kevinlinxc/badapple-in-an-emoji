# Bad Apple in an emoji

`badapple.py` is a single 🍎. The whole video and soundtrack are packed into invisible Unicode variation selectors attached to it.

```
python3 badapple.py
```

Works on Python 3.9+. Audio plays through AVFoundation on macOS, or `ffplay`/`mpv` elsewhere.

## How

Each variation selector (U+FE00–FE0F, U+E0100–E01EF) carries one byte in the low byte of its code point. `.encode('u32')[8::4]` skips the BOM and the apple and pulls those bytes back out, giving a Python program that holds the frames (80×30, 1-bit, lzma) and the AAC audio, which `exec` runs.

## Build

Needs ffmpeg.

```
python3 build.py badapple.mp4
```
