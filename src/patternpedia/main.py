"""FastAPI application for Patternpedia Curator Bot."""
from contextlib import asynccontextmanager
from typing import Optional

from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field

from .config import get_settings
from .database import (
    init_db,
    upsert_motif,
    insert_post,
    link_motif_to_post,
    get_top_motifs,
    get_motif_timeline,
    get_related_motifs,
)
from .nlp import create_extractor, ExtractedMotif
from .slack_bot import setup_slack_routes


class HealthResponse(BaseModel):
    """Health check response."""
    status: str = "ok"
    version: str = "0.1.0"


class ProcessTextRequest(BaseModel):
    """Request to process text and extract motifs."""
    source: str = Field(..., description="Source identifier (e.g., channel name, file name)")
    content: str = Field(..., description="Text content to process")
    posted_at: Optional[str] = Field(None, description="ISO format timestamp")


class ProcessTextResponse(BaseModel):
    """Response after processing text."""
    post_id: int
    motifs_found: int
    motifs: list[dict]


class MotifResponse(BaseModel):
    """Single motif response."""
    name: str
    description: str
    frequency: int
    first_seen: str
    last_seen: str


class TopMotifsResponse(BaseModel):
    """Top motifs response."""
    motifs: list[MotifResponse]


class TimelineResponse(BaseModel):
    """Motif timeline response."""
    motif: str
    timeline: list[dict]


class RelatedMotifsResponse(BaseModel):
    """Related motifs response."""
    motif: str
    related: list[dict]


extractor = create_extractor()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan handler."""
    init_db()
    yield


app = FastAPI(
    title="Patternpedia Curator Bot",
    description="Curates, tags, and visualizes recurring craft motifs from community archives",
    version="0.1.0",
    lifespan=lifespan,
)

# Setup Slack routes if credentials are available
setup_slack_routes(app)


@app.get("/health", response_model=HealthResponse)
async def health_check() -> HealthResponse:
    """Health check endpoint."""
    return HealthResponse()


@app.post("/process", response_model=ProcessTextResponse)
async def process_text(request: ProcessTextRequest) -> ProcessTextResponse:
    """Process text content and extract motifs."""
    # Insert the post
    post_id = insert_post(request.source, request.content, request.posted_at)

    # Extract motifs
    extracted = extractor.extract_motifs(request.content)

    # Store motifs and link to post
    motif_data = []
    for motif in extracted:
        motif_id = upsert_motif(motif.name, motif.description)
        link_motif_to_post(motif_id, post_id, motif.context, motif.confidence)
        motif_data.append({
            "name": motif.name,
            "description": motif.description,
            "confidence": motif.confidence,
        })

    return ProcessTextResponse(
        post_id=post_id,
        motifs_found=len(motif_data),
        motifs=motif_data,
    )


@app.get("/motifs/top", response_model=TopMotifsResponse)
async def get_top_motifs_endpoint(limit: int = Query(10, ge=1, le=100)) -> TopMotifsResponse:
    """Get top motifs by frequency."""
    motifs = get_top_motifs(limit)
    return TopMotifsResponse(
        motifs=[
            MotifResponse(
                name=m["name"],
                description=m["description"],
                frequency=m["frequency"],
                first_seen=m["first_seen"],
                last_seen=m["last_seen"],
            )
            for m in motifs
        ]
    )


@app.get("/motifs/{motif_name}/timeline", response_model=TimelineResponse)
async def get_motif_timeline_endpoint(motif_name: str) -> TimelineResponse:
    """Get timeline for a specific motif."""
    timeline = get_motif_timeline(motif_name)
    if not timeline:
        raise HTTPException(status_code=404, detail=f"Motif '{motif_name}' not found")
    return TimelineResponse(motif=motif_name, timeline=timeline)


@app.get("/motifs/{motif_name}/related", response_model=RelatedMotifsResponse)
async def get_related_motifs_endpoint(
    motif_name: str,
    limit: int = Query(5, ge=1, le=20)
) -> RelatedMotifsResponse:
    """Get motifs related to a specific motif."""
    related = get_related_motifs(motif_name, limit)
    return RelatedMotifsResponse(motif=motif_name, related=related)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=get_settings().port)