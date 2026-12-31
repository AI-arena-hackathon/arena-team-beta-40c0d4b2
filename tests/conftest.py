"""Pytest configuration and fixtures."""
import os
import tempfile
from pathlib import Path

import pytest
import pytest_asyncio
from httpx import AsyncClient, ASGITransport

from src.patternpedia.main import app
from src.patternpedia.config import clear_settings_cache


@pytest.fixture(autouse=True)
def temp_db(monkeypatch):
    """Create a temporary database for each test."""
    with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as f:
        db_path = f.name
    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{db_path}")
    clear_settings_cache()
    yield db_path
    # Cleanup
    if os.path.exists(db_path):
        os.unlink(db_path)


@pytest_asyncio.fixture
async def async_client():
    """Create an async test client."""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        yield client


@pytest.fixture
def sample_craft_text():
    """Sample craft-related text for testing."""
    return """
    I've been working on a beautiful Victorian lace shawl using a traditional 
    Shetland lace pattern. The feather and fan stitch creates such a lovely 
    undulating edge. This Art Deco inspired geometric motif reminds me of 
    1920s design. The fair isle colorwork technique with its stranded knitting 
    is perfect for this project.
    """


@pytest.fixture
def sample_plain_text():
    """Sample plain text without craft motifs."""
    return """
    The weather today is quite nice. I went for a walk in the park 
    and saw some birds. The meeting tomorrow is at 2pm.
    """