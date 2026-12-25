"""Tests for the Tornado UI module."""

# Copyright (c) Jupyter Development Team
# Distributed under the terms of the Simplified BSD License.

from html.parser import HTMLParser
from unittest.mock import MagicMock

from terminado.uimodule import Terminal


class _Tags(HTMLParser):
    """Record start and end tags.

    HTML ignores the slash of `<div/>`, so it counts as a start tag only.
    """

    def __init__(self) -> None:
        super().__init__()
        self.tags: list[str] = []

    def handle_starttag(self, tag: str, attrs: object) -> None:
        self.tags.append(tag)

    def handle_startendtag(self, tag: str, attrs: object) -> None:
        self.tags.append(tag)

    def handle_endtag(self, tag: str) -> None:
        self.tags.append("/" + tag)


def test_render_closes_container() -> None:
    module = Terminal(MagicMock())
    parser = _Tags()
    parser.feed(module.render("/websocket", rows=30, cols=90))
    assert parser.tags == ["div", "/div"]
