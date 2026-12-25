# Ìwé

Ìwé is a read-only Markdown viewer for the GNOME desktop. The name is the
Yoruba word for "book".

This repository is in a structured rewrite at version 0.0.1. The current
build provides the application shell and the welcome window. Document viewing
starts in M1.

Read [docs/REQUIREMENTS.md](docs/REQUIREMENTS.md) for the product scope,
requirements, architecture, decisions, and roadmap.

## Requirements

- Python 3 and PyGObject
- GTK 4 and libadwaita
- WebKitGTK 6.0
- Python-Markdown
- JustHTML 3.20.0 (pinned in `requirements.txt`)
- Meson 1.0 or later
- blueprint-compiler
- gettext
- desktop-file-utils and appstreamcli for the tests

The `org.gnome.Sdk` 50 runtime provides these build dependencies. On other
systems, install the system dependencies with the package manager and install
the pinned Python dependency with `python3 -m pip install -r requirements.txt`.

## Build and run

Configure the build for a local install:

```sh
meson setup _build --prefix="$HOME/.local"
```

Compile the application:

```sh
meson compile -C _build
```

Install the application:

```sh
meson install -C _build
```

Start the application:

```sh
iwe
```

Make sure `$HOME/.local/bin` is in your `PATH`.

## Tests

Run the test suite:

```sh
meson test -C _build
```

The suite validates the desktop entry, the AppStream metadata, the GSettings
schema, and the Python metadata tests.

## Project structure

```text
docs/          Requirements specification
data/          Desktop entry, AppStream metadata, icons, GSettings schema
po/            Translations
src/           Python package and Blueprint UI files
tests/         Python tests and metadata checks
```

## Flatpak

Install the GNOME 50 runtime and SDK:

```sh
flatpak install flathub org.gnome.Platform//50 org.gnome.Sdk//50
```

Build and install the application from the repository root:

```sh
flatpak-builder --user --install --force-clean build-dir com.enoch02.iwe.json
```

Start the Flatpak:

```sh
flatpak run com.enoch02.iwe
```

## Contributing

Report bugs and request features in the GitHub issue tracker:
<https://github.com/Enoch02/Iwe/issues>.

## License

Ìwé is licensed under the GPL-3.0-or-later. See `COPYING`.
