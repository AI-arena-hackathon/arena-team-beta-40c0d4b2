"""Tests for NLP module."""
import pytest

from src.patternpedia.nlp import create_extractor, MotifExtractor


def test_extractor_creation():
    """Test extractor can be created."""
    extractor = create_extractor()
    assert isinstance(extractor, MotifExtractor)


def test_extract_motifs_from_craft_text(sample_craft_text):
    """Test extracting motifs from craft-related text."""
    extractor = create_extractor()
    motifs = extractor.extract_motifs(sample_craft_text)

    # Should find at least some motifs
    assert len(motifs) > 0

    # Check for expected motifs
    motif_names = [m.name.lower() for m in motifs]
    # At least one craft-related term should be found
    craft_terms = ["lace", "pattern", "stitch", "fair isle", "motif", "colorwork", "knitting", "victorian", "art deco"]
    found = any(any(term in name for term in craft_terms) for name in motif_names)
    assert found, f"No craft motifs found in: {motif_names}"


def test_extract_motifs_from_plain_text(sample_plain_text):
    """Test extracting motifs from plain text (should find few or none)."""
    extractor = create_extractor()
    motifs = extractor.extract_motifs(sample_plain_text)

    # Plain text shouldn't have many craft motifs
    # (may find some false positives but should be minimal)
    assert len(motifs) <= 3


def test_extract_era():
    """Test era extraction."""
    extractor = create_extractor()

    text_with_era = "This Victorian lace pattern is beautiful"
    era = extractor._extract_era(text_with_era)
    assert era == "Victorian"

    text_without_era = "This pattern is beautiful"
    era = extractor._extract_era(text_without_era)
    assert era is None


def test_confidence_scoring():
    """Test that confidence scores are reasonable."""
    extractor = create_extractor()

    text = "The feather and fan stitch pattern is a classic lace motif"
    motifs = extractor.extract_motifs(text)

    for motif in motifs:
        assert 0.0 <= motif.confidence <= 1.0


def test_deduplication():
    """Test that duplicate motifs are deduplicated."""
    extractor = create_extractor()

    text = "lace pattern lace pattern lace motif"
    motifs = extractor.extract_motifs(text)

    # Should deduplicate by name (case-insensitive)
    names = [m.name.lower() for m in motifs]
    assert len(names) == len(set(names))


def test_motif_structure():
    """Test that extracted motifs have all required fields."""
    extractor = create_extractor()

    text = "This fair isle pattern uses stranded colorwork"
    motifs = extractor.extract_motifs(text)

    for motif in motifs:
        assert hasattr(motif, "name")
        assert hasattr(motif, "description")
        assert hasattr(motif, "confidence")
        assert hasattr(motif, "context")
        assert isinstance(motif.name, str)
        assert isinstance(motif.description, str)
        assert isinstance(motif.confidence, float)
        assert isinstance(motif.context, str)