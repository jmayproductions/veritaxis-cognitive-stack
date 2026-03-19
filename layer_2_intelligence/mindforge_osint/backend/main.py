from __future__ import annotations

import json
from typing import Generator, List
from datetime import datetime

from fastapi import Depends, FastAPI, HTTPException, Response, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session

from models import EventNode, Graph, SessionLocal, init_db
from schemas import (
    EventNodeCreate, EventNodeUpdate, EventNodeResponse,
    GraphCreate, GraphDetail, GraphSummary, GraphUpdate
)
from file_uploads import router as upload_router
from project_storage import router as project_router
# from ai_report import router as ai_router  # Temporarily disabled

app = FastAPI(title="MindForge OSINT API", version="1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

# Mount static files for uploaded media
app.mount("/storage", StaticFiles(directory="storage"), name="storage")

# Include routers
app.include_router(upload_router)
app.include_router(project_router)
# app.include_router(ai_router)  # Temporarily disabled


def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@app.on_event("startup")
def on_startup() -> None:
    init_db()


@app.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "ok", "version": "1.0", "type": "OSINT"}


# Event Node endpoints
@app.post("/events", response_model=EventNodeResponse, status_code=status.HTTP_201_CREATED)
def create_event_node(payload: EventNodeCreate, db: Session = Depends(get_db)) -> EventNodeResponse:
    event = EventNode(
        id=payload.id,
        title=payload.data.title,
        summary=payload.data.summary,
        timestamp=payload.data.timestamp,
        location_lat=payload.data.location.lat if payload.data.location else None,
        location_lon=payload.data.location.lon if payload.data.location else None,
        confidence=payload.data.confidence,
        tags=json.dumps(payload.data.tags),
        links=json.dumps(payload.data.links),
        media_files=json.dumps({
            "images": payload.data.images,
            "videos": payload.data.videos,
            "audio": payload.data.audio,
            "files": payload.data.files
        }),
        position_x=payload.position["x"],
        position_y=payload.position["y"]
    )
    db.add(event)
    db.commit()
    db.refresh(event)
    
    return EventNodeResponse(
        id=event.id,
        position={"x": event.position_x, "y": event.position_y},
        data={
            "title": event.title,
            "summary": event.summary,
            "timestamp": event.timestamp,
            "location": {
                "lat": event.location_lat,
                "lon": event.location_lon
            } if event.location_lat and event.location_lon else None,
            "links": json.loads(event.links or "[]"),
            "tags": json.loads(event.tags or "[]"),
            "confidence": event.confidence,
            **json.loads(event.media_files or "{}")
        },
        created_at=event.created_at,
        updated_at=event.updated_at
    )


@app.get("/events", response_model=List[EventNodeResponse])
def list_event_nodes(db: Session = Depends(get_db)) -> List[EventNodeResponse]:
    events = db.query(EventNode).order_by(EventNode.created_at.desc()).all()
    return [
        EventNodeResponse(
            id=event.id,
            position={"x": event.position_x, "y": event.position_y},
            data={
                "title": event.title,
                "summary": event.summary,
                "timestamp": event.timestamp,
                "location": {
                    "lat": event.location_lat,
                    "lon": event.location_lon
                } if event.location_lat and event.location_lon else None,
                "links": json.loads(event.links or "[]"),
                "tags": json.loads(event.tags or "[]"),
                "confidence": event.confidence,
                **json.loads(event.media_files or "{}")
            },
            created_at=event.created_at,
            updated_at=event.updated_at
        )
        for event in events
    ]


@app.get("/events/{event_id}", response_model=EventNodeResponse)
def get_event_node(event_id: str, db: Session = Depends(get_db)) -> EventNodeResponse:
    event = db.query(EventNode).filter(EventNode.id == event_id).first()
    if not event:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Event not found")
    
    media_data = json.loads(event.media_files or "{}")
    return EventNodeResponse(
        id=event.id,
        position={"x": event.position_x, "y": event.position_y},
        data={
            "title": event.title,
            "summary": event.summary,
            "timestamp": event.timestamp,
            "location": {
                "lat": event.location_lat,
                "lon": event.location_lon
            } if event.location_lat and event.location_lon else None,
            "links": json.loads(event.links or "[]"),
            "tags": json.loads(event.tags or "[]"),
            "confidence": event.confidence,
            **media_data
        },
        created_at=event.created_at,
        updated_at=event.updated_at
    )


# Graph endpoints (inherited from base MindForge)
@app.get("/graphs", response_model=List[GraphSummary])
def list_graphs(db: Session = Depends(get_db)) -> List[GraphSummary]:
    graphs = db.query(Graph).order_by(Graph.updated_at.desc()).all()
    return [GraphSummary.from_attributes(graph) for graph in graphs]


@app.post("/graphs", response_model=GraphSummary, status_code=status.HTTP_201_CREATED)
def create_graph(payload: GraphCreate, db: Session = Depends(get_db)) -> GraphSummary:
    graph = Graph(
        name=payload.name,
        description=payload.description,
        json_data=json.dumps(payload.graph.model_dump())
    )
    db.add(graph)
    db.commit()
    db.refresh(graph)
    return GraphSummary.from_attributes(graph)


@app.get("/graphs/{graph_id}", response_model=GraphDetail)
def get_graph(graph_id: int, db: Session = Depends(get_db)) -> GraphDetail:
    graph = db.get(Graph, graph_id)
    if not graph:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Graph not found")
    payload = json.loads(graph.json_data)
    return GraphDetail(
        id=graph.id,
        name=graph.name,
        description=graph.description,
        graph=payload,
        created_at=graph.created_at,
        updated_at=graph.updated_at
    )