"""Tests for database module."""
import pytest

from src.patternpedia.database import (
    init_db,
    upsert_motif,
    insert_post,
    link_motif_to_post,
    get_top_motifs,
    get_motif_timeline,
    get_related_motifs,
)


def test_init_db(temp_db):
    """Test database initialization."""
    init_db()
    # If no exception, tables created successfully
    from src.patternpedia.database import get_connection
    with get_connection() as conn:
        tables = conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table'"
        ).fetchall()
        table_names = {t["name"] for t in tables}
        assert "motifs" in table_names
        assert "posts" in table_names
        assert "motif_occurrences" in table_names
        assert "motif_relations" in table_names


def test_upsert_motif(temp_db):
    """Test upserting motifs."""
    init_db()
    motif_id = upsert_motif("Feather and Fan", "A classic lace pattern")
    assert motif_id == 1

    # Upsert same motif should increment frequency
    motif_id2 = upsert_motif("Feather and Fan", "Updated description")
    assert motif_id2 == 1

    motifs = get_top_motifs()
    assert len(motifs) == 1
    assert motifs[0]["name"] == "Feather and Fan"
    assert motifs[0]["frequency"] == 2
    assert motifs[0]["description"] == "Updated description"


def test_insert_post(temp_db):
    """Test inserting posts."""
    init_db()
    post_id = insert_post("test_channel", "This is a test post", "2024-01-15T10:00:00")
    assert post_id == 1


def test_link_motif_to_post(temp_db):
    """Test linking motifs to posts."""
    init_db()
    motif_id = upsert_motif("Cable Stitch", "Textured knitting pattern")
    post_id = insert_post("knitting_chat", "Love this cable stitch pattern!")

    link_motif_to_post(motif_id, post_id, "cable stitch pattern", 0.9)

    from src.patternpedia.database import get_connection
    with get_connection() as conn:
        row = conn.execute(
            "SELECT * FROM motif_occurrences WHERE motif_id=? AND post_id=?",
            (motif_id, post_id)
        ).fetchone()
        assert row is not None
        assert row["confidence"] == 0.9


def test_get_top_motifs(temp_db):
    """Test getting top motifs."""
    init_db()
    upsert_motif("Motif A", "Desc A")
    upsert_motif("Motif B", "Desc B")
    upsert_motif("Motif B", "Desc B again")  # frequency 2
    upsert_motif("Motif C", "Desc C")
    upsert_motif("Motif C", "Desc C again")
    upsert_motif("Motif C", "Desc C third")  # frequency 3

    top = get_top_motifs(limit=2)
    assert len(top) == 2
    assert top[0]["name"] == "Motif C"
    assert top[0]["frequency"] == 3
    assert top[1]["name"] == "Motif B"
    assert top[1]["frequency"] == 2


def test_get_motif_timeline(temp_db):
    """Test getting motif timeline."""
    init_db()
    motif_id = upsert_motif("Lace Pattern", "Delicate lace")
    post1 = insert_post("source1", "First post", "2024-01-01T10:00:00")
    post2 = insert_post("source2", "Second post", "2024-01-02T10:00:00")
    link_motif_to_post(motif_id, post1, "context 1", 0.8)
    link_motif_to_post(motif_id, post2, "context 2", 0.9)

    timeline = get_motif_timeline("Lace Pattern")
    assert len(timeline) == 2
    assert timeline[0]["source"] == "source1"
    assert timeline[1]["source"] == "source2"


def test_get_related_motifs(temp_db):
    """Test getting related motifs."""
    init_db()
    # This test just verifies the function runs without error
    # (relations are not auto-created in current implementation)
    related = get_related_motifs("NonExistent")
    assert related == []