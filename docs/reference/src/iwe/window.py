# SPDX-License-Identifier: GPL-3.0-or-later
"""The primary application window."""

from gettext import gettext as _

import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")

from gi.repository import Adw, Gio, Gtk

from .document_tab import DocumentTab
from .document_view import DocumentView


@Gtk.Template(resource_path="/com/enoch02/iwe/window.ui")
class IweWindow(Adw.ApplicationWindow):
    __gtype_name__ = "IweWindow"
    tabs = Gtk.Template.Child()
    welcome = Gtk.Template.Child()

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self._documents: dict[object, DocumentTab] = {}
        self._title_handlers: dict[object, int] = {}
        self.tabs.connect("page-attached", self._page_attached)
        self.tabs.connect("page-detached", self._page_detached)
        self.tabs.connect("notify::selected-page", self._selection_changed)
        self._update_welcome()

    def _page_attached(self, _view, page, _position) -> None:
        self._title_handlers[page] = page.connect(
            "notify::title", self._selection_changed
        )
        self._update_welcome()

    def _page_detached(self, _view, page, _position) -> None:
        handler = self._title_handlers.pop(page, None)
        if handler is not None:
            page.disconnect(handler)
        self._documents.pop(page, None)
        self._update_welcome()

    def _selection_changed(self, *_args) -> None:
        self._update_welcome()

    def _update_welcome(self) -> None:
        page = self.tabs.get_selected_page()
        self.welcome.set_visible(page is None)
        self.set_title(page.get_title() if page is not None else _("Ìwé"))

    def add_document(self, file: Gio.File) -> DocumentTab:
        """Create and select a tab for one document."""
        view = DocumentView()
        page = self.tabs.append(view)
        document = DocumentTab(file, view, page.set_title)
        self._documents[page] = document
        page.set_title(document.title)
        self.tabs.set_selected_page(page)
        document.load()
        return document
