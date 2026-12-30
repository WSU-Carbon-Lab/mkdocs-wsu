from __future__ import annotations

import re
from typing import Any, cast

from mkdocs.config.defaults import MkDocsConfig
from mkdocs.structure import StructureItem
from mkdocs.structure.nav import Navigation, Section
from mkdocs.structure.pages import Page
from mkdocs.utils.templates import TemplateContext

from shadcn.filters import keep_letter_hyphens
from shadcn.plugins.mixins.base import Mixin

# the title of the page, then its first paragraph
OPENING = re.compile(
    r"\s*(?:<h1[^>]*>.*?</h1>)?\s*(?:<p>(?P<lead>.*?)</p>)?", re.DOTALL
)


def find_chapters(nav: Navigation) -> list[Section]:
    """Return the top level sections, if some of them contain sections"""
    sections = [item for item in nav if isinstance(item, Section)]
    if any(isinstance(c, Section) for s in sections for c in s.children):
        return sections
    return []


def current_chapter(chapters: list[Section]) -> Section | None:
    """Return the chapter being read. A single one is always current"""
    if len(chapters) == 1:
        return chapters[0]
    return next((c for c in chapters if c.active), None)


def flatten(item: StructureItem) -> list[StructureItem]:
    """Return the pages and links below a navigation item"""
    if isinstance(item, Section):
        return [page for child in item.children for page in flatten(child)]
    return [item]


def contents(items: list[StructureItem]) -> list[dict[str, Any]]:
    """Return a row for each item: its title, its target and its pages"""
    rows = []
    for item in items:
        pages = flatten(item)
        if not pages:
            continue
        first = pages[0]
        # the title of a section already leads to its index
        if first is item or (isinstance(first, Page) and first.is_index):
            pages = pages[1:]
        rows.append({"item": item, "target": first, "pages": pages})
    return rows


def cards(
    chapters: list[Section], summaries: dict[str, str]
) -> list[dict[str, Any]]:
    """Return a card for each chapter: its target, size and summary"""
    out = []
    for chapter in chapters:
        pages = flatten(chapter)
        if not pages:
            continue
        meta = getattr(pages[0], "meta", None) or {}
        out.append(
            {
                "title": chapter.title,
                "target": pages[0],
                "size": len(pages),
                "summary": summaries.get(chapter.title) or meta.get("summary"),
            }
        )
    return out


def neighbours(
    chapters: list[Section], current: Section | None
) -> list[dict[str, Any]]:
    """Return the chapters before and after the current one"""
    if current is None:
        return []
    chapters = [c for c in chapters if flatten(c)]
    index = chapters.index(current)
    around = [
        ("Previous chapter", chapters[index - 1] if index > 0 else None),
        ("Next chapter", next(iter(chapters[index + 1 :]), None)),
    ]
    return [
        {"label": label, "title": c.title, "target": flatten(c)[0]}
        for label, c in around
        if c
    ]


def split_opening(html: str) -> tuple[str, str]:
    """Split the content of a page into its first paragraph and the rest"""
    match = OPENING.match(html)
    if not match:
        return "", html
    return match.group("lead") or "", html[match.end() :]


class HomeMixin(Mixin):
    """A mixin to turn the index into a landing page (see `theme.home`)"""

    def on_page_context(
        self,
        context: TemplateContext,
        page: Page,
        config: MkDocsConfig,
        nav: Navigation,
    ):
        options = config.theme.get("home")
        if options:
            if not isinstance(options, dict):
                options = {}
            variables = cast("dict[str, Any]", context)
            chapters = find_chapters(nav)
            variables["chapters"] = chapters
            variables["chapter"] = chapter = current_chapter(chapters)
            variables["other_chapters"] = neighbours(chapters, chapter)
            if page.is_homepage:
                lead, body = split_opening(page.content or "")
                others = [
                    i for i in nav if i is not page and i not in chapters
                ]
                variables["home"] = {
                    "lead": keep_letter_hyphens(lead),
                    "body": body,
                    "cards": cards(chapters, options.get("chapters") or {}),
                    "rows": contents(others),
                    "pages": [p for i in nav for p in flatten(i)],
                    "figure": options.get("figure"),
                }
        return super().on_page_context(context, page, config=config, nav=nav)
