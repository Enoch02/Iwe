# SPDX-License-Identifier: GPL-3.0-or-later
"""Tests for the app-owned WebKit document shell."""

import unittest
from unittest.mock import Mock

from gi.repository import WebKit

from iwe.document_view import _CSP, _decide_policy, _document_html


class DocumentViewTests(unittest.TestCase):
    def test_document_shell_escapes_title_and_blocks_scripts(self) -> None:
        html = _document_html("<title>&.md", "<p>safe body</p>")

        self.assertIn("&lt;title&gt;&amp;.md", html)
        self.assertIn("<p>safe body</p>", html)
        self.assertIn("Content-Security-Policy", html)
        self.assertIn("default-src 'none'", _CSP)
        self.assertNotIn("script-src", _CSP)

    def _decision(self, navigation_type: WebKit.NavigationType) -> Mock:
        action = Mock()
        action.get_navigation_type.return_value = navigation_type
        decision = Mock()
        decision.get_navigation_action.return_value = action
        return decision

    def test_allows_app_initiated_loads(self) -> None:
        decision = self._decision(WebKit.NavigationType.OTHER)

        blocked = _decide_policy(
            decision, WebKit.PolicyDecisionType.NAVIGATION_ACTION
        )

        self.assertFalse(blocked)
        decision.ignore.assert_not_called()

    def test_blocks_link_navigation(self) -> None:
        decision = self._decision(WebKit.NavigationType.LINK_CLICKED)

        blocked = _decide_policy(
            decision, WebKit.PolicyDecisionType.NAVIGATION_ACTION
        )

        self.assertTrue(blocked)
        decision.ignore.assert_called_once_with()

    def test_blocks_new_windows(self) -> None:
        decision = Mock()

        blocked = _decide_policy(decision, WebKit.PolicyDecisionType.NEW_WINDOW_ACTION)

        self.assertTrue(blocked)
        decision.ignore.assert_called_once_with()


if __name__ == "__main__":
    unittest.main()
