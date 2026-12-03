# ClipDeck

**Local offline media library** for video + photo. Scan a folder, **dedup by hash**, generate **thumbnails**, browse/search, optional **download into library** via [`socialdl`](https://github.com/ReffkiAndreaPratama/socialdl).

- Video: `mp4 mkv webm mov avi m4v 3gp ts`
- Photo: `jpg jpeg png webp gif heic bmp`
- Audio: `mp3 m4a opus ogg wav aac flac`
- Thumbnails via **ffmpeg**.
- **Keep your own content; no uploading.**

## Install

**Clone & ready-to-use:**
```bash
git clone https://github.com/ReffkiAndreaPratama/clipdeck.git
cd clipdeck
make install
make scan     # scan library
make serve    # web
```

## Install

```bash
python3 -m venv .venv && . .venv/bin/activate
pip install -e .
pip install fastapi uvicorn     # web
pip install socialdl            # optional, to download into library
pip install yt-dlp gallery-dl   # socialdl deps
# ffmpeg REQUIRED for thumbnails + socialdl merge:
#   apt install ffmpeg | brew install ffmpeg
```

## Use

```bash
# scan + index + thumbnails
python -m clipdeck.app library --scan --out clipdeck-index.json --thumbs thumbs

# web server (reindex + browse + download into library)
python -m clipdeck.app library --serve --port 8080
```

API: `GET /health`, `POST /reindex`, `GET /items?kind=video`, `POST /download?url=`, `GET /media/<rel>`.

## Library API

```python
from clipdeck.library import scan, dedup, make_thumbnail, write_index
entries = scan("library", thumbs_dir="thumbs")
unique, dups = dedup(entries)
write_index(unique, "clipdeck-index.json")
```

## License

MIT.
