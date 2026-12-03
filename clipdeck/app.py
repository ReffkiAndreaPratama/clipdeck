"""FastAPI app + `clipdeck scan`."""

from __future__ import annotations

import argparse
from typing import Optional

from .library import dedup, scan, write_index

try:
    import socialdl  # type: ignore
except Exception:  # pragma: no cover
    socialdl = None


def create_app(root: str = "library", index_path: str = "clipdeck-index.json", thumbs_dir: str = "thumbs"):
    from fastapi import FastAPI
    from fastapi.responses import FileResponse, JSONResponse

    app = FastAPI(title="ClipDeck", version="0.1.0")

    def rebuild():
        entries = scan(root, thumbs_dir)
        unique, dups = dedup(entries)
        write_index(unique, index_path)
        return unique, dups

    @app.get("/health")
    def health():
        return {"status": "ok"}

    @app.post("/reindex")
    def reindex():
        unique, dups = rebuild()
        return {"count": len(unique), "duplicates": len(dups)}

    @app.get("/items")
    def items(kind: Optional[str] = None):
        try:
            import json
            with open(index_path) as f:
                data = json.load(f)
        except Exception:
            unique, _ = rebuild()
            data = unique
        if kind:
            data = [e for e in data if e.get("kind") == kind]
        return data

    @app.post("/download")
    def download(url: str, output_dir: Optional[str] = None):
        """Optionally pull media into the library using socialdl."""
        if socialdl is None:
            return JSONResponse(status_code=400, content={"error": "socialdl not installed"})
        target = output_dir or root
        res = socialdl.download(url, target)
        unique, _ = rebuild()
        return {"success": res.success, "added": [i.path for i in res.items], "count": len(unique), "error": res.error}

    @app.get("/media/{relpath:path}")
    def media(relpath: str):
        import os
        full = os.path.normpath(os.path.join(root, relpath))
        if not full.startswith(os.path.abspath(root)) and not full.startswith(os.path.abspath(root) + os.sep):
            return JSONResponse(status_code=403, content={"error": "forbidden"})
        if os.path.isfile(full):
            return FileResponse(full)
        return JSONResponse(status_code=404, content={"error": "not found"})

    return app


def main():
    p = argparse.ArgumentParser(prog="clipdeck")
    p.add_argument("root", nargs="?", default="library")
    p.add_argument("--scan", action="store_true")
    p.add_argument("--serve", action="store_true")
    p.add_argument("--port", type=int, default=8080)
    p.add_argument("--out", default="clipdeck-index.json")
    p.add_argument("--thumbs", default="thumbs")
    args = p.parse_args()

    if args.scan or not args.serve:
        entries = scan(args.root, args.thumbs)
        unique, dups = dedup(entries)
        write_index(unique, args.out)
        print(f"indexed {len(unique)} items ({len(dups)} duplicates) -> {args.out}")
    if args.serve:
        import uvicorn
        uvicorn.run(create_app(args.root, args.out, args.thumbs), host="127.0.0.1", port=args.port)


if __name__ == "__main__":
    main()
