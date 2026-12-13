"""Render scenes as a Markdown production sheet, CSV, or SRT subtitles."""

from __future__ import annotations

import csv
import io

from .core import Scene, format_timestamp


def to_markdown(scenes: list[Scene], *, title: str = "Scene sheet") -> str:
    total = scenes[-1].end if scenes else 0.0
    lines = [
        f"# {title}",
        "",
        f"{len(scenes)} scenes · {format_timestamp(total)} total",
        "",
        "| # | Time | Narration | Visual | On-screen text |",
        "|---|------|-----------|--------|----------------|",
    ]
    for scene in scenes:
        narration = scene.narration.replace("|", "\\|")
        lines.append(
            f"| {scene.number} | {format_timestamp(scene.start)}-{format_timestamp(scene.end)} "
            f"| {narration} |  |  |"
        )
    lines.append("")
    return "\n".join(lines)


def to_csv(scenes: list[Scene]) -> str:
    buffer = io.StringIO()
    writer = csv.writer(buffer)
    writer.writerow(["scene", "start_s", "end_s", "duration_s", "narration", "visual", "on_screen_text"])
    for scene in scenes:
        writer.writerow(
            [
                scene.number,
                f"{scene.start:.2f}",
                f"{scene.end:.2f}",
                f"{scene.duration:.2f}",
                scene.narration,
                "",
                "",
            ]
        )
    return buffer.getvalue()


def to_srt(scenes: list[Scene]) -> str:
    blocks = []
    for scene in scenes:
        blocks.append(
            f"{scene.number}\n"
            f"{format_timestamp(scene.start, srt=True)} --> {format_timestamp(scene.end, srt=True)}\n"
            f"{scene.narration}"
        )
    return "\n\n".join(blocks) + ("\n" if blocks else "")
