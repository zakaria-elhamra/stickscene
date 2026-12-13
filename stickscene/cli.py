"""Command-line interface: ``stickscene script.txt --format md``."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from . import __version__
from .core import build_scenes
from .render import to_csv, to_markdown, to_srt

_RENDERERS = {"md": to_markdown, "csv": to_csv, "srt": to_srt}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="stickscene",
        description="Turn a narration script into a timed scene sheet "
        "for stickman / explainer videos.",
    )
    parser.add_argument("script", help="Path to the narration script (.txt), or - for stdin")
    parser.add_argument(
        "--wpm",
        type=int,
        default=150,
        help="Narration speed in words per minute (default: 150)",
    )
    parser.add_argument(
        "--scene-seconds",
        type=float,
        default=5.0,
        help="Target seconds per scene (default: 5; 4-7 keeps stills fresh)",
    )
    parser.add_argument(
        "--format",
        choices=sorted(_RENDERERS),
        default="md",
        help="Output format: md production sheet, csv, or srt subtitles",
    )
    parser.add_argument("--title", default="Scene sheet", help="Title for the Markdown sheet")
    parser.add_argument("-o", "--out", help="Write to this file instead of stdout")
    parser.add_argument("--version", action="version", version=f"stickscene {__version__}")
    args = parser.parse_args(argv)

    if args.script == "-":
        text = sys.stdin.read()
    else:
        text = Path(args.script).read_text(encoding="utf-8")

    scenes = build_scenes(text, words_per_minute=args.wpm, scene_seconds=args.scene_seconds)
    if not scenes:
        print("stickscene: the script is empty", file=sys.stderr)
        return 1

    renderer = _RENDERERS[args.format]
    output = renderer(scenes, title=args.title) if args.format == "md" else renderer(scenes)

    if args.out:
        Path(args.out).write_text(output, encoding="utf-8")
        print(f"Wrote {len(scenes)} scenes to {args.out}", file=sys.stderr)
    else:
        sys.stdout.write(output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
