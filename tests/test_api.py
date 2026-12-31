"""Tests for FastAPI endpoints."""
import pytest

from src.patternpedia.main import app


@pytest.mark.asyncio
async def test_health_endpoint(async_client):
    """Test health check endpoint."""
    response = await async_client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert "version" in data


@pytest.mark.asyncio
async def test_process_text_endpoint(async_client):
    """Test processing text to extract motifs."""
    response = await async_client.post(
        "/process",
        json={
            "source": "test_channel",
            "content": "I love this Victorian lace pattern with feather and fan stitch!",
            "posted_at": "2024-01-15T10:00:00"
        }
    )
    assert response.status_code == 200
    data = response.json()
    assert "post_id" in data
    assert "motifs_found" in data
    assert "motifs" in data
    assert data["motifs_found"] >= 0
    assert isinstance(data["motifs"], list)


@pytest.mark.asyncio
async def test_process_text_invalid_request(async_client):
    """Test processing text with invalid request."""
    response = await async_client.post(
        "/process",
        json={
            "source": "test_channel"
            # missing content
        }
    )
    assert response.status_code == 422  # Validation error


@pytest.mark.asyncio
async def test_get_top_motifs(async_client):
    """Test getting top motifs."""
    # First add some data
    await async_client.post(
        "/process",
        json={
            "source": "test",
            "content": "Beautiful cable stitch pattern for knitting",
            "posted_at": "2024-01-15T10:00:00"
        }
    )

    response = await async_client.get("/motifs/top?limit=10")
    assert response.status_code == 200
    data = response.json()
    assert "motifs" in data
    assert isinstance(data["motifs"], list)


@pytest.mark.asyncio
async def test_get_motif_timeline_not_found(async_client):
    """Test getting timeline for non-existent motif."""
    response = await async_client.get("/motifs/NonExistentMotif/timeline")
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_get_related_motifs(async_client):
    """Test getting related motifs."""
    response = await async_client.get("/motifs/AnyMotif/related?limit=5")
    assert response.status_code == 200
    data = response.json()
    assert data["motif"] == "AnyMotif"
    assert "related" in data
    assert isinstance(data["related"], list)