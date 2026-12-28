"""Offline regression tests. No microphone, Google account or Ollama service needed."""

import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

if sys.platform.startswith("linux"):
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    import jarvis_hybrid as h


@unittest.skipUnless(sys.platform.startswith("linux"), "Linux hybrid launcher")
class HybridTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = h.j.QApplication.instance() or h.j.QApplication([])

    def setUp(self):
        self.w = h.Hybrid(testing=True)
        self.w.has_key = True
        self.addCleanup(self.w.close)

    def test_draft_stays_local(self):
        w = self.w
        w.entry.setText("private draft")
        w.link = True
        w.route()
        self.assertFalse(w.online_mode)
        w.entry.clear()
        w.route()
        self.assertTrue(w.online_mode)

    def test_reconnect_leaves_mic_off(self):
        w = self.w
        w.link = True
        w.first = False
        w.route()
        w.call = h.j.Live("dummy", microphone=True)
        w.link = False
        w.route()
        self.assertTrue(w.call.stop)
        self.assertFalse(w.online_mode)
        w.call = None
        w.try_local_mic = False
        w.link = True
        w.route()
        self.assertTrue(w.online_mode)
        self.assertIsNone(w.call)

    def test_wake_and_stop(self):
        w = self.w
        w.hands_box.setChecked(True)
        w.wake_stop.clear()
        w.standby_result("hey jarvis", "")
        self.assertTrue(w.dialogue)
        w.voice_turn("stop listening")
        self.assertFalse(w.dialogue)
        self.assertTrue(w.hands)
        w.voice_turn("turn off microphone")
        self.assertFalse(w.hands)

    def test_alan_turn_blocks_recording(self):
        w = self.w
        w.hands = True
        w.dialogue = True
        w.watch_enabled = True
        w.link = False
        with patch.object(w, "toggle_mic") as start:
            w.local_state = "Speaking"
            w.auto_listen()
            start.assert_not_called()
            w.local_state = ""
            w.auto_listen()
            start.assert_called_once()

    def test_notes_are_separate(self):
        with (
            tempfile.TemporaryDirectory() as folder,
            patch.object(h, "STORE", Path(folder)),
            patch.object(h.j.memory_agent, "DB", Path(folder) / "online.db"),
        ):
            h.local_note("offline test note")
            self.assertIn("offline test note", h.local_note())
            self.assertNotIn("offline test note", h.j.memory_agent.context())

    def test_spoken_percentages(self):
        with patch.object(h.j, "control") as control:
            h.shortcut("hey jarvis set volume to thirty five percent")
            control.assert_called_once_with("volume", 35)
