from pathlib import Path

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile

from ..authentication.security import get_current_user
from ..config import settings
from ..schemas.chat import UploadResponse
from ..services.rag_service import index_uploaded_document


router = APIRouter(tags=["documents"], dependencies=[Depends(get_current_user)])


@router.post("/document-upload", response_model=UploadResponse)
async def upload_document(
    thread_id: str = Form(...),
    file: UploadFile = File(...),
):
    filename = file.filename or ""
    extension = Path(filename).suffix.lower()

    if extension not in settings.supported_upload_extensions:
        raise HTTPException(status_code=400, detail="Unsupported file format.")

    contents = await file.read(settings.max_upload_bytes + 1)
    if len(contents) > settings.max_upload_bytes:
        raise HTTPException(status_code=413, detail="File exceeds the 10 MB limit.")

    if not contents:
        raise HTTPException(status_code=400, detail="Uploaded file is empty.")

    return await index_uploaded_document(file, thread_id, contents)
