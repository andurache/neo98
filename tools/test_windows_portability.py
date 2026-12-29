# SPDX-License-Identifier: GPL-2.0-or-later
"""Tests for the platform-independent pieces of the Windows port."""
import os
from pathlib import Path
import tempfile
import unittest
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))

from host_build_options import resolve
from file_lock import exclusive_lock, is_locked


class WindowsPortabilityTests(unittest.TestCase):
    def test_windows_target_selects_vulkan(self):
        from unittest.mock import patch
        with patch("host_build_options.sys.platform", "win32"), \
             patch("host_build_options.platform.machine", return_value="AMD64"):
            self.assertEqual(resolve(), ("windows-x64", "vulkan"))

    def test_windows_target_is_not_a_cross_compile(self):
        from unittest.mock import patch
        with patch("host_build_options.sys.platform", "win32"), \
             patch("host_build_options.platform.machine", return_value="AMD64"):
            with self.assertRaisesRegex(RuntimeError, "cannot build"):
                resolve("linux-x64")

    def test_file_lock_can_be_acquired_and_released(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "build.lock"
            with exclusive_lock(path):
                self.assertTrue(path.exists())
            self.assertFalse(is_locked(path))


if __name__ == "__main__":
    unittest.main()
