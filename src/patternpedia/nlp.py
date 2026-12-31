"""NLP module for motif extraction from text (lightweight, no external ML deps)."""
import re
from dataclasses import dataclass
from typing import Optional


@dataclass
class ExtractedMotif:
    """Represents a motif extracted from text."""
    name: str
    description: str
    confidence: float
    context: str


class MotifExtractor:
    """Extracts craft motifs from text using keyword and pattern matching."""

    # Craft-related keywords that indicate potential motifs
    MOTIF_KEYWORDS = {
        "pattern", "motif", "design", "stitch", "weave", "knit", "crochet",
        "embroidery", "quilt", "patchwork", "applique", "lace", "cable",
        "fair isle", "intarsia", "brioche", "double knit", "entrelac",
        "mosaic", "stranded", "colorwork", "texture", "rib", "seed stitch",
        "garter", "stockinette", "reverse stockinette", "basket weave",
        "herringbone", "chevron", "argyle", "houndstooth", "plaid", "tartan",
        "ikat", "batik", "tie-dye", "shibori", "block print", "screen print",
        "floral", "geometric", "abstract", "paisley", "damask", "toile",
        "chintz", "crewel", "cross stitch", "needlepoint", "tapestry",
        "macrame", "tatting", "bobbin lace", "needle lace", "filet crochet",
        "tunisian crochet", "hairpin lace", "broomstick lace", "amigurumi",
        "granny square", "ripple", "shell", "cluster", "popcorn", "puff stitch"
    }

    # Era/time period indicators
    ERA_KEYWORDS = {
        "victorian", "edwardian", "art nouveau", "art deco", "mid-century",
        "modernist", "postmodern", "contemporary", "traditional", "vintage",
        "antique", "retro", "1920s", "1930s", "1940s", "1950s", "1960s",
        "1970s", "1980s", "1990s", "2000s", "2010s", "2020s",
        "medieval", "renaissance", "baroque", "rococo", "georgian",
        "regency", "arts and crafts", "bauhaus", "memphis design"
    }

    def __init__(self):
        """Initialize the extractor."""
        # Compile regex for sentence splitting
        self._sentence_re = re.compile(r'(?<=[.!?])\s+')

    def extract_motifs(self, text: str) -> list[ExtractedMotif]:
        """Extract motifs from the given text."""
        motifs = []

        # Extract from sentences containing motif keywords
        sentences = self._split_sentences(text)
        for sent in sentences:
            motif = self._extract_from_sentence(sent, text)
            if motif:
                motifs.append(motif)

        # Extract from custom pattern matching
        motifs.extend(self._extract_from_patterns(text))

        # Deduplicate by name (keep highest confidence)
        seen = {}
        for motif in motifs:
            key = motif.name.lower()
            if key not in seen or motif.confidence > seen[key].confidence:
                seen[key] = motif

        return list(seen.values())

    def _split_sentences(self, text: str) -> list[str]:
        """Split text into sentences."""
        return [s.strip() for s in self._sentence_re.split(text) if s.strip()]

    def _extract_from_sentence(self, sentence: str, full_text: str) -> Optional[ExtractedMotif]:
        """Extract motif from a sentence containing craft keywords."""
        sent_lower = sentence.lower()

        # Check for motif keywords
        matched_keywords = [kw for kw in self.MOTIF_KEYWORDS if kw in sent_lower]
        if not matched_keywords:
            return None

        # Find the best noun phrase around the keyword
        name = self._extract_noun_phrase(sentence, matched_keywords[0])
        if not name or len(name) < 3 or len(name) > 50:
            name = matched_keywords[0].title()

        # Calculate confidence based on keyword matches
        confidence = min(0.5 + len(matched_keywords) * 0.15, 0.95)

        # Get surrounding context
        idx = full_text.lower().find(sentence.lower())
        if idx >= 0:
            start = max(0, idx - 100)
            end = min(len(full_text), idx + len(sentence) + 100)
            context = full_text[start:end].strip()
        else:
            context = sentence

        # Extract era if present
        era = self._extract_era(context)
        description = f"Craft motif: {', '.join(matched_keywords)}"
        if era:
            description += f" (Era: {era})"

        return ExtractedMotif(
            name=name,
            description=description,
            confidence=confidence,
            context=context
        )

    def _extract_noun_phrase(self, sentence: str, keyword: str) -> Optional[str]:
        """Extract a noun phrase containing the keyword."""
        # Simple heuristic: find words around the keyword
        words = sentence.split()
        try:
            kw_idx = next(i for i, w in enumerate(words) if keyword.lower() in w.lower())
        except StopIteration:
            return None

        # Expand to include nearby adjectives/nouns (simple window)
        start = max(0, kw_idx - 3)
        end = min(len(words), kw_idx + 4)
        phrase = " ".join(words[start:end]).strip(".,!?")

        # Clean up
        phrase = re.sub(r'^(a|an|the|this|that|my|your)\s+', '', phrase, flags=re.IGNORECASE)
        return phrase if len(phrase) >= 3 else None

    def _extract_from_patterns(self, text: str) -> list[ExtractedMotif]:
        """Extract motifs using regex patterns for common craft terms."""
        motifs = []
        text_lower = text.lower()

        # Pattern for "X pattern" or "X motif" or "X stitch"
        patterns = [
            r"\b(\w+(?:\s+\w+)?)\s+(?:pattern|motif|stitch|design|technique)\b",
            r"\b(?:pattern|motif|stitch|design)\s+(?:called|named|:)\s+(\w+(?:\s+\w+)?)\b",
        ]

        for pattern in patterns:
            for match in re.finditer(pattern, text_lower, re.IGNORECASE):
                name = match.group(1).strip()
                if len(name) >= 3 and len(name) <= 50:
                    # Get context
                    start = max(0, match.start() - 100)
                    end = min(len(text), match.end() + 100)
                    context = text[start:end].strip()

                    era = self._extract_era(context)
                    description = f"Extracted motif: {name}"
                    if era:
                        description += f" (Era: {era})"

                    motifs.append(ExtractedMotif(
                        name=name.title(),
                        description=description,
                        confidence=0.7,
                        context=context
                    ))

        return motifs

    def _extract_era(self, text: str) -> Optional[str]:
        """Extract era/time period from text."""
        text_lower = text.lower()
        for era in self.ERA_KEYWORDS:
            if era in text_lower:
                return era.title()
        return None


def create_extractor() -> MotifExtractor:
    """Factory function to create a MotifExtractor instance."""
    return MotifExtractor()