# SPDX-License-Identifier: GPL-3.0-or-later
"""Coordinate loading and rendering for one document tab."""

from __future__ import annotations

from collections.abc import Callable
from concurrent.futures import Future, ThreadPoolExecutor

from gi.repository import Gio, GLib

from .files import FileReadError, FileReadResult, read_file_async
from .renderer import RenderResult, render

_RENDER_POOL = ThreadPoolExecutor(max_workers=2, thread_name_prefix="iwe-render")
_ASYNC_RENDER_BYTES = 256 * 1024


def _base_uri(uri: str) -> str:
    parent = Gio.File.new_for_uri(uri).get_parent()
    base = parent.get_uri() if parent is not None else uri
    return base if base.endswith("/") else base + "/"


class DocumentTab:
    """Connect one file read to its view and tab title."""

    def __init__(
        self,
        file: Gio.File,
        view: object,
        title_changed: Callable[[str], None] | None = None,
    ) -> None:
        self.file = file
        self.view = view
        self.title = file.get_basename() or file.get_uri()
        self.error: FileReadError | None = None
        self._title_changed = title_changed
        self._generation = 0

    def load(self) -> None:
        """Read and render this document, then update the view."""
        self._generation += 1
        generation = self._generation
        read_file_async(self.file, lambda result: self._file_loaded(result, generation))

    def _file_loaded(
        self, result: FileReadResult | FileReadError, generation: int
    ) -> None:
        if generation != self._generation:
            return

        if isinstance(result, FileReadError):
            self.error = result
            return

        base_uri = _base_uri(result.uri)
        if len(result.text.encode("utf-8")) > _ASYNC_RENDER_BYTES:
            future = _RENDER_POOL.submit(render, result.text)
            future.add_done_callback(
                lambda completed: GLib.idle_add(
                    self._render_finished,
                    completed,
                    result.uri,
                    base_uri,
                    generation,
                )
            )
            return

        self._apply_rendered(render(result.text), base_uri)

    def _render_finished(
        self,
        future: Future[RenderResult],
        uri: str,
        base_uri: str,
        generation: int,
    ) -> bool:
        if generation != self._generation:
            return GLib.SOURCE_REMOVE

        try:
            rendered = future.result()
        except Exception as error:
            self.error = FileReadError(uri, error)
            return GLib.SOURCE_REMOVE

        self._apply_rendered(rendered, base_uri)
        return GLib.SOURCE_REMOVE

    def _apply_rendered(self, rendered: RenderResult, base_uri: str) -> None:
        self.view.load_document(self.title, rendered.body_html, base_uri)

        if self._title_changed is not None:
            self._title_changed(self.title)
