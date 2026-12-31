import unittest
from unittest.mock import patch

from music_box_designer import generate_draft, get_note_count_and_length
from music_box_designer.draft import Draft
from music_box_designer.emid import EmidFile, EmidNote, EmidTrack


class DraftSpacingTests(unittest.TestCase):
    def setUp(self):
        # Two marks in one lane, 4 mm apart before scaling. The minimum is 7 mm.
        track = EmidTrack(notes=[EmidNote(0, 0), EmidNote(0, 4)])
        loader = patch.object(EmidFile, "load_from_file", return_value=EmidFile([track]))
        loader.start()
        self.addCleanup(loader.stop)

    def test_count_and_length_use_final_spacing(self):
        self.assertEqual(get_note_count_and_length("test.emid"), (1, 0))
        self.assertEqual(get_note_count_and_length("test.emid", scale=2), (2, 8))
        self.assertEqual(get_note_count_and_length("test.emid", scale=1.75), (2, 7))

    def test_filter_can_be_disabled(self):
        result = get_note_count_and_length("test.emid", scale=0.5, skip_near_notes=False)
        self.assertEqual(result, (2, 2))

    def test_render_uses_the_same_marks_and_scale_as_the_count(self):
        with patch.object(Draft, "export_pics", autospec=True) as export:
            generate_draft("test.emid", scale=2)
        draft = export.call_args.args[0]
        scale = export.call_args.kwargs.get("scale", 1)
        positions = [n.time * draft.preset.length_mm_per_beat * scale for n in draft.notes]
        self.assertEqual(positions, [0, 8])
