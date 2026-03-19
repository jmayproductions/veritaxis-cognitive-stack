from __future__ import annotations

import os
import hashlib
import shutil
from typing import List
from fastapi import APIRouter, UploadFile, File, HTTPException
from fastapi.responses import FileResponse
import aiofiles

router = APIRouter(prefix="/upload", tags=["upload"])

UPLOAD_DIR = "storage"
ALLOWED_TYPES = {
    "image": ["jpg", "jpeg", "png", "gif", "webp"],
    "video": ["mp4", "webm", "mov", "avi"],
    "audio": ["mp3", "wav", "ogg", "m4a"],
    "document": ["pdf", "doc", "docx", "txt", "md"]
}

os.makedirs(UPLOAD_DIR, exist_ok=True)


def get_file_type(filename: str) -> str:
    ext = filename.lower().split('.')[-1]
    for file_type, extensions in ALLOWED_TYPES.items():
        if ext in extensions:
            return file_type
    return "unknown"


@router.post("/file")
async def upload_file(file: UploadFile = File(...)):
    """Upload a file and return its storage path with metadata"""
    if not file.filename:
        raise HTTPException(status_code=400, detail="No filename provided")
    
    # Read file data
    file_data = await file.read()
    
    # Generate hash for deduplication
    file_hash = hashlib.sha1(file_data).hexdigest()[:12]
    
    # Get file extension and type
    ext = file.filename.split('.')[-1].lower()
    file_type = get_file_type(file.filename)
    
    # Create unique filename
    filename = f"{file_hash}_{file.filename}"
    file_path = os.path.join(UPLOAD_DIR, filename)
    
    # Check if file already exists
    if os.path.exists(file_path):
        return {
            "path": file_path,
            "filename": filename,
            "type": file_type,
            "size": len(file_data),
            "hash": file_hash,
            "existing": True
        }
    
    # Save file
    async with aiofiles.open(file_path, 'wb') as f:
        await f.write(file_data)
    
    return {
        "path": file_path,
        "filename": filename,
        "type": file_type,
        "size": len(file_data),
        "hash": file_hash,
        "existing": False
    }


@router.get("/file/{filename}")
async def get_file(filename: str):
    """Serve uploaded files"""
    file_path = os.path.join(UPLOAD_DIR, filename)
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="File not found")
    return FileResponse(file_path)


@router.delete("/file/{filename}")
async def delete_file(filename: str):
    """Delete an uploaded file"""
    file_path = os.path.join(UPLOAD_DIR, filename)
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="File not found")
    
    os.remove(file_path)
    return {"message": "File deleted successfully"}