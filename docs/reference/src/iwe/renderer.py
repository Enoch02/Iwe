# SPDX-License-Identifier: GPL-3.0-or-later
"""Convert untrusted Markdown into sanitized HTML and a heading outline."""

from __future__ import annotations

from collections.abc import Iterator
from dataclasses import dataclass, field
import re
import unicodedata

import markdown
from justhtml import JustHTML, SanitizationPolicy, UrlPolicy, UrlRule
from justhtml.dom import Element, Node, Text
from justhtml.dom.builder import element, text

_ALLOWED_TAGS = frozenset(
    {
        "a",
        "blockquote",
        "br",
        "code",
        "div",
        "em",
        "h1",
        "h2",
        "h3",
        "h4",
        "h5",
        "h6",
        "hr",
        "img",
        "li",
        "ol",
        "p",
        "pre",
        "strong",
        "table",
        "tbody",
        "td",
        "th",
        "thead",
        "tr",
        "ul",
    }
)

_SANITIZER_POLICY = SanitizationPolicy(
    allowed_tags=_ALLOWED_TAGS,
    allowed_attributes={
        "*": {"id"},
        "a": {"href", "title"},
        "h1": {"id"},
        "h2": {"id"},
        "h3": {"id"},
        "h4": {"id"},
        "h5": {"id"},
        "h6": {"id"},
        "img": {"src", "alt", "title"},
        "td": {"align"},
        "th": {"align"},
    },
    url_policy=UrlPolicy(
        allow_rules={
            ("a", "href"): UrlRule(allowed_schemes={"http", "https", "mailto"}),
            ("img", "src"): UrlRule(allowed_schemes={"http", "https"}),
        }
    ),
    drop_content_tags={"embed", "form", "iframe", "object", "script", "style"},
)

_TASK_MARKER = re.compile(r"^(\s*)\[([ xX])\](?:\s+|$)")


@dataclass(frozen=True)
class Heading:
    """One document heading and its nested child headings."""

    anchor: str
    level: int
    text: str
    children: tuple[Heading, ...] = ()


@dataclass(frozen=True)
class RenderResult:
    """Sanitized document body and the heading outline in document order."""

    body_html: str
    outline: tuple[Heading, ...]


@dataclass
class _MutableHeading:
    anchor: str
    level: int
    text: str
    children: list[_MutableHeading] = field(default_factory=list)


def _slug(text: str) -> str:
    normalized = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    slug = re.sub(r"[^a-zA-Z0-9_-]+", "-", normalized.lower()).strip("-")
    return slug or "section"


def _elements(node: Node) -> Iterator[Element]:
    for child in node.children or ():
        if not isinstance(child, Element):
            continue

        yield child
        yield from _elements(child)


def _first_text_in_list_item(item: Element) -> Text | None:
    def visit(node: Element) -> Text | None:
        for child in node.children or ():
            if isinstance(child, Text):
                if child.text.strip():
                    return child

            elif isinstance(child, Element) and child.name not in {"li", "ol", "ul"}:
                found = visit(child)
                if found is not None:
                    return found

        return None

    return visit(item)


def _add_task_checkboxes(root: Node) -> None:
    for item in (node for node in _elements(root) if node.name == "li"):
        text_node = _first_text_in_list_item(item)

        if text_node is None:
            continue

        match = _TASK_MARKER.match(text_node.text)

        if match is None:
            continue

        parent = text_node.parent
        if parent is None:
            continue

        suffix = text_node.text[match.end() :]
        replacement = text(match.group(1) + (" " if suffix else "") + suffix)
        parent.replace_child(replacement, text_node)
        attributes: dict[str, str] = {
            "type": "checkbox",
            "disabled": "",
            "tabindex": "-1",
        }

        if match.group(2).lower() == "x":
            attributes["checked"] = ""

        parent.insert_before(element("input", attributes), replacement)


def _outline(root: Node) -> tuple[Heading, ...]:
    nodes: list[_MutableHeading] = []
    document_elements = tuple(_elements(root))
    heading_names: set[str] = {"h1", "h2", "h3", "h4", "h5", "h6"}
    non_heading_ids = {
        node.attrs.get("id")
        for node in document_elements
        if node.name not in heading_names and node.attrs and node.attrs.get("id")
    }
    used_ids = set(non_heading_ids)
    remapped_ids: dict[str, str] = {}

    for node in document_elements:
        if node.name not in heading_names:
            continue

        level = int(node.name[1])
        text = node.to_text().strip()
        base = node.attrs.get("id") or _slug(text)
        anchor = base
        suffix = 1

        while not anchor or anchor in used_ids:
            anchor = f"{base}_{suffix}"
            suffix += 1

        if base in non_heading_ids:
            remapped_ids.setdefault(base, anchor)

        used_ids.add(anchor)
        node.attrs["id"] = anchor
        nodes.append(_MutableHeading(anchor, level, text))

    if remapped_ids:
        for node in document_elements:
            if node.name == "a" and node.attrs:
                target = node.attrs.get("href", "").removeprefix("#")
                if (
                    node.attrs.get("href", "").startswith("#")
                    and target in remapped_ids
                ):
                    node.attrs["href"] = f"#{remapped_ids[target]}"

    roots: list[_MutableHeading] = []
    ancestors: list[_MutableHeading] = []

    for heading in nodes:
        while ancestors and ancestors[-1].level >= heading.level:
            ancestors.pop()
        (ancestors[-1].children if ancestors else roots).append(heading)
        ancestors.append(heading)

    def freeze(heading: _MutableHeading) -> Heading:
        return Heading(
            heading.anchor,
            heading.level,
            heading.text,
            tuple(freeze(child) for child in heading.children),
        )

    return tuple(freeze(heading) for heading in roots)


def render(markdown_text: str) -> RenderResult:
    """Render Markdown using a narrow allowlist and return its heading tree."""
    md_processor = markdown.Markdown(
        extensions=("fenced_code", "sane_lists", "tables", "toc"),
        extension_configs={"toc": {"permalink": False, "toc_depth": "1-6"}},
    )

    generated_html = md_processor.convert(markdown_text)
    document = JustHTML(generated_html, fragment=True, policy=_SANITIZER_POLICY)
    outline = _outline(document.root)
    _add_task_checkboxes(document.root)

    return RenderResult(document.root.to_html(pretty=False), outline)
