# Ìwé M1 Implementation Plan

## Goal

Deliver the M1 core reader from `docs/REQUIREMENTS.md`: file opening,
Markdown rendering, outline, links, live reload, and application chrome.

Use Python-Markdown for Markdown conversion and JustHTML for HTML
sanitization. Keep the renderer independent of GTK and WebKit. Build the main
window on `Adw.TabView` from the start.

## Reviewable chunks

Complete and verify one chunk before starting the next. Pause for review at
each checkpoint.

1. **Record JustHTML dependency**
   - Files: `docs/REQUIREMENTS.md` section 9.1 and dependency/build files
     identified in the checkout.
   - Add JustHTML to the documented stack and define how the source and
     Flatpak builds pin and provide it.
   - Do this before adding code that imports JustHTML.

2. **Renderer and HTML sanitization**
   - Files: `src/iwe/renderer.py`, renderer tests, and Markdown/security
     fixtures.
   - Convert Markdown with Python-Markdown. Enable the required built-in
     extensions for fenced code, tables, and `[TOC]`.
   - Add task-list handling. Preserve only app-generated, disabled checkboxes;
     remove raw HTML controls.
   - Sanitize rendered HTML with JustHTML. Extract a unique, ordered heading
     outline and return it with the body.
   - Test required syntax, malformed input, TOC behavior, task lists, and
     security payloads.

3. **File loading and identity**
   - Files: `src/iwe/files.py` and file-loading tests.
   - Add canonical file identity, asynchronous reads, modification stamps,
     UTF-8 decoding, optional BOM handling, and invalid-byte replacement.
   - Test missing paths, directories, empty files, BOM files, and invalid
     UTF-8.

4. **Document view and per-document tab**
   - Files: `src/iwe/document_view.py`, `src/iwe/document_tab.py`, related UI
     resources, and tests where practical.
   - Make `document_view.py` the only WebKit importer. Load an app-owned HTML
     template with sanitized renderer output and a restrictive CSP.
   - Add a per-document coordinator that connects file loading, rendering,
     view updates, and tab titles. Keep `Adw.TabView` as the window’s tab
     container.

5. **Outline and links**
   - Files: `src/iwe/outline.py`, `src/iwe/document_tab.py`,
     `src/iwe/document_view.py`, and tests.
   - Show the active document’s heading outline and support click-to-jump.
   - Handle in-page fragments, allowed external links, and relative Markdown
     links according to FR-4.

6. **Live reload and position preservation**
   - Files: `src/iwe/files.py`, `src/iwe/document_tab.py`, and reload tests.
   - Combine `Gio.FileMonitor` with polling fallback. Debounce changes, discard
     stale results, and preserve the reader’s position across reloads.
   - Show non-modal feedback for reload failures and deleted files.

7. **Window actions and file input**
   - Files: `src/iwe/main.py`, `src/iwe/window.py`, Blueprint UI, desktop
     metadata, and tests as needed.
   - Wire command-line and MIME opening, multi-file native dialog, drag and
     drop, welcome and error states, single-instance forwarding, shortcuts,
     and sidebar actions.
   - Check that every M1 visible action works and that unsupported drops leave
     the current document unchanged.

## Verification

For each chunk, run the relevant focused tests and the project command
`meson test -C _build`. Report commands and results at the checkpoint. Do not
commit unless requested.

## Current handoff state

The project checkout is `/home/adesa/Programming/Projects/Iwe`. It was
inspected read-only. The active session permits writes only under
`/home/adesa/Documents/iwe-plan` and `/tmp`, so reopen the Iwe checkout as the
writable workspace before implementation.

The current session should start with chunk 1, after the Iwe checkout is
writable. The project instructions say `docs/REQUIREMENTS.md` is the source of
truth and require `meson test -C _build` before stopping.
