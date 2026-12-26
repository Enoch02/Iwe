# SPDX-License-Identifier: GPL-3.0-or-later
"""Baseline consistency tests for project metadata."""

import configparser
import re
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"


class MetainfoTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = (DATA / "com.enoch02.iwe.metainfo.xml.in").read_text(encoding="utf-8")
        cls.root = ET.fromstring(cls.text)

    def test_no_template_placeholders_remain(self):
        for marker in (
            "example.org",
            "Keep the summary",
            "No description",
            "A caption",
            "Release description",
            "List of changes",
        ):
            self.assertNotIn(marker, self.text, marker)

    def test_project_urls(self):
        urls = {
            item.get("type"): (item.text or "").strip()
            for item in self.root.findall("url")
        }
        self.assertEqual(urls["homepage"], "https://github.com/Enoch02/Iwe")
        self.assertEqual(urls["vcs-browser"], "https://github.com/Enoch02/Iwe")
        self.assertEqual(urls["bugtracker"], "https://github.com/Enoch02/Iwe/issues")

    def test_summary_length(self):
        summary = (self.root.findtext("summary") or "").strip()
        self.assertGreaterEqual(len(summary), 10)
        self.assertLessEqual(len(summary), 35)

    def test_meson_version_matches_metainfo_release(self):
        meson = (ROOT / "meson.build").read_text(encoding="utf-8")
        match = re.search(r"version:\s*'([^']+)'", meson)
        self.assertIsNotNone(match)
        release = self.root.find("releases/release")
        self.assertIsNotNone(release)
        self.assertEqual(release.get("version"), match.group(1))


class SchemaTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root = ET.parse(DATA / "com.enoch02.iwe.gschema.xml").getroot()
        cls.schema = cls.root.find("schema")
        cls.keys = {key.get("name"): key for key in cls.schema.findall("key")}

    def _default(self, name):
        return (self.keys[name].findtext("default") or "").strip()

    def _choices(self, name):
        return [
            choice.get("value") for choice in self.keys[name].findall("choices/choice")
        ]

    def test_schema_identity_and_keys(self):
        self.assertEqual(self.schema.get("id"), "com.enoch02.iwe")
        self.assertEqual(self.schema.get("path"), "/com/enoch02/iwe/")
        expected_types = {
            "font-family": "s",
            "font-size": "i",
            "line-width": "s",
            "theme": "s",
            "restore-session": "b",
        }
        self.assertEqual(set(self.keys), set(expected_types))
        for name, value_type in expected_types.items():
            self.assertEqual(self.keys[name].get("type"), value_type, name)

    def test_defaults(self):
        self.assertEqual(self._default("font-family"), "''")
        self.assertEqual(self._default("font-size"), "14")
        self.assertEqual(self._default("line-width"), "'comfortable'")
        self.assertEqual(self._default("theme"), "'system'")
        self.assertEqual(self._default("restore-session"), "true")

    def test_font_size_range(self):
        size_range = self.keys["font-size"].find("range")
        self.assertEqual(size_range.get("min"), "8")
        self.assertEqual(size_range.get("max"), "32")

    def test_choices(self):
        self.assertEqual(
            self._choices("line-width"),
            ["narrow", "comfortable", "wide", "full"],
        )
        self.assertEqual(self._choices("theme"), ["system", "light", "dark"])


class DesktopEntryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        parser = configparser.ConfigParser(interpolation=None)
        parser.read(DATA / "com.enoch02.iwe.desktop.in", encoding="utf-8")
        cls.entry = parser["Desktop Entry"]

    def test_identity_and_actions(self):
        self.assertEqual(self.entry["name"], "Ìwé")
        self.assertEqual(self.entry["exec"], "iwe %U")
        self.assertEqual(self.entry["icon"], "com.enoch02.iwe")
        self.assertEqual(self.entry["type"], "Application")
        self.assertEqual(self.entry["terminal"], "false")
        self.assertEqual(self.entry["dbusactivatable"], "false")
        self.assertIn("text/markdown;", self.entry["mimetype"])
        self.assertIn("Office;", self.entry["categories"])
        self.assertIn("Viewer;", self.entry["categories"])
