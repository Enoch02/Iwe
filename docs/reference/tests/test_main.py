# SPDX-License-Identifier: GPL-3.0-or-later
"""Tests for application file-open routing."""

import unittest
from types import ModuleType
from unittest.mock import Mock
from unittest.mock import patch

from gi.repository import Gio

window_module = ModuleType("iwe.window")
window_module.IweWindow = object
with patch.dict("sys.modules", {"iwe.window": window_module}):
    from iwe.main import IweApplication


class ApplicationTests(unittest.TestCase):
    def test_open_routes_each_file_to_window_tabs(self) -> None:
        app = IweApplication("test")
        window = Mock()
        app._window = Mock(return_value=window)
        files = [
            Gio.File.new_for_path("/tmp/one.md"),
            Gio.File.new_for_path("/tmp/two.md"),
        ]

        app.do_open(files, len(files), "")

        opened = [call.args[0].get_uri() for call in window.add_document.call_args_list]
        self.assertEqual(opened, [file.get_uri() for file in files])
        window.present.assert_called_once_with()


if __name__ == "__main__":
    unittest.main()
