# Bad Apple in an emoji

`badapple.py` has a single 🍎 emoji and some supporting code. The whole video and soundtrack are packed into invisible "Unicode variation selectors" attached to it. 

Note: `badapple.py` is best visualized with `cat` or a browser, most other programs will freeze up trying to render the emoji.

Running 

```
python3 badapple.py
```

plays the video and audio in your terminal.

## Build

Needs ffmpeg.

```
python3 build.py badapple.mp4
```

## Inspiration

Originally inspired by https://emoji.paulbutler.org/
