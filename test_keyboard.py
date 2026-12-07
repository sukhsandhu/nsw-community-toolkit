"""Exercise the offline desktop on a machine with Tk and a display."""

import time
import tkinter as tk
import unittest

from device_desk import Desk


class KeyboardDemoTest(unittest.TestCase):
    def setUp(self):
        try:
            self.root = tk.Tk()
        except tk.TclError as error:
            self.skipTest(f"A graphical desktop is required: {error}")
        self.desk = Desk(self.root)
        self.addCleanup(self.desk.close)
        self.root.update()
        self.root.focus_force()
        self.root.update()

    def press(self, key):
        widget = self.root.focus_get()
        self.assertIsNotNone(widget)
        widget.event_generate(f"<KeyPress-{key}>")
        widget.event_generate(f"<KeyRelease-{key}>")
        self.root.update()

    def settle(self):
        limit = time.monotonic() + 3
        while self.desk.busy and time.monotonic() < limit:
            self.root.update()
            time.sleep(0.01)
        self.assertFalse(self.desk.busy)

    def test_keyboard_only_demo(self):
        self.press("F6")
        self.assertIs(self.root.focus_get(), self.desk.tree)
        self.assertEqual(self.desk.selected().key, "fan.hall")
        self.press("F7")
        self.assertTrue(self.desk.large_type.get())
        self.assertEqual(self.desk.tree.cget("style"), "LargeType.Treeview")
        self.assertGreater(int(self.desk.style.lookup("LargeType.Treeview", "rowheight")),
                           self.desk.fonts[0].metrics("linespace"))
        self.press("Tab")
        self.assertIs(self.root.focus_get(), self.desk.on)
        self.press("space")
        self.settle()
        self.assertEqual(self.desk.selected().state, "on")
        self.assertIn("Reported state: on", self.desk.status.get())
        self.press("F6")
        self.assertEqual(self.desk.tree.focus(), "fan.hall")
        self.press("Down")
        self.assertEqual(self.desk.selected().key, "light.welcome")
        self.desk.tree.set("light.welcome", "state", "stale")
        self.press("F5")
        self.settle()
        self.assertEqual(self.desk.tree.set("light.welcome", "state"), "on")
        self.assertEqual(self.desk.selected().key, "light.welcome")
        self.assertEqual(self.desk.tree.focus(), "light.welcome")
        self.press("Down")
        self.press("Down")
        self.assertEqual(self.desk.selected().key, "sensor.temperature")
        self.assertTrue(self.desk.on.instate(["disabled"]))
        self.assertTrue(self.desk.off.instate(["disabled"]))
        self.press("F7")
        self.assertFalse(self.desk.large_type.get())
        self.assertEqual(self.desk.tree.cget("style"), "Treeview")
        self.assertEqual([face.cget("size") for face in self.desk.fonts], self.desk.original_sizes)


if __name__ == "__main__":
    unittest.main()
