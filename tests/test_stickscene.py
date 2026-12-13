import unittest

from stickscene.core import build_scenes, format_timestamp, split_sentences
from stickscene.render import to_csv, to_markdown, to_srt

SCRIPT = (
    "Six inches of fast-moving water can knock a grown man off his feet. "
    "Milo did not know that when he stepped off the curb, into the flooded "
    "street, with the water already pulling at his shoes. "
    "He had two choices: the fast route through the underpass, or the long "
    "safe route up the hill."
)


class TestSplitSentences(unittest.TestCase):
    def test_splits_on_punctuation(self):
        self.assertEqual(len(split_sentences(SCRIPT)), 3)

    def test_empty_text(self):
        self.assertEqual(split_sentences("   "), [])

    def test_collapses_whitespace(self):
        self.assertEqual(split_sentences("One.\n\nTwo."), ["One.", "Two."])


class TestBuildScenes(unittest.TestCase):
    def test_scenes_are_contiguous_and_numbered(self):
        scenes = build_scenes(SCRIPT)
        self.assertGreater(len(scenes), 3)
        for index, scene in enumerate(scenes, start=1):
            self.assertEqual(scene.number, index)
            self.assertGreater(scene.end, scene.start)
        for previous, current in zip(scenes, scenes[1:]):
            self.assertAlmostEqual(previous.end, current.start)

    def test_no_scene_is_a_two_word_flash(self):
        scenes = build_scenes(SCRIPT)
        for scene in scenes:
            self.assertGreater(scene.words, 2)

    def test_slower_narration_means_longer_video(self):
        fast = build_scenes(SCRIPT, words_per_minute=180)
        slow = build_scenes(SCRIPT, words_per_minute=120)
        self.assertGreater(slow[-1].end, fast[-1].end)

    def test_hyphenated_words_are_not_split(self):
        scenes = build_scenes(SCRIPT)
        for scene in scenes:
            self.assertFalse(scene.narration.endswith("fast-"))

    def test_invalid_arguments(self):
        with self.assertRaises(ValueError):
            build_scenes(SCRIPT, words_per_minute=0)
        with self.assertRaises(ValueError):
            build_scenes(SCRIPT, scene_seconds=0)


class TestRender(unittest.TestCase):
    def setUp(self):
        self.scenes = build_scenes(SCRIPT)

    def test_markdown_sheet(self):
        sheet = to_markdown(self.scenes, title="Episode 1")
        self.assertIn("# Episode 1", sheet)
        self.assertIn("| 1 |", sheet)

    def test_csv_has_header_and_rows(self):
        rows = to_csv(self.scenes).strip().splitlines()
        self.assertEqual(len(rows), len(self.scenes) + 1)
        self.assertTrue(rows[0].startswith("scene,start_s,end_s"))

    def test_srt_timestamps(self):
        srt = to_srt(self.scenes)
        self.assertIn("00:00:00,000 -->", srt)

    def test_format_timestamp(self):
        self.assertEqual(format_timestamp(65), "01:05")
        self.assertEqual(format_timestamp(65.25, srt=True), "00:01:05,250")


if __name__ == "__main__":
    unittest.main()
