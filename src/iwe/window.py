# SPDX-License-Identifier: GPL-3.0-or-later
"""The primary application window."""

import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")

from gi.repository import Adw, Gtk


@Gtk.Template(resource_path="/com/enoch02/iwe/window.ui")
class IweWindow(Adw.ApplicationWindow):
    __gtype_name__ = "IweWindow"

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
