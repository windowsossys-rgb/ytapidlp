import os, re, secrets
from typing import Literal
from urllib.parse import urlparse, parse_qs
from fastapi import FastAPI, HTTPException, Header
from pydantic import BaseModel
from yt_dlp import YoutubeDL
from yt_dlp.utils import DownloadError

app = FastAPI(title="YT API DLP")
class Request(BaseModel):
    url: str
    format: Literal["combined", "video", "audio", "separate"] = "combined"

@app.get("/")
def health():
    return {"online": True, "service": "ytapidlp"}

@app.post("/extract")
def extract(body: Request, x_api_key: str = Header(default="")):
    key = os.getenv("API_KEY")
    if not key or not secrets.compare_digest(key, x_api_key):
        raise HTTPException(401, "Invalid API key")
    u = urlparse(body.url)
    if u.scheme != "https":
        raise HTTPException(400, "HTTPS YouTube URL required")
    if u.hostname == "youtu.be":
        vid = u.path.strip("/")
    elif u.hostname in ("youtube.com", "www.youtube.com", "m.youtube.com"):
        vid = parse_qs(u.query).get("v", [""])[0] if u.path == "/watch" else u.path.split("/")[-1] if u.path.startswith("/shorts/") else ""
    else:
        vid = ""
    if not re.fullmatch(r"[A-Za-z0-9_-]{11}", vid):
        raise HTTPException(400, "Invalid video ID")
    formats = {"combined": "b", "video": "bv", "audio": "ba", "separate": "bv+ba"}
    try:
        with YoutubeDL({"quiet": True, "noplaylist": True, "format": formats[body.format], "socket_timeout": 20, "retries": 1, "js_runtimes": {"deno": {}}}) as ydl:
            info = ydl.extract_info("https://www.youtube.com/watch?v=" + vid, download=False)
    except DownloadError:
        raise HTTPException(502, "Extraction failed or requested format unavailable")
    streams = []
    for f in info.get("requested_formats") or [info]:
        url = f.get("url")
        expiry = parse_qs(urlparse(url).query).get("expire", [None])[0] if url else None
        streams.append({"url": url, "format_id": f.get("format_id"), "ext": f.get("ext"), "height": f.get("height"), "vcodec": f.get("vcodec"), "acodec": f.get("acodec"), "expires": int(expiry) if expiry and expiry.isdigit() else None})
    return {"id": vid, "title": info.get("title"), "duration": info.get("duration"), "thumbnail": info.get("thumbnail"), "streams": streams}
