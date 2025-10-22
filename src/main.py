from fastapi import FastAPI, Request, File, UploadFile, HTTPException, status
from fastapi import BackgroundTasks
from fastapi.responses import StreamingResponse
from fastapi.templating import Jinja2Templates

from contextlib import asynccontextmanager
from pathlib import Path
from typing import Annotated
from uuid import uuid4

from .aws.s3_base import setup_bucket
from .aws import s3_service


template_dir_path = Path(__file__).parent.joinpath("templates")
template = Jinja2Templates(template_dir_path)


@asynccontextmanager
async def lifespan(app: FastAPI):
    print("Setting up minio bucket")
    try:
        setup_bucket()
        print("Successfully set up minio bucket")
    finally:
        yield


app = FastAPI(lifespan=lifespan)


@app.get("/{file_key}")
def index(file_key: str, request: Request):
    return template.TemplateResponse(
        request, "index.html",
        context={"file_key": file_key}
    )


@app.post("/videos")
async def upload_video(file: Annotated[UploadFile, File], task: BackgroundTasks):
    if file.content_type and not file.content_type.startswith("video/"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Unsupported file type"
        )
    content = await file.read()
    filename = file.filename or uuid4().hex + ".mp4"
    task.add_task(s3_service.upload_video, content, filename)
    return {"messge": f"your file - {file.filename} - was uploaded"}


@app.get("/videos/{key}")
def get_video(key: str, request: Request):
    size = s3_service.get_file_size(key)
    range_header = request.headers.get("range")

    start = 0
    end = size - 1

    if range_header:
        start = int(range_header.replace("bytes=", "").split("-")[0])
    range_request = f"bytes={start}-{end}"

    headers = {
        "Content-Type": "video/mp4",
        "Accept-Ranges": "bytes",
        "Content-Range": f"bytes {start}-{end}/{size}"
    }

    return StreamingResponse(
        content=s3_service.s3_stream(key=key, byte_range=range_request),
        status_code=status.HTTP_206_PARTIAL_CONTENT,
        headers=headers
    )
