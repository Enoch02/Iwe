# SPDX-License-Identifier: GPL-3.0-or-later
"""Display sanitized Markdown inside an app-owned WebKit document."""

from __future__ import annotations

from html import escape

import gi

gi.require_version("WebKit", "6.0")

from gi.repository import WebKit

_CSP = "default-src 'none'; img-src data: file: http: https:; style-src 'unsafe-inline'"


def _document_html(title: str, body_html: str) -> str:
    """Build the application-owned document shell around sanitized content."""
    return (
        '<!doctype html><html><head><meta charset="utf-8">'
        f'<meta http-equiv="Content-Security-Policy" content="{_CSP}">'
        f"<title>{escape(title)}</title></head><body>{body_html}</body></html>"
    )


def _decide_policy(decision, decision_type) -> bool:
    """Allow app-initiated loads and block document-driven navigation."""
    if decision_type == WebKit.PolicyDecisionType.NAVIGATION_ACTION:
        navigation = decision.get_navigation_action()
        if navigation.get_navigation_type() == WebKit.NavigationType.OTHER:
            return False
        decision.ignore()
        return True

    if decision_type == WebKit.PolicyDecisionType.NEW_WINDOW_ACTION:
        decision.ignore()
        return True

    return False


class DocumentView(WebKit.WebView):
    """A WebKit view that accepts sanitized document bodies only."""

    def __init__(self, **kwargs: object) -> None:
        super().__init__(**kwargs)
        self.get_settings().set_enable_javascript(False)
        self.connect("decide-policy", self._handle_policy)

    def _handle_policy(self, _view, decision, decision_type) -> bool:
        return _decide_policy(decision, decision_type)

    def load_document(self, title: str, body_html: str, base_uri: str) -> None:
        """Load a sanitized body inside the app-owned HTML shell."""
        self.load_html(_document_html(title, body_html), base_uri)
