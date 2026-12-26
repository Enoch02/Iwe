# SPDX-License-Identifier: GPL-3.0-or-later
"""Tests for the per-document loading coordinator."""

from pathlib import Path
from threading import get_ident
import tempfile
import unittest
from unittest.mock import patch

from gi.repository import Gio, GLib

from iwe.document_tab import DocumentTab
from iwe.renderer import RenderResult


class _View:
    def __init__(self) -> None:
        self.loaded: tuple[str, str, str] | None = None

    def load_document(self, title: str, body_html: str, base_uri: str) -> None:
        self.loaded = (title, body_html, base_uri)


class DocumentTabTests(unittest.TestCase):
    def test_load_reads_renders_and_updates_title(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "A & B.md"
            path.write_text("# Hello\n\nBody", encoding="utf-8")
            file = Gio.File.new_for_path(str(path))
            view = _View()
            titles: list[str] = []
            loop = GLib.MainLoop()

            def loaded(title: str) -> None:
                titles.append(title)
                loop.quit()

            tab = DocumentTab(file, view, loaded)
            tab.load()
            loop.run()

        self.assertEqual(titles, ["A & B.md"])
        self.assertEqual(tab.title, "A & B.md")
        self.assertIsNotNone(view.loaded)
        assert view.loaded is not None
        self.assertEqual(view.loaded[0], "A & B.md")
        self.assertIn("<h1 id=\"hello\">Hello</h1>", view.loaded[1])
        self.assertEqual(view.loaded[2], file.get_parent().get_uri() + "/")

    def test_base_uri_uses_canonical_directory_for_symlink(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            real_directory = root / "real"
            real_directory.mkdir()
            target = real_directory / "doc.md"
            target.write_text("# Hello", encoding="utf-8")
            links = root / "links"
            links.mkdir()
            link = links / "doc.md"
            link.symlink_to(target)
            view = _View()
            loop = GLib.MainLoop()

            def loaded(_title: str) -> None:
                loop.quit()

            tab = DocumentTab(Gio.File.new_for_path(str(link)), view, loaded)
            tab.load()
            loop.run()
            expected = Gio.File.new_for_path(str(real_directory)).get_uri() + "/"

        self.assertIsNotNone(view.loaded)
        assert view.loaded is not None
        self.assertEqual(view.loaded[2], expected)

    def test_large_document_renders_off_main_loop(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "large.md"
            path.write_text("x" * (256 * 1024 + 1), encoding="utf-8")
            view = _View()
            loop = GLib.MainLoop()
            main_thread = get_ident()
            render_threads: list[int] = []

            def render_in_worker(_text: str) -> RenderResult:
                render_threads.append(get_ident())
                return RenderResult("<p>rendered</p>", ())

            def loaded(_title: str) -> None:
                loop.quit()

            tab = DocumentTab(Gio.File.new_for_path(str(path)), view, loaded)
            with patch("iwe.document_tab.render", side_effect=render_in_worker):
                tab.load()
                loop.run()

        self.assertEqual(len(render_threads), 1)
        self.assertNotEqual(render_threads[0], main_thread)
        self.assertIsNotNone(view.loaded)


if __name__ == "__main__":
    unittest.main()
