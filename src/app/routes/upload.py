from fastapi import APIRouter, UploadFile

router = APIRouter()


@router.post("/upload")
async def upload_file(file: UploadFile):
    f = await file.read()

    return {
        "filename": file.filename,
        "content_type": file.content_type,
        "size": f.__sizeof__(),
    }
