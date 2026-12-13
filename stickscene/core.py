"""Core logic: split a narration script into timed scenes.

StickScene was built for stickman / explainer video creators who narrate a
script over still images. A still that sits on screen too long kills
retention, so every scene is timed to a target duration (5 seconds by
default, based on the narration speed) and exported as a production sheet,
a CSV, or SRT subtitles.
"""

from __future__ import annotations

import math
import re
from dataclasses import dataclass

_SENTENCE_RE = re.compile(r"[^.!?…]+[.!?…]*", re.UNICODE)
_CLAUSE_RE = re.compile(r"[^,;:—]+[,;:—]*", re.UNICODE)


@dataclass
class Scene:
    """One timed scene of a video."""

    number: int
    start: float  # seconds
    end: float  # seconds
    narration: str

    @property
    def duration(self) -> float:
        return self.end - self.start

    @property
    def words(self) -> int:
        return len(self.narration.split())


def split_sentences(text: str) -> list[str]:
    """Split raw script text into clean sentences."""
    text = " ".join(text.split())
    if not text:
        return []
    return [s.strip() for s in _SENTENCE_RE.findall(text) if s.strip()]


def _chunk_words(text: str, max_words: int) -> list[str]:
    """Split a long sentence into chunks of at most ``max_words`` words.

    Prefers clause boundaries (commas, semicolons, dashes) so the narration
    still sounds natural when a scene changes mid-sentence.
    """
    if len(text.split()) <= max_words:
        return [text]

    chunks: list[str] = []
    current: list[str] = []
    current_words = 0
    for clause in (c.strip() for c in _CLAUSE_RE.findall(text)):
        if not clause:
            continue
        clause_words = clause.split()
        if len(clause_words) > max_words:
            # A single clause longer than a whole scene: hard-split by words.
            if current:
                chunks.append(" ".join(current))
                current, current_words = [], 0
            for i in range(0, len(clause_words), max_words):
                chunks.append(" ".join(clause_words[i : i + max_words]))
            continue
        if current_words + len(clause_words) > max_words and current:
            chunks.append(" ".join(current))
            current, current_words = [], 0
        current.append(clause)
        current_words += len(clause_words)
    if current:
        chunks.append(" ".join(current))
    return chunks


def build_scenes(
    text: str,
    *,
    words_per_minute: int = 150,
    scene_seconds: float = 5.0,
) -> list[Scene]:
    """Build timed scenes from a narration script.

    Args:
        text: The full narration script.
        words_per_minute: Narration speed. 150 wpm is a typical pace for
            English explainer narration; 130-140 suits a calmer delivery.
        scene_seconds: Target seconds per scene. 4-7s keeps still images
            from sitting on screen long enough to bore the viewer.

    Returns:
        Scenes with cumulative start/end times, in order.
    """
    if words_per_minute <= 0:
        raise ValueError("words_per_minute must be positive")
    if scene_seconds <= 0:
        raise ValueError("scene_seconds must be positive")

    max_words = max(1, math.ceil(words_per_minute / 60 * scene_seconds))
    seconds_per_word = 60 / words_per_minute

    pieces: list[str] = []
    for sentence in split_sentences(text):
        pieces.extend(_chunk_words(sentence, max_words))

    # Pack pieces into scenes up to the word budget, so short sentences
    # share a scene instead of flashing by, while breaks still land on
    # sentence and clause boundaries.
    merged: list[str] = []
    current: list[str] = []
    current_words = 0
    for piece in pieces:
        piece_words = len(piece.split())
        if current and current_words + piece_words > max_words:
            merged.append(" ".join(current))
            current, current_words = [], 0
        current.append(piece)
        current_words += piece_words
    if current:
        merged.append(" ".join(current))

    scenes: list[Scene] = []
    clock = 0.0
    for index, narration in enumerate(merged, start=1):
        duration = max(1.0, len(narration.split()) * seconds_per_word)
        scenes.append(
            Scene(number=index, start=clock, end=clock + duration, narration=narration)
        )
        clock += duration
    return scenes


def format_timestamp(seconds: float, *, srt: bool = False) -> str:
    """Format seconds as ``MM:SS`` (or ``HH:MM:SS,mmm`` for SRT)."""
    if srt:
        millis = round(seconds * 1000)
        hours, millis = divmod(millis, 3_600_000)
        minutes, millis = divmod(millis, 60_000)
        secs, millis = divmod(millis, 1000)
        return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"
    total = round(seconds)
    minutes, secs = divmod(total, 60)
    return f"{minutes:02d}:{secs:02d}"
