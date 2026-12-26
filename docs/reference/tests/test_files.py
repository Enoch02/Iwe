# SPDX-License-Identifier: GPL-3.0-or-later
"""Tests for document identity, decoding, and asynchronous reads."""

from pathlib import Path
import tempfile
import unittest

from gi.repository import Gio, GLib

from iwe.files import (
    FileReadError,
    FileReadResult,
    canonical_uri,
    decode_utf8,
    modification_stamp,
    read_file_async,
)


class FileTests(unittest.TestCase):
    def _read(self, path: Path) -> FileReadResult | FileReadError:
        loop = GLib.MainLoop()
        result: list[FileReadResult | FileReadError] = []

        def finished(read_result: FileReadResult | FileReadError) -> None:
            result.append(read_result)
            loop.quit()

        read_file_async(Gio.File.new_for_path(str(path)), finished)
        loop.run()
        self.assertEqual(len(result), 1)
        return result[0]

    def test_decode_strips_optional_bom_and_replaces_invalid_utf8(self):
        self.assertEqual(decode_utf8(b"\xef\xbb\xbfHello"), "Hello")
        self.assertEqual(decode_utf8(b"Hello\xffWorld"), "Hello\ufffdWorld")
        self.assertEqual(decode_utf8(b""), "")

    def test_canonical_uri_normalizes_local_paths(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "nested" / ".." / "document.md"
            file = Gio.File.new_for_path(str(path))
            expected = Gio.File.new_for_path(str(path.resolve())).get_uri()
            self.assertEqual(canonical_uri(file), expected)

    def test_modification_stamp_contains_size_time_and_etag(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "document.md"
            path.write_bytes(b"content")
            stamp = modification_stamp(Gio.File.new_for_path(str(path)))
        self.assertEqual(stamp.size, 7)
        self.assertGreater(stamp.modified_usec, 0)
        self.assertTrue(stamp.etag)

    def test_async_read_handles_empty_bom_and_invalid_utf8(self):
        cases = (
            ("empty.md", b"", ""),
            ("bom.md", b"\xef\xbb\xbftext", "text"),
            ("invalid.md", b"bad\xfftext", "bad\ufffdtext"),
        )
        with tempfile.TemporaryDirectory() as directory:
            for name, contents, expected in cases:
                with self.subTest(name=name):
                    path = Path(directory) / name
                    path.write_bytes(contents)
                    result = self._read(path)
                    self.assertIsInstance(result, FileReadResult)
                    self.assertEqual(result.text, expected)
                    self.assertEqual(result.uri, canonical_uri(Gio.File.new_for_path(str(path))))

    def test_async_read_reports_missing_paths_and_directories(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for path in (root / "missing.md", root):
                with self.subTest(path=path):
                    result = self._read(path)
                    self.assertIsInstance(result, FileReadError)
                    self.assertEqual(result.uri, canonical_uri(Gio.File.new_for_path(str(path))))


if __name__ == "__main__":
    unittest.main()
