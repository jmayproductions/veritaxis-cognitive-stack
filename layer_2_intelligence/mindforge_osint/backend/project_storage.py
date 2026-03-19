"""
FILE-BASED PROJECT STORAGE
Saves projects as JSON files to disk for true persistence
"""
from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
import json
import os
from pathlib import Path
from datetime import datetime

router = APIRouter(prefix="/projects", tags=["projects"])

# Storage directory
PROJECTS_DIR = Path("./saved_projects")
PROJECTS_DIR.mkdir(exist_ok=True)

class ProjectData(BaseModel):
    nodes: List[Dict[str, Any]]
    edges: List[Dict[str, Any]]
    fences: Optional[List[Dict[str, Any]]] = []

class ProjectMetadata(BaseModel):
    id: str
    name: str
    description: str
    createdAt: str
    lastModified: str
    nodeCount: int
    edgeCount: int
    fenceCount: int = 0

class SavedProject(BaseModel):
    metadata: ProjectMetadata
    data: ProjectData

@router.get("/list", response_model=List[ProjectMetadata])
async def list_projects():
    """List all saved projects"""
    projects = []
    
    for file_path in PROJECTS_DIR.glob("*.json"):
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                project = json.load(f)
                projects.append(project['metadata'])
        except Exception as e:
            print(f"Error reading {file_path}: {e}")
            continue
    
    # Sort by last modified (newest first)
    projects.sort(key=lambda x: x['lastModified'], reverse=True)
    
    return projects

@router.post("/save")
async def save_project(project: SavedProject):
    """Save a project to disk"""
    try:
        project_id = project.metadata.id
        file_path = PROJECTS_DIR / f"{project_id}.json"
        
        # Update last modified timestamp
        project.metadata.lastModified = datetime.utcnow().isoformat()
        
        # Update counts
        project.metadata.nodeCount = len(project.data.nodes)
        project.metadata.edgeCount = len(project.data.edges)
        project.metadata.fenceCount = len(project.data.fences or [])
        
        # Save to file
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(project.dict(), f, indent=2, ensure_ascii=False)
        
        return {
            "success": True,
            "message": f"Project '{project.metadata.name}' saved successfully",
            "projectId": project_id,
            "filePath": str(file_path)
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to save project: {str(e)}"
        )

@router.get("/load/{project_id}")
async def load_project(project_id: str):
    """Load a project from disk"""
    file_path = PROJECTS_DIR / f"{project_id}.json"
    
    if not file_path.exists():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Project not found: {project_id}"
        )
    
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            project = json.load(f)
        
        return project
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to load project: {str(e)}"
        )

@router.delete("/delete/{project_id}")
async def delete_project(project_id: str):
    """Delete a project from disk"""
    file_path = PROJECTS_DIR / f"{project_id}.json"
    
    if not file_path.exists():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Project not found: {project_id}"
        )
    
    try:
        os.remove(file_path)
        return {
            "success": True,
            "message": f"Project deleted successfully",
            "projectId": project_id
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to delete project: {str(e)}"
        )

@router.post("/export/{project_id}")
async def export_project(project_id: str):
    """Export project as downloadable JSON"""
    file_path = PROJECTS_DIR / f"{project_id}.json"
    
    if not file_path.exists():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Project not found: {project_id}"
        )
    
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            project = json.load(f)
        
        return project
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to export project: {str(e)}"
        )

@router.get("/stats")
async def get_storage_stats():
    """Get storage statistics"""
    try:
        project_files = list(PROJECTS_DIR.glob("*.json"))
        total_size = sum(f.stat().st_size for f in project_files)
        
        return {
            "totalProjects": len(project_files),
            "totalSizeBytes": total_size,
            "totalSizeMB": round(total_size / (1024 * 1024), 2),
            "storageDirectory": str(PROJECTS_DIR.absolute())
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get stats: {str(e)}"
        )
