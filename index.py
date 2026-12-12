
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from pytubefix import YouTube
from pathlib import Path

app = FastAPI(title="YT Downloader")

BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"

app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


class VideoRequest(BaseModel):
    url: str


@app.get("/")
async def home():
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/api/health")
async def health():
    return {"status": "healthy"}


@app.post("/api/video-info")
async def video_info(request: VideoRequest):

    try:
        yt = YouTube(request.url)

        # جمع جودة واحدة لكل دقة
        video_streams = {}

        for stream in yt.streams.filter(
            only_video=True,
            file_extension="mp4"
        ):
            resolution = stream.resolution

            if resolution not in video_streams:
                video_streams[resolution] = stream

        qualities = []

        for resolution, stream in video_streams.items():
            qualities.append({
                "resolution": resolution,
                "size_mb": round(stream.filesize_mb, 2)
            })

        qualities.sort(
            key=lambda item: int(item["resolution"].replace("p", ""))
        )

        return {
            "title": yt.title,
            "views": yt.views,
            "thumbnail": yt.thumbnail_url,
            "qualities": qualities
        }

    except Exception as error:
        raise HTTPException(
            status_code=400,
            detail=f"Could not retrieve video information: {str(error)}"
        )
