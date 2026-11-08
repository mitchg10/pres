"""Checks about live web embeds (audience polls and the like).

Both embed forms build cleanly and fail only in front of an audience: a background
iframe nobody can click, or an `http://` frame the browser silently refuses to load.
"""

from __future__ import annotations

import re
from collections.abc import Iterator

from presentation_maker.deck.checks.base import CheckContext, Diagnostic, Severity, check
from presentation_maker.deck.models import Slide

__all__ = ["embed_background_not_interactive", "embed_insecure_url"]

_IFRAME_SRC_RE = re.compile(r"<iframe\b[^>]*?\bsrc\s*=\s*[\"']([^\"']*)[\"']", re.IGNORECASE)
_BACKGROUND_IFRAME_KEYS = ("background-iframe", "data-background-iframe")
_INTERACTIVE_KEYS = ("background-interactive", "data-background-interactive")


@check("embed-background-not-interactive", Severity.WARNING)
def embed_background_not_interactive(context: CheckContext) -> Iterator[Diagnostic]:
    """A `background-iframe` without `background-interactive`: the poll can't be clicked."""
    for slide in context.deck.slides:
        if _background_url(slide) is None:
            continue
        if any(slide.attrs.get(key) for key in _INTERACTIVE_KEYS):
            continue
        yield _diagnostic(
            slide,
            "embed-background-not-interactive",
            Severity.WARNING,
            "Background iframe is not interactive, so it can't be clicked or voted in.",
            'Add background-interactive="true" to the slide attributes.',
            slide.origin.line,
        )


@check("embed-insecure-url", Severity.ERROR)
def embed_insecure_url(context: CheckContext) -> Iterator[Diagnostic]:
    """An `http://` embed. Decks are served over https, so the browser blocks it."""
    for slide in context.deck.slides:
        background = _background_url(slide)
        if background and background.lower().startswith("http://"):
            yield _insecure(slide, background, slide.origin.line)
        for line in slide.body:
            for url in _IFRAME_SRC_RE.findall(line.text):
                if url.lower().startswith("http://"):
                    yield _insecure(slide, url, line.origin.line)


def _background_url(slide: Slide) -> str | None:
    for key in _BACKGROUND_IFRAME_KEYS:
        value = slide.attrs.get(key)
        if value:
            return value
    return None


def _insecure(slide: Slide, url: str, line: int) -> Diagnostic:
    return _diagnostic(
        slide,
        "embed-insecure-url",
        Severity.ERROR,
        f"Embed uses plain http: {url!r}. Browsers block it as mixed content.",
        "Use the https:// form of the URL.",
        line,
    )


def _diagnostic(
    slide: Slide, rule: str, severity: Severity, message: str, hint: str, line: int
) -> Diagnostic:
    return Diagnostic(
        rule=rule,
        severity=severity,
        message=message,
        hint=hint,
        file=slide.origin.file,
        line=line,
        column=1,
        slide_id=slide.slide_id,
        slide_index=slide.index,
    )
