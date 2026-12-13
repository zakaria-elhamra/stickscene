# StickScene

Turn a narration script into a **timed scene sheet** for stickman and
explainer videos.

If you narrate over still images, one image sitting on screen too long kills
retention. StickScene splits your script into scenes of about 5 seconds each
(based on your narration speed) so the visual changes every 4-7 seconds, and
exports the result as:

- a **Markdown production sheet** (scene, time, narration, plus empty columns
  for the visual and on-screen text you plan per scene),
- a **CSV** for spreadsheets and editing tools,
- **SRT subtitles** timed to the same scenes.

No dependencies. Python 3.10+.

## Usage

```bash
python -m stickscene examples/episode-script.txt
python -m stickscene script.txt --wpm 140 --scene-seconds 6 --format csv -o scenes.csv
python -m stickscene script.txt --format srt -o subtitles.srt
cat script.txt | python -m stickscene - --format md
```

| Option | Default | Meaning |
|--------|---------|---------|
| `--wpm` | `150` | Narration speed in words per minute |
| `--scene-seconds` | `5` | Target seconds per scene (4-7 works well) |
| `--format` | `md` | `md`, `csv`, or `srt` |
| `--title` | `Scene sheet` | Title of the Markdown sheet |
| `-o, --out` | stdout | Write to a file instead |

## How it splits

Sentences are kept whole when they fit in one scene. Longer sentences are
split at clause boundaries (commas, semicolons, dashes) so the narration
still sounds natural when the visual changes mid-sentence, and tiny trailing
fragments are merged into the previous scene so nothing flashes on screen
for two words.

## Development

```bash
python -m unittest discover -s tests -v
```

## License

MIT — see [LICENSE](LICENSE).
