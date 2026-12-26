# Ìwé Requirements Specification

| Field | Value |
| --- | --- |
| Product | Ìwé, a read-only Markdown viewer for the GNOME desktop |
| Document version | 1.2 |
| Status | Baseline for the v1 greenfield rewrite |
| Date | 2026-12-25 |
| App name | Ìwé |
| App ID | `com.enoch02.iwe` |
| Command name | `iwe` |
| Primary target | Flatpak on `org.gnome.Platform` 50 |
| Language | Python 3 with PyGObject |
| License | GPL-3.0-or-later |
| Relationship to existing code | Greenfield rewrite. The existing Iwe repository is a reference only. |
| Audience | Maintainer, AI coding agents, and human contributors |

This document is the source of truth for v1. It replaces ad-hoc plans and
gives every feature a number, a priority, and a verification criterion. The
existing Iwe code is not a design constraint. Reuse its ideas where they are
good, and correct its gaps where they are known (see Appendix A).

## Normative language

The key words MUST, MUST NOT, SHOULD, SHOULD NOT, and MAY are to be
interpreted as described in RFC 2119 and RFC 8174. A MUST is required for
v1. A SHOULD is expected unless there is a documented reason to omit it.
MAY marks optional behavior.

- Requirement IDs are stable. Do not renumber existing IDs. Add new IDs
  instead, and mark withdrawn IDs as withdrawn.
- The out-of-scope list in section 5 is binding for v1. Do not implement
  out-of-scope features opportunistically.
- If reality conflicts with a MUST, update this document first. Do not
  silently drop or change a requirement.
- Section 9 gives technical direction. Module and file names there are
  proposals; the dependency rules are the requirement.
- Acceptance criteria in FR sections are the minimum verification for v1.
  NFRs state their verification method inline.

## Contents

