from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form, Request
from sqlalchemy.orm import Session
from typing import List, Optional
import os
import uuid
import json
import aiofiles

from app.core.database import get_db
from app.core.config import settings
from app.services.import_service import ImportService
from app.schemas.common import ImportConfig, ImportMapping, ImportResult

router = APIRouter()

# Chunk size for streaming uploads (1MB)
CHUNK_SIZE = 1024 * 1024


@router.post("/upload")
async def upload_file(
    file: UploadFile = File(...),
):
    """Upload a file for import - supports large files up to 200MB"""
    # Validate file type
    allowed_extensions = [".csv", ".xlsx", ".xls"]
    ext = os.path.splitext(file.filename)[1].lower()
    
    if ext not in allowed_extensions:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid file type. Allowed: {', '.join(allowed_extensions)}"
        )
    
    # Create uploads directory if needed
    os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
    
    # Save file with unique name
    file_id = str(uuid.uuid4())
    file_path = os.path.join(settings.UPLOAD_DIR, f"{file_id}{ext}")
    
    # Stream file to disk in chunks to handle large files
    file_size = 0
    try:
        async with aiofiles.open(file_path, 'wb') as out_file:
            while chunk := await file.read(CHUNK_SIZE):
                file_size += len(chunk)
                if file_size > settings.MAX_UPLOAD_SIZE:
                    # Clean up partial file
                    await out_file.close()
                    os.remove(file_path)
                    raise HTTPException(
                        status_code=413,
                        detail=f"File too large. Maximum size: {settings.MAX_UPLOAD_SIZE // (1024 * 1024)}MB"
                    )
                await out_file.write(chunk)
    except Exception as e:
        # Clean up on error
        if os.path.exists(file_path):
            os.remove(file_path)
        if isinstance(e, HTTPException):
            raise
        raise HTTPException(status_code=500, detail=f"Upload failed: {str(e)}")
    
    return {
        "file_id": file_id,
        "filename": file.filename,
        "path": file_path,
        "size": file_size,
    }


@router.get("/preview/{file_id}")
def preview_file(
    file_id: str,
    rows: int = 10,
    db: Session = Depends(get_db)
):
    """Preview uploaded file and detect column mappings"""
    # Find the file
    file_path = None
    for ext in [".csv", ".xlsx", ".xls"]:
        path = os.path.join(settings.UPLOAD_DIR, f"{file_id}{ext}")
        if os.path.exists(path):
            file_path = path
            break
    
    if not file_path:
        raise HTTPException(status_code=404, detail="File not found")
    
    service = ImportService(db)
    return service.preview_file(file_path, rows)


@router.post("/properties")
def import_properties(
    file_id: str = Form(...),
    mappings: str = Form(...),  # JSON string
    county: str = Form("Marion"),
    state: str = Form("IN"),
    skip_rows: int = Form(0),
    db: Session = Depends(get_db)
):
    """Import properties from uploaded file"""
    # Find the file
    file_path = None
    for ext in [".csv", ".xlsx", ".xls"]:
        path = os.path.join(settings.UPLOAD_DIR, f"{file_id}{ext}")
        if os.path.exists(path):
            file_path = path
            break
    
    if not file_path:
        raise HTTPException(status_code=404, detail="File not found")
    
    # Parse mappings
    try:
        mapping_list = json.loads(mappings)
        import_mappings = [
            ImportMapping(source_column=m["source"], target_field=m["target"])
            for m in mapping_list
        ]
    except (json.JSONDecodeError, KeyError) as e:
        raise HTTPException(status_code=400, detail=f"Invalid mappings format: {e}")
    
    config = ImportConfig(
        file_type="xlsx" if file_path.endswith((".xlsx", ".xls")) else "csv",
        mappings=import_mappings,
        skip_rows=skip_rows,
        county=county,
        state=state,
    )
    
    service = ImportService(db)
    result = service.import_properties(file_path, config)
    
    return result


@router.post("/transactions")
def import_transactions(
    file_id: str = Form(...),
    mappings: str = Form(...),
    skip_rows: int = Form(0),
    db: Session = Depends(get_db)
):
    """Import transactions from uploaded file"""
    # Find the file
    file_path = None
    for ext in [".csv", ".xlsx", ".xls"]:
        path = os.path.join(settings.UPLOAD_DIR, f"{file_id}{ext}")
        if os.path.exists(path):
            file_path = path
            break
    
    if not file_path:
        raise HTTPException(status_code=404, detail="File not found")
    
    # Parse mappings
    try:
        mapping_list = json.loads(mappings)
        import_mappings = [
            ImportMapping(source_column=m["source"], target_field=m["target"])
            for m in mapping_list
        ]
    except (json.JSONDecodeError, KeyError) as e:
        raise HTTPException(status_code=400, detail=f"Invalid mappings format: {e}")
    
    config = ImportConfig(
        file_type="xlsx" if file_path.endswith((".xlsx", ".xls")) else "csv",
        mappings=import_mappings,
        skip_rows=skip_rows,
    )
    
    service = ImportService(db)
    result = service.import_transactions(file_path, config)
    
    return result


@router.delete("/files/{file_id}")
def delete_uploaded_file(file_id: str):
    """Delete an uploaded file"""
    deleted = False
    for ext in [".csv", ".xlsx", ".xls"]:
        path = os.path.join(settings.UPLOAD_DIR, f"{file_id}{ext}")
        if os.path.exists(path):
            os.remove(path)
            deleted = True
    
    if not deleted:
        raise HTTPException(status_code=404, detail="File not found")
    
    return {"status": "deleted"}
