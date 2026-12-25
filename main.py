import os
import uuid
import subprocess
from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.responses import FileResponse

app = FastAPI()
DOWNLOAD_DIR = "/tmp/downloads"
os.makedirs(DOWNLOAD_DIR, exist_ok=True)

def cleanup(path: str):
    if os.path.exists(path):
        os.remove(path)

@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/download")
def download_video(url: str, background_tasks: BackgroundTasks):
    output_path = os.path.join(DOWNLOAD_DIR, f"{uuid.uuid4()}.mp4")
    cmd = [
        "yt-dlp",
        "-f", "bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best",
        "--merge-output-format", "mp4",
        "-o", output_path,
        url,
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0 or not os.path.exists(output_path):
        raise HTTPException(status_code=500, detail=result.stderr or "Download failed")

    background_tasks.add_task(cleanup, output_path)
    return FileResponse(output_path, media_type="video/mp4", filename="video.mp4")