1. [Purpose and Vision](#1-purpose-and-vision)
2. [Goals and Non-Goals](#2-goals-and-non-goals)
3. [Users and Use Cases](#3-users-and-use-cases)
4. [Design Principles](#4-design-principles)
5. [Scope](#5-scope)
6. [Terminology](#6-terminology)
7. [Functional Requirements](#7-functional-requirements)
8. [Non-Functional Requirements](#8-non-functional-requirements)
9. [Technical Direction](#9-technical-direction)
10. [Roadmap](#10-roadmap)
11. [Release Criteria for v1](#11-release-criteria-for-v1)
12. [Decisions and Open Questions](#12-decisions-and-open-questions)
- [Document History](#document-history)
- [Appendix A: Reference Implementation Assessment](#appendix-a-reference-implementation-assessment)

## 1. Purpose and Vision

Ìwé is a native, read-only Markdown viewer for the GNOME desktop. It opens
local Markdown files and shows them in a clean, readable view. The name is
the Yoruba word for "book".

The vision for v1 is a viewer that a GNOME user can make the default handler
for Markdown files and forget about. It opens quickly, renders faithfully,
lets the reader navigate and search, follows the desktop theme and typography
preferences, and never modifies the document. It also works correctly inside
a Flatpak sandbox, including local images next to the document.

The purpose of this document is to give the rewrite a clear direction:
a fixed v1 scope, numbered requirements, explicit architecture boundaries,
and a milestone order. An implementation agent or a contributor should be
able to pick up a milestone and work without guessing what belongs in v1.

## 2. Goals and Non-Goals

### Goals

- **G1: Comfortable reading.** Render Markdown accurately and typographically
  well on GNOME, with responsive layout and light/dark support.
- **G2: Native integration.** Follow GNOME conventions: GTK 4 and libadwaita,
  system theme, platform file dialogs, desktop entry, AppStream metadata,
  keyboard shortcuts, accessibility, and translations.
- **G3: Trustworthy by default.** Treat every document as untrusted input.
  Never execute document scripts or code. Never write to a document.
- **G4: Complete and honest v1.** Every visible button and menu item works.
  There are no placeholder actions, dead preferences, or fake metadata.
- **G5: Structure that lasts.** Keep a small, modular Python codebase with
  pure core modules that can be tested without a display.

### Non-Goals for v1

See section 5 for the full out-of-scope list. In particular, Ìwé is not an
editor, note-taking app, knowledge base, or publishing tool.

## 3. Users and Use Cases

Primary user: a GNOME desktop user who reads local Markdown files (READMEs,
project documentation, personal notes) and wants a fast viewer rather than a
text editor.

| ID | Use case |
| --- | --- |
| UC-1 | Double-click a `.md` file in GNOME Files and read it in Ìwé. |
| UC-2 | Drag a Markdown file onto the welcome page or an open document. |
| UC-3 | Run `iwe a.md b.md` and get both documents as tabs. |
| UC-4 | Navigate a long document with the outline sidebar and in-document search. |
| UC-5 | Edit the file in another application and see Ìwé update without losing the reading position. |
| UC-6 | Close and reopen Ìwé and return to the same tabs, active document, and reading positions. |
| UC-7 | Change the document font, font size, line width, or theme to suit the environment. |
| UC-8 | Read a document with relative local images in both the Flatpak build and a source build. |
| UC-9 | Read a document whose links point to other local Markdown files and follow them. |

## 4. Design Principles

1. **Reader first.** The document is the main content. Chrome stays minimal,
   and there is no editing affordance anywhere.
2. **Native by default.** Use GTK 4 and libadwaita controls, platform dialogs,
   system icons, standard GNOME shortcuts, and the system theme.
3. **Read-only is a contract.** No code path modifies, renames, or creates
   document files. Text selection and copying are allowed. The app stores only
   its own preferences and UI state.
4. **Untrusted input.** Sanitize rendered HTML, block document scripts, block
   arbitrary navigation, and keep sandbox permissions narrow.
5. **Keep the reader's place.** Reloads, theme changes, and preference changes
   must not throw the reader back to the top.
6. **Fail softly.** A bad file, broken image, or failed reload shows a clear
   message and keeps usable content on screen. Routine failures do not use
   modal dialogs.
7. **Boring and modular.** Use the GNOME runtime stack. Split rendering, file
   access, state, and UI cleanly. Prefer readable code over clever code.
8. **Accessible and translatable from the start.** Keyboard operation,
   screen-reader labels, high contrast support, and gettext strings are part
   of each feature, not a cleanup task.

## 5. Scope

### In scope for v1

- Read-only rendering of local Markdown files.
- Opening from the command line, the open dialog, drag and drop, and the file
  manager (MIME handler).
- Core Markdown rendering, tables, fenced code blocks, read-only task-list
  checkboxes, sanitized raw HTML, and `[TOC]` marker support.
- Outline sidebar built from headings, with click-to-jump.
- Link handling: in-page anchors, external browser links, `mailto:`, and
  relative links to other local Markdown files.
- In-document search with match count and next/previous navigation.
- Local image rendering that works in the Flatpak build, plus remote images.
- Automatic reload when the file changes on disk, preserving the reading
  position.
- Reader preferences: font family, font size, line width, and theme.
- Window state, reading-position memory, tabs, and session restore.
- Desktop integration: desktop entry, MIME association, AppStream metadata,
  icons, GSettings schema, keyboard shortcuts, and About dialog.
- Flatpak (primary) and Meson source build.

### Out of scope for v1

- Any editing, saving, or writing of documents.
- Annotations, highlights, comments, or bookmarks.
- Printing and PDF or HTML export.
- Math rendering, Mermaid or other diagrams, and syntax highlighting.
- Extra Markdown extensions: footnotes, definition lists, strikethrough,
  emoji shortcodes, and special YAML front-matter rendering.
- Multiple windows, dragging tabs out into new windows, and tab groups.
- A file browser sidebar, folder-wide search, or a recent-files menu.
- Plugins, user custom CSS, and user-installed Markdown extensions.
- Cloud sync, Git integration, vaults, or note-taking features.
- Remote-image blocking. Remote images load by default in v1 (DR-3).
- Windows, macOS, web, or mobile builds.
- Automatic updates and telemetry.

### Read-only boundary

View-only means:

- No UI control or code path may modify a Markdown file.
- The app MAY write only its own data: GSettings and session/state files
  under the XDG directories.
- Selecting and copying rendered text is allowed.
- Remembering window geometry, tabs, and reading positions is allowed.

### Future candidates (post-v1, not committed)

Footnotes, strikethrough, math, diagrams, print/PDF export, multiple windows,
syntax highlighting, a recent-files list, and a preference to block remote
images.

## 6. Terminology

| Term | Meaning |
| --- | --- |
| Document | A Markdown file loaded into the viewer. |
| Tab | One open document view inside the primary window. |
| Session | The set of open tabs, active tab, window state, and reading positions saved between launches. |
| Outline | The hierarchical list of headings in the sidebar. |
| Reading position | The reader's place in a document, stored as a heading anchor plus an offset when possible. |
| Core module | A non-UI Python module with no GTK, libadwaita, or WebKit imports. |
| Flatpak build | The application running from the `com.enoch02.iwe` Flatpak on `org.gnome.Platform` 50. |
| Source build | The application installed with Meson from a checkout. |
| Supported file | A file with a `.md` or `.markdown` extension or the `text/markdown` MIME type. |

## 7. Functional Requirements

### FR-1: File opening and input

- **FR-1.1** The application MUST open every file passed as a command-line
  argument (`iwe [FILE ...]`), including absolute and relative paths. Multiple
  arguments MUST open as tabs in the primary window.
- **FR-1.2** The application MUST register as a handler for `text/markdown`
  and for the `.md` and `.markdown` extensions. Opening a Markdown file from
  the file manager MUST start or activate Ìwé and show the file.
- **FR-1.3** The header Open button and `Ctrl+O` MUST show a native file
  dialog. The default filter MUST show Markdown files; an "All files" filter
  MUST also be available. Multiple selection MUST be allowed, and each chosen
  file MUST open as a tab.
- **FR-1.4** Dropping one or more supported files on the window MUST open
  each as a tab. Non-Markdown dropped items MUST be ignored with a toast and
  MUST NOT replace, close, or alter the current document.
- **FR-1.5** The application MUST be single-instance. A later launch MUST
  forward its files to the running instance and present its window instead of
  starting a second process.
- **FR-1.6** When there is no session to restore, no file argument, and no
  open tab, the window MUST show a welcome state with the app name, a short
  hint, an "Open File" button, and a drag-and-drop hint. It MUST NOT show a
  blank page.
- **FR-1.7** Supported files are `.md`, `.markdown`, or `text/markdown`. Any
  file selected explicitly through "All files" MUST be read and rendered as
  Markdown text. A missing, unreadable, or non-file path MUST NOT crash the
  app or discard a healthy document; the failure MUST be shown in an error
  tab (FR-11.5).
- **FR-1.8** Files MUST be decoded as UTF-8 with an optional byte-order mark.
  Invalid UTF-8 sequences MUST be replaced and the document MUST still open.
  An empty file MUST open as an empty document, not as an error or the
  welcome page.

**Acceptance criteria (FR-1):**

- `iwe doc.md` and `iwe a.md b.md` show the documents as tabs.
- Opening a `.md` file from GNOME Files activates the app and shows the file.
- The open dialog defaults to Markdown, allows multiple selection, and can
  open a non-Markdown text file with "All files".
- Dropping a `.md` file opens it; dropping a `.txt` or image shows a toast and
  leaves the current view untouched.
- A second `iwe other.md` launch reuses the running instance.
- With no session, the welcome state appears.
- Missing file, directory path, empty file, BOM-prefixed file, and invalid
  UTF-8 file each behave as specified and do not crash.

### FR-2: Markdown rendering

- **FR-2.1** The renderer MUST support the core Markdown blocks and inlines:
  ATX and setext headings (H1 to H6), paragraphs, emphasis and strong
  emphasis, ordered and unordered lists including nesting and task list items
  (FR-2.11), blockquotes, inline code, indented and fenced code blocks,
  horizontal rules, links, images, backslash escapes, HTML entities, and raw
  HTML subject to FR-2.5.
- **FR-2.2** Pipe tables with a header row and delimiter row MUST render as
  HTML tables, including inline formatting in cells. Wide tables MUST scroll
  horizontally inside their own container and MUST NOT force the page body
  to scroll sideways.
- **FR-2.3** Fenced code blocks MUST preserve whitespace and MUST scroll
  horizontally for long lines. The fence info string MAY be present; syntax
  highlighting is not required. Code MUST use a monospace font.
- **FR-2.4** A `[TOC]` marker MUST render as a nested table of contents whose
  entries link to the matching headings. Documents without the marker MUST
  not have a table of contents injected into the body; the sidebar outline
  is still shown per FR-3.
- **FR-2.5** Raw HTML MUST pass through an allowlist sanitizer before it is
  displayed. Script elements, event-handler attributes, `javascript:` URLs,
  iframes, objects, embeds, forms, document `<style>` elements, and external
  stylesheets MUST be removed. Raw HTML inputs and form controls MUST be
  removed; the only permitted input is the app-generated, disabled task-list
  checkbox from FR-2.11. Document-supplied CSS MUST NOT affect the app.
- **FR-2.6** The tab title and window title for a document MUST be the file's
  basename. The HTML page title MUST be the same basename, HTML-escaped.
- **FR-2.7** The document view MUST follow the selected theme (system, light,
  or dark) and MUST apply system light/dark changes immediately without
  resetting the reading position.
- **FR-2.8** The layout MUST be responsive: body width follows the line-width
  preference, images scale to fit with their aspect ratio preserved, and
  resizing the window reflows content without body-level horizontal scrolling.
- **FR-2.9** Malformed or unusual Markdown MUST render on a best-effort basis
  and MUST NOT crash the app.
- **FR-2.10** Rendered text MUST be selectable and copyable.
- **FR-2.11** A list item that starts with `[ ]`, `[x]`, or `[X]` (GFM task
  list syntax) MUST render its marker as a read-only checkbox followed by the
  item content. Unchecked and checked markers MUST map to unchecked and
  checked states respectively. Checkboxes MUST be disabled and MUST NOT be
  focusable or interactive: activating one MUST NOT change its state, the
  rendered document, or the file. Nested task lists MUST keep their
  indentation, and plain items in the same list MUST still render as ordinary
  list items.

**Acceptance criteria (FR-2):**

- A fixture containing every required syntax element renders with the
  expected structure.
- A wide table and a long code line scroll inside their own block, not the
  whole page.
- `[TOC]` produces a nested list of working links; a document without it does
  not gain an inline TOC.
- A fixture with `<script>`, `onerror=`, an iframe, a form, and a `<style>`
  block renders without any of them active or applied.
- A task-list fixture renders disabled checkboxes for `[ ]`, `[x]`, and `[X]`
  with the correct states, indentation for nested lists, and plain items kept
  as ordinary list items.
- Clicking or keyboard-activating a checkbox changes neither its state nor
  the file, and tabbing never focuses the checkbox.
- Raw HTML checkbox or input markup does not produce an enabled control.
- Window title and HTML title show the escaped basename.
- Switching system light/dark keeps the scroll offset.
- Images never exceed the content width; nested lists and blockquotes render
  without layout breakage.
- A truncated or malformed Markdown fixture opens without a traceback.

### FR-3: Outline sidebar

- **FR-3.1** The application MUST extract all H1 to H6 headings in document
  order and build a hierarchical outline. Heading IDs MUST be unique, including
  for duplicate heading text.
- **FR-3.2** The sidebar MUST show the outline with indentation by heading
  level. Activating a row MUST scroll the document so that heading is visible.
- **FR-3.3** When the document has no headings, the sidebar MUST show an empty
  state instead of an empty list.
- **FR-3.4** The sidebar MUST be toggleable from a header-bar button and with
  `F9`. Its visibility MUST be saved as window state (FR-9.1).
- **FR-3.5** The sidebar MUST always show the active tab's outline. Switching
  tabs MUST switch the outline.
- **FR-3.6** Long heading labels MUST be ellipsized with a tooltip showing the
  full text. An empty heading label MUST display a localized placeholder.
- **FR-3.7** The outline SHOULD highlight the heading nearest to the current
  scroll position as the reader scrolls.

**Acceptance criteria (FR-3):**

- A fixture with H1 to H6 headings produces the expected hierarchy and order.
- Duplicate headings produce distinct outline rows and anchors that each jump
  to the right place.
- Clicking a row scrolls to its heading.
- A heading-free document shows the sidebar empty state.
- The sidebar button and `F9` toggle it; the choice survives a restart.
- With two tabs open, switching tabs swaps the outline.
- Long and empty headings render as specified.

### FR-4: Links and navigation

- **FR-4.1** Clicking an in-page anchor MUST scroll the current document to
  the matching heading or element.
- **FR-4.2** Clicking an `http:` or `https:` link MUST open it in the user's
  default web browser. Clicking a `mailto:` link MUST open the default mail
  handler. The document view MUST NOT navigate to an external page.
- **FR-4.3** Clicking a relative link to another local Markdown file MUST open
  that file in a new tab, resolved against the directory of the current
  document. If the link has a fragment, the new tab MUST jump to that heading
  when it exists. If the target is unreadable, the new tab MUST show the error
  state from FR-1.7.
- **FR-4.4** Links to local files that are not Markdown files, and links with
  unsupported schemes, MUST NOT navigate the document view. They MUST be
  blocked and SHOULD show a toast explaining that the link is not supported.
- **FR-4.5** Only loads initiated by the application, in-document fragment
  navigation, and the link handling in FR-4.2 to FR-4.4 are allowed. Any
  other navigation MUST be ignored.
- **FR-4.6** If launching an external handler fails, the app MUST show a
  non-modal message and stay responsive.

**Acceptance criteria (FR-4):**

- A TOC anchor and a body anchor each scroll to the correct heading.
- An `https:` link opens the browser and does not change the document view.
- A `mailto:` link invokes the configured mail handler.
- A relative link `other.md#section` opens `other.md` in a new tab at
  `#section`; a missing target shows an error tab.
- A link to `image.png` or a `javascript:` URL is blocked with no navigation
  and no crash.
- A document containing `<a href="https://example.com">` and raw navigation
  markup cannot replace the viewer content.

### FR-5: In-document search

- **FR-5.1** Pressing `Ctrl+F` or activating the header search button MUST
  open the search bar for the active tab and focus the query field. If text
  is selected in the document, the query field SHOULD be prefilled with it.
- **FR-5.2** Search MUST match rendered document text (what the reader sees),
  not raw Markdown syntax. Matching MUST be case-insensitive substring
  matching. Regular expressions and whole-word matching are not required.
- **FR-5.3** All matches MUST be highlighted, with the current match
  visually distinct. The bar MUST show the current match position and the
  total count, such as "3 of 12", or "No results" when nothing matches.
- **FR-5.4** Results MUST update as the query changes, after a short debounce,
  without freezing the UI. Search MUST cover the whole document, not only the
  visible part.
- **FR-5.5** `Enter` and the next button MUST move to the next match;
  `Shift+Enter` and the previous button MUST move to the previous match.
  Navigation MUST wrap around at the ends.
- **FR-5.6** `Escape` MUST close the search bar, clear highlights, keep the
  reader near the current match, and return focus to the document.
- **FR-5.7** Search state MUST be per tab: each tab has its own query and
  match state, and switching tabs switches the search bar state accordingly.
- **FR-5.8** Search MUST NOT modify the document or its file.

**Acceptance criteria (FR-5):**

- `Ctrl+F` opens the bar and focuses the query; typed text finds matches and
  shows an accurate count.
- Next and previous move through matches and wrap in both directions.
- "No results" appears for unmatched text; highlights clear when the query is
  emptied.
- `Escape` closes the bar and returns focus without jumping to the top.
- Two tabs keep independent queries and match positions.
- Searching across a 1 MB document stays responsive (NFR-2).
- A query containing HTML or script characters is treated as literal text and
  never executed.

### FR-6: Local and remote images

- **FR-6.1** Relative image paths MUST resolve against the directory containing
  the document file, after canonicalizing the document location. They MUST NOT
  resolve against the process working directory, the application directory,
  or a document-portal mount path. For a document opened through the portal,
  the real directory MUST come from the portal host path (section 9.3).
- **FR-6.2** Local images MUST render in both the source build and the Flatpak
  build. This includes sibling images, images in parent or child directories
  that the app can read, and paths containing spaces or non-ASCII characters.
  The Flatpak build satisfies this through read-only filesystem access and the
  real host directory as the base (section 9.3, DR-1).
- **FR-6.3** Absolute local paths and `file:` URIs MUST render when the target
  is readable by the app. `data:` image URIs MUST render. `http:` and `https:`
  image URLs MUST render by default.
- **FR-6.4** Network access, when present, MUST be limited to fetching remote
  image URLs referenced by the document. The app MUST NOT fetch other remote
  resources.
- **FR-6.5** Images MUST be responsive: at most the content width, aspect ratio
  preserved, and no body-level horizontal scrolling.
- **FR-6.6** A missing, unreadable, or invalid image MUST show its alt text or
  a broken-image placeholder inline and MUST NOT crash or block the rest of
  the document.
- **FR-6.7** Image loading MUST follow the security rules in NFR-3. In
  particular, embedded SVG or image content MUST NOT execute script in the
  app context.

**Acceptance criteria (FR-6):**

- A document with `![x](images/pic.png)`, `![](../pic.png)`, and a filename
  with spaces and Unicode characters shows every image in both builds.
- In the Flatpak build, a Markdown file opened from GNOME Files shows its
  sibling images correctly.
- Absolute paths, `data:` URIs, and an `https:` URL render; an unreadable path
  shows the placeholder.
- An oversized image scales to the content width without horizontal page
  scrolling.
- A fixture with a script-bearing SVG and an image whose URL is invalid
  neither executes code nor breaks the page.

### FR-7: Live reload and reading position

- **FR-7.1** When the open file changes on disk, the document MUST reload
  automatically within 2 seconds of the last write, without user action, in
  both the source and Flatpak builds. This MUST include ordinary saves,
  atomic saves (write to a temporary file and rename over the target), and
  content-preserving writes.
- **FR-7.2** An automatic reload MUST preserve the reader's scroll position,
  using the nearest surviving heading or a clamped offset when the content
  has shifted. It MUST NOT jump to the top. The outline MUST update. If the
  search bar is open, the query SHOULD be preserved and matches recomputed.
- **FR-7.3** If a reload cannot read or parse the file, the last successful
  rendered content MUST stay on screen with a non-modal banner describing the
  problem. When the file is readable again, the app MUST reload automatically
  and clear the banner.
- **FR-7.4** If the file is deleted while open, its last content MUST stay
  visible with a banner saying the file was removed. If a readable file
  reappears at the same path, the app MUST reload it.
- **FR-7.5** Rapid or overlapping changes MUST be coalesced. A slow read MUST
  NOT overwrite a newer result, and reloading MUST NOT loop or freeze the UI.
  Reload failures MUST NOT open modal dialogs.

**Acceptance criteria (FR-7):**

- Editing and saving the file in an external editor updates the view within
  2 seconds and keeps the scroll position.
- Saving with a write-then-rename editor also updates the view.
- Making the file unreadable shows a banner and keeps content; restoring
  permissions reloads and clears the banner.
- Deleting the file keeps content and shows the banner; recreating it reloads.
- Twenty rapid writes settle on the final content with no stale overwrite.
- A reload triggered while a previous load is in flight completes correctly.
- With search open, the query survives a reload.

### FR-8: Reader preferences

- **FR-8.1** Preferences MUST be available from the main menu and with
  `Ctrl+,`, in a libadwaita preferences dialog.
- **FR-8.2** The dialog MUST provide a font-family choice covering the
  installed font families, with a default of the system UI font. Code blocks
  and inline code MUST stay monospace.
- **FR-8.3** The dialog MUST provide a document font size from 8 to 32 pt,
  default 14 pt.
- **FR-8.4** The dialog MUST provide a line-width choice: Narrow (about 40em),
  Comfortable (about 50em, default), Wide (about 65em), and Full (all
  available width with padding).
- **FR-8.5** The dialog MUST provide a theme choice: System (default), Light,
  and Dark. The choice MUST apply to both the app chrome and the document
  view. System mode MUST follow live changes from the desktop.
- **FR-8.6** Every preference MUST apply immediately to all open documents
  and MUST persist across restarts through GSettings.
- **FR-8.7** The dialog MUST include a "Reset to Defaults" action that restores
  all preferences in FR-8.2 to FR-8.5 and FR-8.10 without closing or changing
  documents.
- **FR-8.8** `Ctrl++` and `Ctrl+-` MUST change the document font size by 1 pt
  within the 8 to 32 pt range, and `Ctrl+0` MUST reset it to 14 pt. Changes
  MUST persist and update an open preferences dialog.
- **FR-8.9** If the chosen font is unavailable or a stored preference value
  is invalid, the app MUST fall back to the default without crashing.
- **FR-8.10** The dialog MUST include a "Restore previous tabs" switch bound
  to `restore-session` (default on). Its description MUST state that it
  reopens the last session's tabs on a normal launch.

**Acceptance criteria (FR-8):**

- Each preference control changes the view immediately and survives restart.
- System theme reacts to desktop light/dark changes; Light and Dark override
  it.
- Narrow, Comfortable, Wide, and Full visibly change the content column.
- Font shortcuts stay within limits and update the preference.
- Reset restores all defaults listed in section 9.5.
- The "Restore previous tabs" switch persists and controls launch behavior as
  specified in FR-10.9.
- Setting an unavailable font name in GSettings falls back cleanly.
- Code text remains monospace under every font choice.

### FR-9: Reading state and window memory

- **FR-9.1** The app MUST remember window size, maximized state, and sidebar
  visibility in the session state, and restore them on the next launch within
  the available monitor work area. The default window size on first launch is
  1200 x 900.
- **FR-9.2** The app MUST remember a reading position for each document,
  expressed as the nearest heading anchor and an offset, and restore it when
  that document is opened again, whether from the open dialog, a link, the
  command line, or session restore.
- **FR-9.3** When the document changed since the position was saved, the app
  SHOULD use the saved heading anchor if it still exists and otherwise clamp
  the offset to the document. Restoring MUST never fail the open.
- **FR-9.4** Session state MUST be stored at
  `$XDG_STATE_HOME/com.enoch02.iwe/session.json`. It MUST be written atomically
  (temporary file plus rename) and MUST contain a schema version. It MUST NOT
  store document content. Document locations MUST be stored as canonical host
  `file:` URIs; document-portal mount paths such as `/run/user/.../doc/...`
  MUST NOT be persisted (DR-2).
- **FR-9.5** Reading positions MUST be retained for closed documents, bounded
  to the 100 most recently used documents, so the state file cannot grow
  without limit.
- **FR-9.6** State updates MUST be debounced; the app MUST NOT rewrite the
  state file on every scroll event. The state MUST be saved on window close
  and after tab changes.
- **FR-9.7** A missing, unreadable, corrupt, or unwritable state file or
  unwritable state directory MUST NOT prevent viewing documents. The app MUST
  fall back to defaults, log a warning without document content, and keep
  working.
- **FR-9.8** No Markdown file or directory may be modified to store reading
  state.

**Acceptance criteria (FR-9):**

- Resize, maximize, and toggle the sidebar; restart; the window state returns.
- Reopen a document after scrolling and after a restart; the position returns.
- Change the document before reopening; the open still succeeds and lands at
  a sensible position.
- Reopen a document from a relative link; its saved position is applied.
- The state file contains its version, no document content, and at most 100
  reading positions.
- In the Flatpak build, saved document locations are host file URIs, not
  document-portal mount paths.
- Making the state directory read-only does not prevent opening files.
- Corrupt JSON in the state file results in defaults and a usable app.

### FR-10: Tabs and session restore

- **FR-10.1** v1 MUST use one primary window with a tab bar. Each document is
  shown in its own tab. Multiple top-level windows are out of scope, and the
  architecture MUST NOT prevent adding them later.
- **FR-10.2** Opening a file when the window shows the welcome state MUST open
  it in a tab in that window. Opening a file while another document is active
  MUST add a new tab in the same window. Opening a document that is already
  open MUST focus the existing tab and MUST NOT create a duplicate.
- **FR-10.3** Each tab MUST show the document basename and a close button,
  with the full path in a tooltip. Error tabs MUST show the file basename in
  the title. The tab bar MUST handle overflow and remain keyboard accessible.
- **FR-10.4** `Ctrl+T` MUST open the file dialog and open the chosen files as
  tabs. `Ctrl+W` MUST close the active tab; when no tab remains, it MUST close
  the window. Tab switching MUST work by clicking, `Ctrl+Tab`,
  `Ctrl+Shift+Tab`, `Ctrl+Page_Down`, and `Ctrl+Page_Up`.
- **FR-10.5** Tabs MUST be independent: each has its own document view,
  reading position, outline, search state, and error or banner state. Closing
  a tab MUST release its document view and resources.
- **FR-10.6** The app MUST save the session: open documents in tab order, the
  active tab, window state, and reading positions. It MUST save after tab
  changes (debounced) and before closing the window.
- **FR-10.7** On a normal launch with session restore enabled, the app MUST
  reopen the saved tabs from their saved host paths in order, activate the
  saved tab, and restore reading positions. Documents that are missing or unreadable MUST be omitted without
  a modal dialog. Error tabs MUST NOT be restored. If no tab can be restored,
  the welcome state is shown.
- **FR-10.8** When the app is launched with explicit file arguments (command
  line or file manager), session restore MUST be skipped and only the given
  files MUST be opened. This replaces the saved tab set when the session is
  next saved.
- **FR-10.9** GSettings MUST provide `restore-session` (default true). When it
  is false, normal launches start at the welcome state unless file arguments
  are given. Reading positions are still restored when a document is opened
  manually.
- **FR-10.10** A corrupt or partially invalid session MUST be ignored to the
  extent possible: valid tabs may be restored, invalid entries skipped, and
  the app MUST still start.

**Acceptance criteria (FR-10):**

- Opening three files from the dialog or CLI produces three tabs in one
  window; the same file reopened focuses its existing tab.
- Tab titles, close buttons, tooltips, and keyboard switching work.
- `Ctrl+T` opens files as tabs; `Ctrl+W` closes tabs and closes the window
  when the last tab is closed.
- Search, outline, and scroll position remain independent across tabs.
- Closing the window with tabs open and relaunching without arguments restores
  tabs, order, active tab, and positions.
- A tab whose file was deleted is omitted on restore; with no valid tabs, the
  welcome state appears.
- Launching with a file argument opens only that file and does not restore old
  tabs.
- Setting `restore-session` to false starts at the welcome state.
- A corrupt session file yields a usable app and welcome state.
- In the Flatpak build, a tab opened from GNOME Files is restored after a
  restart from its host path, not from its portal mount path.

### FR-11: Application chrome, actions, and feedback

- **FR-11.1** The header bar MUST provide, from left to right in the start
  area, a sidebar toggle, an Open button, and a Search button. The end area
  MUST contain a main menu button. Controls that require an open document
  (Search, sidebar toggle when no document exists) MUST be insensitive on the
  welcome state.
- **FR-11.2** The main menu MUST contain Preferences, Keyboard Shortcuts, and
  About Ìwé. Every menu item and every visible button MUST be wired to a
  working action. No action may be a stub or log-only placeholder.
- **FR-11.3** The Keyboard Shortcuts dialog MUST list the shortcuts in this
  table and open with `Ctrl+?`.
- **FR-11.4** About Ìwé MUST show the app name, icon, version, developer,
  copyright, license (GPL-3.0-or-later), website, and issue tracker, using
  real project values with no placeholders.
- **FR-11.5** Feedback MUST follow this hierarchy:
  - A file that cannot be opened shows an error state in its tab with the
    reason and a "Try again" action. No modal dialog is used for routine open
    failures.
  - A reload or file-removal problem shows a non-modal inline banner while
    the last content remains.
  - A rejected drop or blocked link shows a toast on the window.
  - Modal dialogs are reserved for preferences, shortcuts, and about.

| Action | Shortcut |
| --- | --- |
| Open file | `Ctrl+O` |
| Open file in a new tab | `Ctrl+T` |
| Close tab (closes window when last) | `Ctrl+W` |
| Next tab | `Ctrl+Tab`, `Ctrl+Page_Down` |
| Previous tab | `Ctrl+Shift+Tab`, `Ctrl+Page_Up` |
| Find in document | `Ctrl+F` |
| Find next | `Ctrl+G`, `Enter` in the search field |
| Find previous | `Ctrl+Shift+G`, `Shift+Enter` in the search field |
| Close search | `Escape` |
| Toggle sidebar | `F9` |
| Increase font size | `Ctrl++` |
| Decrease font size | `Ctrl+-` |
| Reset font size | `Ctrl+0` |
| Preferences | `Ctrl+,` |
| Keyboard shortcuts | `Ctrl+?` |
| Quit | `Ctrl+Q` |

**Acceptance criteria (FR-11):**

- Every header control and menu item performs its documented action; Search
  and sidebar controls are insensitive on the welcome state.
- The shortcuts dialog lists every row of the table, and each shortcut works.
- About shows real values and the GPL-3.0-or-later license.
- Missing file, reload failure, deleted file, rejected drop, and blocked link
  each use the specified feedback type with no modal dialog.
- No placeholder text remains in any user-visible surface.

## 8. Non-Functional Requirements

### NFR-1: Platform and build

- **NFR-1.1** The primary target is the Flatpak build on `org.gnome.Platform`
  50. The app MUST run on Wayland and MUST allow the X11 fallback provided by
  the Flatpak runtime. A source build MUST work with Meson 1.0 or later.
  Verify: build and run both variants.
- **NFR-1.2** The app MUST be written in Python 3 using the interpreter from
  the runtime. It MUST NOT require compiled application code. Any Python
  dependency not present in the runtime MUST be bundled and pinned with a
  source checksum in the Flatpak manifest. Verify: clean Flatpak build and a
  dependency-versus-manifest check.
- **NFR-1.3** The fixed stack is Python 3, PyGObject, GTK 4, libadwaita 1,
  WebKitGTK 6.0, Python-Markdown, GSettings, gettext, Blueprint, and Meson.
  Changing or adding a library requires an update to this document. Verify:
  build files match the stack table in section 9.1.

### NFR-2: Performance

Targets are measured on the reference environment recorded during M5 (a
modern x86-64 desktop running GNOME 50 and the Flatpak build).

- **NFR-2.1** User-visible work MUST NOT block the GTK main loop for more than
  100 ms. File reading and Markdown conversion of large documents MUST run
  off the main loop. Verify: open a 5 MB document and watch for freezes;
  instrument long main-loop callbacks.
- **NFR-2.2** The app SHOULD show its first window within 1 s on a warm launch
  and 2.5 s on a cold launch. A 1 MB Markdown file SHOULD display within 1 s
  after it is read, and search results SHOULD appear within 150 ms after the
  debounce. Verify: benchmark script and recorded results in M5.
- **NFR-2.3** With one 1 MB document open, idle RSS SHOULD stay at or below
  300 MB. Repeated open/close cycles MUST NOT grow memory without bound.
  Verify: 20 open/close cycles with a 1 MB document and an RSS comparison.

### NFR-3: Security and privacy

- **NFR-3.1** Document JavaScript MUST NEVER execute. Rendered HTML MUST be
  sanitized per FR-2.5, active content MUST be blocked, and JavaScript in the
  document view MUST be either disabled or restricted to static, app-owned
  code that never evaluates document text or user queries. Verify: a security
  fixture with scripts, event handlers, iframes, forms, `javascript:` URLs,
  SVG scripts, and CSS injection demonstrates no execution and no style leak.
- **NFR-3.2** Navigation MUST follow FR-4.5. Only the allowlisted schemes
  (`http`, `https`, `mailto`) are passed to external handlers. Verify: link
  fixture and policy unit tests.
- **NFR-3.3** The read-only contract MUST hold. The app MUST NOT modify,
  rename, delete, or create files in the document's directory. Writes are
  permitted only to app config, state, and cache locations. Verify: hash and
  mtime of all fixture documents are unchanged after the full test pass.
- **NFR-3.4** The app MUST NOT contain telemetry, analytics, or update checks.
  It MUST NOT log document content or save document content in the session
  file. Network access MUST be limited to remote images in documents
  (FR-6.4). Verify: code review of network and logging calls.
- **NFR-3.5** The Flatpak sandbox MUST use the least privilege that satisfies
  the requirements. It MUST NOT request write access to home or host
  directories. Per DR-1 it MUST request read-only filesystem access:
  `--filesystem=home:ro`, plus read-only access to a removable media mount
  point only if documents there must display local images. It MUST NOT
  request `host:ro`. Verify: manifest review and the image acceptance tests.

### NFR-4: Accessibility

- **NFR-4.1** Every feature MUST be operable by keyboard alone, with no
  keyboard traps and visible focus. Verify: keyboard-only walkthrough of
  open, tabs, outline, search, preferences, and dialogs.
- **NFR-4.2** All controls MUST have accessible names and roles. The rendered
  document MUST keep semantic HTML: headings, lists, tables with header
  cells, links, and image alt text. Verify: Orca inspection and the HTML
  semantics fixture.
- **NFR-4.3** The app MUST respect the system light/dark preference, high
  contrast mode, and reduced-motion setting. Text and UI colors MUST meet
  WCAG AA contrast in both themes. Verify: visual check in high contrast, dark,
  and light modes.
- **NFR-4.4** The UI MUST remain usable at 200% system text scaling, and the
  document font size can be adjusted from 8 to 32 pt (FR-8.3). Verify: scaling
  test with no clipped essential controls.
- **NFR-4.5** Focus MUST return predictably: after closing search it returns
  to the document; after a dialog closes it returns to the invoking control;
  after opening a document it lands in the document view. Verify: keyboard
  walkthrough.

### NFR-5: Internationalization

- **NFR-5.1** All user-visible strings in Python and Blueprint files MUST use
  gettext. Desktop and AppStream metadata MUST remain translatable through
  `i18n.merge_file`. The POT file MUST list every translatable source. Verify:
  string extraction, translation build, and `LINGUAS` update.
- **NFR-5.2** The app chrome MUST mirror correctly in right-to-left locales
  without hard-coded left/right margins. Document content keeps its own
  direction. Verify: pseudo-RTL layout check.
- **NFR-5.3** Non-ASCII text MUST work in titles, headings, image paths,
  filenames, and search queries. Verify: Unicode fixtures in FR-2, FR-5, and
  FR-6 tests.

### NFR-6: Reliability

- **NFR-6.1** The app MUST NOT crash on the malformed-input corpus:
  truncated Markdown, deep nesting, invalid UTF-8, empty files, huge heading
  levels, duplicate heading text, broken links, missing images, and
  script-bearing HTML. Verify: automated corpus test.
- **NFR-6.2** Concurrent operations MUST be ordered safely: opening or
  closing tabs while a load is in progress, rapid reloads, and tab switching
  during loading MUST NOT show a result in the wrong tab or crash. Stale
  results MUST be discarded. Verify: asynchronous load tests and manual
  rapid-action test.
- **NFR-6.3** Corrupt settings or session data MUST fall back to defaults
  without blocking startup. Verify: corrupt-state and invalid-GSettings tests.
- **NFR-6.4** File-change detection MUST survive atomic saves, deletion and
  recreation, and the Flatpak portal mount. Verify: FR-7 acceptance tests in
  both builds.

### NFR-7: Maintainability and testability

- **NFR-7.1** The module dependency rules in section 9.2 MUST hold:
  `renderer.py` has no `gi` imports; no GTK, libadwaita, or WebKit imports
  outside UI modules; only `document_view.py` imports WebKit. Verify: import
  test in the test suite.
- **NFR-7.2** The project MUST have automated tests for the renderer and
  sanitizer, file loading and decoding, state/session persistence, and search
  query handling, plus the existing metadata validations. All required tests
  MUST pass under `meson test`. Verify: clean test run with no failures.
- **NFR-7.3** By M5, every MUST requirement MUST have at least one automated
  or documented manual verification case, referenced by requirement ID.
  Verify: traceability review against this document.
- **NFR-7.4** The README MUST document source build, Flatpak build, run, and
  test commands accurately, with no template placeholders. Verify: follow the
  README from a clean checkout.

### NFR-8: Packaging and metadata

- **NFR-8.1** The Flatpak manifest MUST build cleanly against
  `org.gnome.Platform` 50, install `com.enoch02.iwe`, and launch with the
  command `iwe`. File opening from the file manager MUST work through the
  Flatpak document portal. Verify: clean `flatpak-builder` build and open a
  Markdown file from the host file manager.
- **NFR-8.2** A clean source checkout MUST configure, compile, test, and
  install with Meson, and the installed app MUST run. Verify: Meson commands
  from a fresh copy.
- **NFR-8.3** The desktop entry MUST pass `desktop-file-validate`. AppStream
  metadata MUST pass `appstreamcli validate --no-net` with no placeholder
  values, and MUST include a valid summary, description, screenshots,
  releases, license, and project URLs. Icons (scalable and symbolic) and the
  `text/markdown` MIME declaration MUST be installed. Verify: Meson tests and
  metadata review.
- **NFR-8.4** The project MUST be licensed GPL-3.0-or-later, include the
  license file, and carry SPDX identifiers in source files. Verify: license
  audit.

## 9. Technical Direction

This section fixes the stack and the module boundaries. It intentionally does
not prescribe class designs, function signatures, or exact widget trees.
Update this section when a boundary changes.

### 9.1 Stack

| Component | Choice | Notes |
| --- | --- | --- |
| Language | Python 3 from the runtime, PyGObject | No compiled application code. |
| UI toolkit | GTK 4 and libadwaita 1 | GNOME-native controls and dialogs. UI files are Blueprint (`.blp`) compiled at build time. |
| Markdown | Python-Markdown | Fixed extensions for v1: tables, fenced code, TOC, sane lists, and a task-list extension that outputs the disabled checkboxes required by FR-2.11. |
| Sanitizer | JustHTML 3.20.0 | Use its HTML parser with an explicit allowlist policy. Pin this exact version for source and Flatpak builds; Flatpak verifies the PyPI wheel SHA-256. |
| Document view | WebKitGTK 6.0 | Displays app-owned HTML template. Sole WebKit importer is `document_view.py`. |
| Styling | App-owned CSS in a gresource | Name it `document.css`; do not name it `style.css`, because libadwaita auto-loads that name as GTK CSS. |
| Preferences | GSettings schema `com.enoch02.iwe` | Keys in section 9.5. |
| Session state | Versioned JSON under XDG state directory | Atomic writes; no document content. |
| Build | Meson >= 1.0 with gnome, i18n, python modules | Blueprint compiler, gresource, gettext. |
| Packaging | Flatpak, `org.gnome.Platform` 50; Meson source install | Minimal read-only host access per DR-1; no home or host write permissions. |
| License | GPL-3.0-or-later | Matches the existing app identity. |

### 9.2 Module map and dependency rules

Proposed layout under `src/` (the launcher template and helper files omitted):

| Module | Responsibility | Boundary |
| --- | --- | --- |
| `main.py` | `Adw.Application` subclass, app actions, accels, command-line handling, single-instance file forwarding, window creation. | No Markdown, file parsing, or WebKit logic. |
| `window.py` | Primary window, header bar, `Adw.TabView` and tab bar, menus, sidebar container, dialogs. | Wires `DocumentTab` objects and state to widgets. No parsing or direct file IO. |
| `document_tab.py` | Per-document coordinator: starts loads, calls renderer and views, owns the tab's outline, search, reload, banner, and save-position lifecycle. | UI coordinator. Never parses Markdown itself. |
| `document_view.py` | Sole WebKitGTK importer. Loads app HTML, applies CSP and navigation policy, exposes find and scroll operations, applies theme. | Receives sanitized content and base URI. Does not read files or parse Markdown. |
| `renderer.py` | Markdown text to a render result: sanitized body HTML, heading outline tree, and TOC support. | Pure core: no `gi` imports. Deterministic; unit-testable. |
| `files.py` | Local file identity, async read and decode, modification stamp, change detection (monitor plus polling), debounce. | Gio/GLib only; no GTK or WebKit. |
| `resources.py` | Resolve document base location, relative paths, images, and Flatpak host-path access; document read permission strategy. | Gio/GLib only; no GTK or WebKit. |
| `state.py` | GSettings access for preferences; session store; reading positions; validation, defaults, atomic JSON. | No GTK widgets. |
| `search_bar.py` | Search entry UI, count display, next/previous/close controls. | Calls the `DocumentView` find interface. No parsing. |
| `outline.py` | Outline list widget and heading-activation callback. | Displays the renderer's outline model. No parsing. |
| `preferences.py` | libadwaita preferences dialog; binds controls to `state.py` keys. | No document logic. |

Dependency rules:

1. Dependencies point from UI toward core. Core modules (`renderer`, `files`,
   `resources`, `state`) MUST NOT import UI modules or WebKit.
2. `renderer.py` MUST NOT import `gi`. It depends only on the standard
   library, Python-Markdown, and JustHTML 3.20.0.
3. Only `document_view.py` may import WebKit. GTK and libadwaita imports are
   limited to UI modules (`main`, `window`, `document_tab`, `document_view`,
   `search_bar`, `outline`, `preferences`).
4. UI modules MUST stay thin: they do not read files, parse Markdown, or
   decide security policy.
5. Each tab owns one document view. No document content lives in global state
   or in GSettings.

The document pipeline is:

```text
file source (CLI, dialog, drop, MIME handler, session)
    -> files.read (decode, stamp, identity)
    -> renderer.render (sanitized HTML + outline tree)
    -> document_tab (coordinator, error state, outline, position)
    -> document_view.load (template + CSS + sandbox policy + base URI)
    -> files watcher (reload path, preserve position)
```

Async and ordering rules:

- File reads are asynchronous. Markdown conversion runs off the main loop for
  documents larger than 256 KB and may run there for all documents.
- Each load carries a generation token. Results from an older token are
  discarded, so a stale read cannot overwrite a newer one.
- Widgets are touched only on the main loop.
- Reloads are debounced for 100 to 500 ms and use the file stamp taken before
  reading, so a change during loading schedules one more reload.
- A render result carries at least: sanitized HTML, outline tree, whether a
  TOC was produced, and the base location needed to resolve resources.

### 9.3 File access, images, and Flatpak

- Files opened through the document portal arrive as portal paths. The app
  MUST obtain the real host path through the `user.document-portal.host-path`
  extended attribute or the Documents `GetHostPaths()` method and use the real
  directory as the base location for relative images and links. The portal
  mount path MUST NOT be used as the base for sibling resources.
- Flatpak image access (DR-1): the manifest grants minimal read-only
  filesystem access, and the app reads local images directly from the host
  path. Include `--filesystem=home:ro`. Add read-only access to a removable
  media mount point only if documents there must display local images. Do not
  add home or host write access, and do not use `host:ro`. Do not use portal
  export of referenced images as a substitute: `Documents.Add*` requires an
  already-open file descriptor, so it cannot bootstrap access to siblings.
- If the app is submitted to Flathub, the read-only filesystem permission
  needs moderator approval. If approval fails, record a new decision before
  release; do not silently change the base-URI behavior.
- Change detection uses Gio.FileMonitor where it works and a polling fallback
  at about 1 second, because document-portal FUSE mounts may emit no monitor
  events. Polling also handles atomic saves and file deletion/recreation.
- External links are passed to the default handler. The document view must
  never load external pages itself.

### 9.4 Document view and security model

- The HTML page is an app-owned template. Only the sanitized document body is
  inserted from untrusted input. File names and titles are HTML-escaped.
- The Content Security Policy blocks scripts and all resource classes except
  the image sources allowed by FR-6. Any app styling is injected by the app
  independently of document HTML. Document-supplied style is removed.
- JavaScript policy: document scripts never run. Prefer WebKitGTK's native
  find controller for FR-5 and native APIs for navigation and loading. Any
  JavaScript that remains app-owned (for example, scroll offset access) MUST
  be a fixed app script and MUST NOT evaluate document text, headings, file
  names, or search queries. If JavaScript can be disabled while all
  requirements pass, disable it.
- Navigation policy is allowlist-based: app-initiated loads, same-document
  fragments, and the external handlers in FR-4. Everything else is denied.
- Raw HTML passes through an allowlist sanitizer; unsafe elements, attributes,
  and URL schemes are removed before the page is built.

### 9.5 Settings and session state

GSettings schema `com.enoch02.iwe` (proposed keys; update this table if a key
changes):

| Key | Type | Default | Range / values | Requirement |
| --- | --- | --- | --- | --- |
| `font-family` | string | `""` (system UI font) | Empty or an installed family name | FR-8.2 |
| `font-size` | integer | 14 | 8 to 32 (pt) | FR-8.3, FR-8.8 |
| `line-width` | string | `comfortable` | `narrow`, `comfortable`, `wide`, `full` | FR-8.4 |
| `theme` | string | `system` | `system`, `light`, `dark` | FR-8.5 |
| `restore-session` | boolean | `true` | true or false | FR-8.10, FR-10.9 |

Session file `$XDG_STATE_HOME/com.enoch02.iwe/session.json` (shape for
direction; the schema version is mandatory):

```json
{
  "version": 1,
  "window": {
    "width": 1200,
    "height": 900,
    "maximized": false,
    "sidebar_visible": true
  },
  "active_tab": 0,
  "tabs": [
    {
      "location": "file:///path/to/document.md",
      "position": { "anchor": "heading-id", "offset": 120 }
    }
  ],
  "positions": {
    "file:///path/to/other.md": { "anchor": null, "offset": 0 }
  }
}
```

- `tabs` holds only successfully opened documents, in tab order.
- `positions` holds reading positions for open and recently closed documents,
  bounded to 100 entries.
- The document key is the canonical host `file:` URI. For files opened
  through the document portal, obtain the host path from
  `user.document-portal.host-path` or `Documents.GetHostPaths()` and
  canonicalize it. Never save `/run/user/$UID/doc/...` portal paths. If the
  host path is unavailable or unreadable, do not persist that tab or its
  reading position (DR-2).
- Invalid entries are skipped; an unreadable file falls back to defaults. No
  document content is stored.

### 9.6 Build and packaging direction

- Meson compiles Blueprint files, the gresource bundle, gettext catalogs,
  schemas, desktop and AppStream files, icons, the `iwe` launcher, and the
  Python modules.
- `meson test` must include: desktop file validation, AppStream validation
  with `--no-net`, `glib-compile-schemas --strict --dry-run`, and the Python
  unit test suite.
- The desktop entry uses `Exec=iwe %U`. Keep `DBusActivatable=false` unless
  file forwarding through the Flatpak portal is verified to work with D-Bus
  activation.
- The Flatpak manifest pins every non-runtime dependency and builds them from
  local or archived sources with checksums. It must not fetch the application
  from a developer-specific local path in the committed manifest.
- Add a test fixture set covering: all FR-2 syntax, security payloads, broken
  and local images, Unicode filenames, malformed Markdown, and large files.

## 10. Roadmap

Each milestone is a reviewable delivery. Do not start implementing features
from a later milestone early. A milestone is done only when its exit criteria
and its requirements' acceptance criteria pass.

| Milestone | Scope | Exit criteria |
| --- | --- | --- |
| **M0: Foundation** | Repository layout per section 9.2, launcher, app identity, stack setup, build files, metadata with real values, welcome shell, test harness, README skeleton. | The app version starts at `0.0.1`; source and Flatpak builds succeed; app opens to the welcome state; all metadata validators pass; test framework runs under `meson test`; module boundary rules are in place. |
| **M1: Core reader** | FR-1, FR-2, FR-3, FR-4, FR-7, FR-11. Build the window on `Adw.TabView` from the start, even if only one document tab is exercised. | All MUST acceptance criteria for these requirements pass in the source build; rendering, outline, links, live reload, and chrome work; security fixture shows no active content. |
| **M2: Search and images** | FR-5, FR-6; security verification for NFR-3.1 and NFR-3.2; apply DR-1. | Search works as specified; local images work in the Flatpak build through read-only host access; security and image tests pass in both builds. |
| **M3: Preferences and reading state** | FR-8, FR-9; full GSettings schema; session store and window memory. | Every preference applies and persists; window state and reading positions restore; corrupt/unwritable state does not block the app; state tests pass. |
| **M4: Tabs and session restore** | FR-10; complete the remaining shortcuts and chrome behavior from FR-11. | Tabs, tab shortcuts, session save/restore, and file-argument behavior pass acceptance tests; session state uses host paths (DR-2). |
| **M5: Hardening and 1.0.0** | NFR-1 to NFR-8 verification, performance benchmarks, accessibility pass, translation pass, test corpus, Flatpak and source packaging, screenshots, release notes, final metadata and public pages. | All v1 MUST requirements are verified; release criteria in section 11 are met; decisions in section 12 are implemented; the public translation/contact page is live and linked; version `1.0.0` is ready. |

Ordering notes:

- M1 delivers `DocumentTab` as a per-tab boundary so M4 adds tab operations
  without restructuring the window.
- M3 introduces the session store; M4 extends it for tab restore.
- M2 depends on M1 for the view, renderer, and file pipeline. M4 depends on
  M3 for state persistence.

## 11. Release Criteria for v1

### Versioning

The document version and the application version are separate numbers. "v1"
in this document names the first stable product scope, which ships as
application version `1.0.0`.

**Application version (Semantic Versioning, `MAJOR.MINOR.PATCH`):**

- The rewrite starts at `0.0.1` (M0). While MAJOR is 0, the app is pre-stable.
- Bump PATCH (`0.0.1` to `0.0.2`, or `0.1.0` to `0.1.1`) for fixes, tests,
  documentation, refactors, and scaffold changes that add no required
  capability.
- Bump MINOR and reset PATCH (`0.0.x` to `0.1.0`, or `0.1.x` to `0.2.0`) when
  a milestone completes a required capability, or for any breaking change.
- Suggested mapping: M0 `0.0.1`, M1 `0.1.0`, M2 `0.2.0`, M3 `0.3.0`,
  M4 `0.4.0`, M5 release candidates `0.5.0-rc.1`, `0.5.0-rc.2`, ..., and the
  final release `1.0.0`.
- Bump MAJOR to `1.0.0` only when every v1 MUST requirement and the release
  criteria below pass. Never ship a pre-stable build as `1.0.0`.
- Use prerelease suffixes such as `0.2.0-alpha.1` for test builds. Do not use
  build metadata to order releases.
- After `1.0.0`, follow standard SemVer: MAJOR for breaking changes, MINOR for
  backward-compatible features, PATCH for fixes.
- Update the version in Meson, the About dialog, and the AppStream release
  entry together. Every release gets a matching `<release>` entry in the
  metainfo file.

**Document version:**

- Bump the minor number (`1.1`, `1.2`, ...) for additive or clarifying changes
  that keep the current scope baseline. Adding task-list checklists moved this
  document from 1.0 to 1.1.
- Bump the major number (`2.0`) for a new scope baseline that is not backward
  compatible.
- The document version does not track the application version. Change it only
  when this specification changes.

### Release criteria

The v1.0.0 release MUST satisfy all of the following:

- Every v1 MUST requirement is verified by an automated or recorded manual
  test. Any unfulfilled SHOULD is documented.
- `meson test` passes for the source build, and the Flatpak build and its
  image/local-file tests pass.
- The manual matrix passes: GNOME Files open, CLI open, drag and drop, tabs,
  search, preferences, live reload including atomic saves, session restore,
  local and remote images, and error/feedback states.
- The security corpus shows no document script execution, no blocked
  navigation escape, and no document modification.
- The keyboard-only accessibility walkthrough passes, and light, dark, and
  high-contrast themes meet the contrast rule.
- Translations build, and no untranslated user-visible strings remain in the
  source catalog.
- The README is accurate, screenshots show the current UI, AppStream metadata
  passes validation with real values, the public translation/contact page
  planned for this release is live and linked, and release notes are present
  in the metainfo file.
- No open questions remain. The decisions in section 12 are implemented in the
  build, Flatpak manifest, state format, and metadata.

## 12. Decisions and Open Questions

All questions raised while planning the rewrite are resolved. Each decision
has a stable DR ID for reference from requirements, the roadmap, and release
criteria; the former open-question ID is shown in parentheses. No open
questions remain for v1.

### Resolved decisions

| ID | Decision | Consequences |
| --- | --- | --- |
| DR-1 (was OQ-1) | Flatpak local-image access uses minimal read-only filesystem access and the real host path as the base URI. `--filesystem=home:ro` is the baseline; add read-only removable-media mount points only if documents there must show local images. `host:ro` and all write access are rejected. Local images are not exported through the document portal. | Applies to FR-6.1, FR-6.2, NFR-3.5, and section 9.3. Flathub moderation may require justification; if rejected, record a new decision. |
| DR-2 (was OQ-2) | Document identity for reading positions and session restore is the canonical host `file:` URI. Portal paths under `/run/user/$UID/doc/` are never persisted. A file whose host path cannot be determined or opened is omitted from restore. | Applies to FR-9.2, FR-9.4, FR-10.7, and section 9.5. Works with DR-1 for files opened from the file manager. |
| DR-3 (was OQ-3) | v1 has no preference to block remote images. Remote images load by default and network use stays limited to images referenced by the document. A blocking preference is a post-v1 candidate. | Keeps the out-of-scope and future lists in section 5 unchanged. |
| DR-4 (was OQ-4) | About and AppStream use the project GitHub URLs now: homepage and source at `https://github.com/Enoch02/Iwe`, bug tracker at `https://github.com/Enoch02/Iwe/issues`. The planned public translation/contact page will be added before the v1 release; its URLs will be linked then. Omit any optional URL with no real destination. | Applies to FR-11.4, NFR-8.3, M5, and release criteria. |

### Open questions

None.

## Document History

| Version | Date | Change |
| --- | --- | --- |
| 1.2 | 2026-12-25 | Resolved OQ-1 to OQ-4: added read-only Flatpak access (DR-1), host-path state identity (DR-2), no remote-image blocking in v1 (DR-3), and metadata URL plan (DR-4). Updated FR-6, FR-9, FR-10, NFR-3, section 9, roadmap, and release criteria. |
| 1.1 | 2026-12-25 | Added read-only Markdown task-list checklists (FR-2.11) and the versioning policy. |
| 1.0 | 2026-12-25 | Initial baseline. |

## Appendix A: Reference Implementation Assessment

Reference repository: `/home/adesa/Programming/Projects/Iwe` (read on
2026-12-25). It is reference only for the rewrite. The observations below
turn existing gaps into requirements so the rewrite does not repeat them.

| Observation in Iwe | Lesson or risk | Requirement / direction |
| --- | --- | --- |
| `src/window.blp` contains a search button targeting `win.search-text`, but no such action is defined in the current source; `app.shortcuts` is referenced by the menu and shortcuts dialog without a matching action; `app.preferences` only prints a message. | Visible controls and menu items can be dead or stubbed. | FR-11.2, FR-11.3; NFR-7.2. Wire and test every action. |
| `data/com.enoch02.iwe.gschema.xml` has an empty schema, so no preference or window state is stored. | Preferences and reading state have no foundation. | FR-8, FR-9; section 9.5 defines the keys and state file. |
| `TODO.md` documents that local images fail in the Flatpak build because the document portal exposes the Markdown file but not sibling images, and relative paths resolve against the portal folder. | The main sandbox integration gap; the base URI choice matters. | FR-6.1, FR-6.2; section 9.3; DR-1. |
| `src/window.py` is a 462-line class that owns rendering, WebKit, file loading, outline, scrolling, reload polling, link policy, and dialogs. | Hard to test and change safely; new features would keep growing one class. | Module map and dependency rules in section 9.2; NFR-7.1. |
| The HTML template enables JavaScript and allows inline styles through the CSP so the app can read and restore scroll position; search is not implemented. | Security relies on CSP while scripts are enabled; search and scroll should prefer native APIs. | NFR-3.1; section 9.4. Prefer WebKit's find controller and native APIs; keep app scripts static if needed. |
| Reload uses a 1-second stat poll instead of `Gio.FileMonitor`, because portal FUSE mounts deliver no monitor events. | Monitor-only reload would fail in Flatpak. | FR-7.1, NFR-6.4; keep a monitor plus polling fallback. |
| `data/com.enoch02.iwe.metainfo.xml.in` still has template placeholder text (summary instruction, "No description", example.org URLs, placeholder release notes). The Flatpak manifest contains only the application module, while the README lists Python-Markdown as a dependency; confirm that dependency is actually bundled and pinned. | Metadata validators can pass on placeholder content; sandbox builds can miss dependencies. | NFR-8.1, NFR-8.3; M0 and M5. Fill metadata with real values; pin non-runtime Python packages. |
| Tests in `data/meson.build` validate the desktop file, AppStream metadata, and GSettings schema, but there are no Python tests. | Core behavior and security can regress unnoticed. | NFR-7.2; add renderer, sanitizer, file, state, and search tests. |
| Good patterns: outline built from `toc_tokens`; external links opened with `Gtk.UriLauncher`; scroll position restored after re-render; Blueprint UI files; `Exec=iwe %U` with `DBusActivatable=false` for Flatpak file forwarding; local polling fallback. | These ideas fit the new design and should be preserved. | FR-3, FR-4, FR-7, FR-9, FR-11; section 9.3 and section 9.6. |
