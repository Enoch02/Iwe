# SPDX-License-Identifier: GPL-3.0-or-later
"""Read local documents and track their canonical identity."""

from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Callable

from gi.repository import Gio, GLib


@dataclass(frozen=True)
class FileStamp:
    """Metadata used to detect a change to a document."""

    size: int
    modified_usec: int
    etag: str | None


@dataclass(frozen=True)
class FileReadResult:
    """Text and identity returned after an asynchronous file read."""

    uri: str
    text: str
    etag: str | None


class FileReadError(Exception):
    """A failed read, retaining the document URI for an error tab."""

    def __init__(self, uri: str, error: Exception):
        self.uri = uri
        self.error = error

        super().__init__(str(error))


ReadCallback = Callable[[FileReadResult | FileReadError], None]


def canonical_uri(file: Gio.File) -> str:
    """Return a canonical URI for a local path or other Gio file."""
    path = file.get_path()

    if path is None:
        return file.get_uri()

    return Gio.File.new_for_path(os.path.realpath(path)).get_uri()


def decode_utf8(contents: bytes) -> str:
    """Decode UTF-8, strip an optional BOM, and replace invalid bytes."""
    return contents.decode("utf-8-sig", errors="replace")


def modification_stamp(
    file: Gio.File, cancellable: Gio.Cancellable | None = None
) -> FileStamp:
    """Read the file size, high-resolution modification time, and etag."""
    info = file.query_info(
        ",".join(
            (
                Gio.FILE_ATTRIBUTE_STANDARD_SIZE,
                Gio.FILE_ATTRIBUTE_TIME_MODIFIED,
                Gio.FILE_ATTRIBUTE_TIME_MODIFIED_USEC,
                Gio.FILE_ATTRIBUTE_ETAG_VALUE,
            )
        ),
        Gio.FileQueryInfoFlags.NONE,
        cancellable,
    )
    modified_usec = info.get_attribute_uint64(
        Gio.FILE_ATTRIBUTE_TIME_MODIFIED
    ) * 1_000_000 + info.get_attribute_uint32(Gio.FILE_ATTRIBUTE_TIME_MODIFIED_USEC)

    return FileStamp(info.get_size(), modified_usec, info.get_etag())


def read_file_async(
    file: Gio.File,
    callback: ReadCallback,
    cancellable: Gio.Cancellable | None = None,
) -> None:
    """Read and decode a file without blocking the GTK main loop."""
    uri = canonical_uri(file)

    def finish_read(
        source: Gio.File, result: Gio.AsyncResult, _user_data: object = None
    ) -> None:
        try:
            succeeded, contents, etag = source.load_contents_finish(result)
        except GLib.Error as error:
            read_result: FileReadResult | FileReadError = FileReadError(uri, error)
        else:
            if succeeded:
                read_result = FileReadResult(
                    uri,
                    decode_utf8(bytes(contents)),
                    etag or None,
                )
            else:
                read_result = FileReadError(uri, OSError("The file could not be read."))
        callback(read_result)

    file.load_contents_async(cancellable, finish_read)
