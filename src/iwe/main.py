# SPDX-License-Identifier: GPL-3.0-or-later
"""Application entry point for Ìwé."""

import sys

import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")

from gi.repository import Adw, Gio

from .window import IweWindow


class IweApplication(Adw.Application):
    """The primary application instance."""

    def __init__(self, version):
        super().__init__(
            application_id="com.enoch02.iwe",
            flags=Gio.ApplicationFlags.HANDLES_OPEN,
            resource_base_path="/com/enoch02/iwe",
        )
        self._version = version

        quit_action = Gio.SimpleAction.new("quit", None)
        quit_action.connect("activate", lambda *_: self.quit())
        self.add_action(quit_action)
        self.set_accels_for_action("app.quit", ["<control>q"])

    def do_activate(self):
        self._window().present()

    def do_open(self, files, n_files, hint):
        # Opening files as tabs arrives in M1; M0 presents the shell.
        self._window().present()

    def _window(self):
        win = self.props.active_window
        if win is None:
            win = IweWindow(application=self)
        return win


def main(version):
    """Run the application."""
    app = IweApplication(version)
    return app.run(sys.argv)
