# SPDX-License-Identifier: GPL-3.0-or-later
"""Tests for Markdown conversion, outlines, and HTML sanitization."""

from pathlib import Path
import re
import unittest

from iwe.renderer import Heading, render

FIXTURES = Path(__file__).parent / "fixtures"


def flatten(headings):
    for heading in headings:
        yield heading
        yield from flatten(heading.children)


class RendererTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.complete = (FIXTURES / "renderer-complete.md").read_text(encoding="utf-8")
        cls.security = (FIXTURES / "renderer-security.md").read_text(encoding="utf-8")

    def test_core_markdown_syntax(self):
        body = render(self.complete).body_html
        for expected in (
            "<table>",
            "<blockquote>",
            "<strong>strong text</strong>",
            "<em>emphasis</em>",
            "<code>inline code</code>",
            "<pre><code>",
            "<ol>",
            "<ul>",
            "<hr>",
            '<a href="https://example.com">safe link</a>',
            "Escaped *asterisks* stay literal.",
        ):
            with self.subTest(expected=expected):
                self.assertIn(expected, body)
        image = re.search(r"<img\b[^>]*>", body)
        self.assertIsNotNone(image)
        for attribute in (
            'src="images/example.png"',
            'alt="A local image"',
            'title="Example"',
        ):
            self.assertIn(attribute, image.group(0))
        self.assertIn("this_is_a_very_long_code_line", body)

    def test_toc_is_present_only_when_requested(self):
        with_toc = render("[TOC]\n\n# Main title\n\n## Child")
        self.assertIn('href="#main-title"', with_toc.body_html)
        self.assertIn('href="#child"', with_toc.body_html)
        without_toc = render("# Main title\n\n## Child")
        self.assertNotIn('href="#main-title"', without_toc.body_html)
        self.assertNotIn('href="#child"', without_toc.body_html)

    def test_outline_contains_unique_nested_headings_in_order(self):
        result = render(self.complete)
        headings = tuple(flatten(result.outline))
        self.assertTrue(all(isinstance(heading, Heading) for heading in headings))
        self.assertEqual(
            [heading.level for heading in headings], [1, 2, 3, 4, 5, 6, 2, 2]
        )
        self.assertEqual(headings[0].children[0].text, "Duplicate")
        anchors = [heading.anchor for heading in headings]
        self.assertEqual(len(anchors), len(set(anchors)))
        for anchor in anchors:
            self.assertIn(f'id="{anchor}"', result.body_html)

    def test_task_items_get_only_disabled_app_checkboxes(self):
        body = render(
            "- [ ] Open\n- [x] Closed\n- [X] Also closed\n- Plain item\n    - [ ] Nested"
        ).body_html
        checkboxes = re.findall(r"<input\b[^>]*>", body)
        self.assertEqual(len(checkboxes), 4)
        self.assertTrue(
            all(re.search(r"\bdisabled(?:\s|>)", box) for box in checkboxes)
        )
        self.assertTrue(all('tabindex="-1"' in checkbox for checkbox in checkboxes))
        self.assertEqual(
            sum(bool(re.search(r"\bchecked(?:\s|>)", box)) for box in checkboxes), 2
        )
        self.assertIn("Plain item", body)
        self.assertIn("Nested", body)
        self.assertGreater(body.count("<ul>"), 1)

    def test_unsafe_raw_html_is_removed(self):
        body = render(self.security).body_html.lower()
        for forbidden in (
            "<script",
            'alert("script")',
            "onerror",
            "<iframe",
            "iframe contents",
            "<object",
            "object contents",
            "<embed",
            "<form",
            "raw control",
            "<style",
            "background:",
            "<link",
            "style.css",
            "javascript:",
        ):
            with self.subTest(forbidden=forbidden):
                self.assertNotIn(forbidden, body)
        self.assertIn("safe text", body)
        self.assertIn("unsafe link", body)
        self.assertEqual(body.count("<input"), 0)

    def test_safe_ids_on_non_heading_elements_are_preserved(self):
        body = render('<div id="details">Details</div>').body_html
        self.assertIn('<div id="details">', body)

    def test_heading_ids_avoid_non_heading_ids_and_toc_links_follow(self):
        result = render(
            '<div id="collision">Existing section</div>\n\n[TOC]\n\n# Collision'
        )
        self.assertIn('<div id="collision">', result.body_html)
        self.assertIn('<h1 id="collision_1">Collision</h1>', result.body_html)
        self.assertIn('href="#collision_1"', result.body_html)

    def test_empty_and_malformed_markdown_render(self):
        self.assertEqual(render("").body_html, "")
        result = render("# Cut off\n\n```html\n<div><unclosed")
        self.assertIn("Cut off", result.body_html)
        self.assertTrue(result.outline)


if __name__ == "__main__":
    unittest.main()
