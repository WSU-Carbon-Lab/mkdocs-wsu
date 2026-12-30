"""What this fork adds to mkdocs-shadcn"""

from __future__ import annotations

import re

import pytest
from bs4 import BeautifulSoup
from conftest import FileHandler, ShadcnProject, http_server
from playwright.sync_api import Page, expect

PYMDOWN = {
    "markdown_extensions": [
        "admonition",
        "pymdownx.details",
        "pymdownx.superfences",
        {"pymdownx.arithmatex": {"generic": True}},
        {"pymdownx.tabbed": {"alternate_style": True}},
        {"toc": {"permalink": True}},
    ]
}

CONTENT = """# A *long* title

```console
$ uv sync
Resolved 2 packages
$ uv run fit.py
```

```python
q = 1  # (1)
r = 2  # a comment (2)
```

1. The scattering vector, in Å$^{-1}$.

```mermaid
flowchart LR
    A["X-ray\\nsource"] --> B[Sample]
```

=== "macOS"

    First tab

=== "Linux"

    Second tab
"""


@pytest.fixture
def wsu_project(shadcn_project: ShadcnProject) -> ShadcnProject:
    shadcn_project.update_config(
        {
            "theme": {"name": "wsu"},
            "repo_url": "https://github.com/WSU-Carbon-Lab/demo",
            "nav": [{"Home": "index.md"}, {"Short": "demo.md"}],
            **PYMDOWN,
        }
    )
    shadcn_project.write_file("demo.md", CONTENT)
    return shadcn_project


def _soup(project: ShadcnProject, relpath: str) -> BeautifulSoup:
    return BeautifulSoup(
        project.get_built_file(relpath).read_text(encoding="utf-8"),
        "html.parser",
    )


def _write_pyproject(project: ShadcnProject, build_system: bool):
    file = project.path / "pyproject.toml"
    content = file.read_text(encoding="utf-8")
    # `uv init` may add it, depending on its version
    content = re.sub(
        r"^\[build-system\]\n(?:(?!\[).*\n?)*", "", content, flags=re.MULTILINE
    )
    content += (
        "\n[project.urls]\n"
        'Repository = "https://github.com/WSU-Carbon-Lab/demo/"\n'
        'Issues = "https://github.com/WSU-Carbon-Lab/demo/issues"\n'
    )
    if build_system:
        content += '\n[build-system]\nrequires = ["hatchling"]\n'
        content += 'build-backend = "hatchling.build"\n'
    file.write_text(content, encoding="utf-8")


def test_markdown_rendering(wsu_project: ShadcnProject):
    wsu_project.build()
    soup = _soup(wsu_project, "demo.md")

    # the heading of the page wins over the navigation title
    heading = soup.select_one("#page-header h1")
    assert heading is not None
    assert heading.get_text().strip() == "A long title"
    assert heading.em is not None
    assert heading.select_one(".headerlink") is None
    assert soup.title is not None
    assert soup.title.string == "A long title - Testing pages"

    # code is styled without any configuration
    assert soup.find("link", id="pygments-light") is not None
    assert len(soup.select("article div.codehilite")) == 2
    assert soup.select_one("article div.language-console") is not None
    assert soup.select_one("article pre.mermaid") is not None

    unit = soup.select_one("article .math-unit")
    assert unit is not None
    assert unit.get_text().startswith("Å")

    # mermaid is heavy: only where there is a diagram
    assert soup.find("script", attrs={"data-library": True}) is not None
    home = _soup(wsu_project, "index.md")
    assert home.find("script", attrs={"data-library": True}) is None


def test_highlight_options_are_kept(wsu_project: ShadcnProject):
    wsu_project.update_config(
        {
            "markdown_extensions": [
                "pymdownx.superfences",
                {"pymdownx.highlight": {"css_class": "custom"}},
            ]
        }
    )
    wsu_project.build()
    soup = _soup(wsu_project, "demo.md")
    assert soup.select_one("article div.custom") is not None
    assert soup.select_one("article div.codehilite") is None


@pytest.mark.parametrize("is_package", [True, False])
def test_project_metadata(wsu_project: ShadcnProject, is_package: bool):
    _write_pyproject(wsu_project, build_system=is_package)
    wsu_project.build()
    soup = _soup(wsu_project, "index.md")
    footer = soup.find("footer")
    assert footer is not None

    # only packages have a version worth showing
    version = soup.find(id="project-version")
    assert (version is not None) is is_package
    assert ("0.1.0" in footer.get_text()) is is_package

    hrefs = [str(a["href"]).rstrip("/") for a in footer.find_all("a")]
    assert hrefs.count("https://github.com/WSU-Carbon-Lab/demo") == 1
    assert "https://github.com/WSU-Carbon-Lab/demo/issues" in hrefs
    assert "https://labs.wsu.edu/carbon" in hrefs


def test_without_search_plugin(wsu_project: ShadcnProject):
    # the filters of the theme are not available in this case
    wsu_project.update_config({"plugins": []})
    wsu_project.build()
    heading = _soup(wsu_project, "demo.md").select_one("#page-header h1")
    assert heading is not None
    assert heading.get_text().strip() == "Short"


def test_without_lab(wsu_project: ShadcnProject):
    wsu_project.update_config({"theme": {"name": "wsu", "lab": None}})
    wsu_project.build()
    footer = _soup(wsu_project, "index.md").find("footer")
    assert footer is not None
    assert "Carbon Lab" not in footer.get_text()


@pytest.fixture
def demo_url(wsu_project: ShadcnProject, random_port: int):
    # browsers refuse scripts with an integrity attribute from file://
    wsu_project.build()
    server = http_server(FileHandler(wsu_project.site_dir), port=random_port)
    yield f"http://127.0.0.1:{random_port}/demo/"
    server.shutdown()


def test_in_browser(demo_url: str, page: Page):
    page.goto(demo_url)

    # terminal: only the commands are copied
    copied = page.evaluate(
        "codeText(document.querySelector('.language-console code'))"
    )
    assert copied == "uv sync\nuv run fit.py\n"

    # code notes: the marker is not part of the code
    notes = page.locator("article .code-note")
    assert notes.count() == 1
    assert notes.first.get_attribute("data-note") == "1"
    copied = page.evaluate(
        "codeText(document.querySelector('.language-python code'))"
    )
    assert copied == "q = 1\nr = 2  # a comment (2)\n"

    # tabs
    assert page.get_by_text("First tab").is_visible()
    assert not page.get_by_text("Second tab").is_visible()
    page.locator(".tabbed-labels label").nth(1).click()
    assert not page.get_by_text("First tab").is_visible()
    assert page.get_by_text("Second tab").is_visible()


def test_mobile_menu(demo_url: str, page: Page):
    page.set_viewport_size({"width": 390, "height": 844})
    page.goto(demo_url)

    menu = page.locator("#bottom-sidebar")
    button = page.locator("#burger-button")
    button.click()
    assert menu.is_visible()
    current = menu.locator("a[aria-current=page]")
    assert current.inner_text() == "Short"

    page.keyboard.press("Escape")
    assert not menu.is_visible()
    # the close event comes slightly after
    expect(button).to_have_attribute("data-state", "closed")

    # search is available on phones too
    page.locator("button[aria-controls=search-dialog]:visible").click()
    assert page.locator("#search-dialog input").is_visible()


INDEX = """# Learning X-ray scattering

The *first* paragraph.

## Who this is for

Students.
"""


def _course(project: ShadcnProject, chapters: int) -> ShadcnProject:
    """A course made of chapters, made of sections, made of pages"""
    nav: list[dict] = [{"Home": "index.md"}]
    for c in range(1, chapters + 1):
        sections = []
        for s in (1, 2):
            pages = []
            for name in ("index", "lesson"):
                relpath = f"c{c}/s{s}/{name}.md"
                project.write_file(relpath, f"# {name} {c}.{s}\n")
                pages.append({f"{name} {c}.{s}": relpath})
            sections.append({f"Section {c}.{s}": pages})
        nav.append({f"Chapter {c}": sections})
    project.write_file("index.md", INDEX)
    project.update_config(
        {
            "theme": {
                "name": "wsu",
                "home": {
                    "figure": "sphere",
                    "chapters": {"Chapter 1": "What comes first."},
                },
            },
            "nav": nav,
        }
    )
    project.build()
    return project


def _texts(soup: BeautifulSoup, selector: str) -> list[str]:
    return [" ".join(e.get_text().split()) for e in soup.select(selector)]


def test_home(wsu_project: ShadcnProject):
    soup = _soup(_course(wsu_project, chapters=2), "index.md")

    # the text of the page is kept, each part of it once
    assert _texts(soup, "#home h1") == ["Learning X-ray scattering"]
    assert _texts(soup, ".home-lead") == ["The first paragraph."]
    assert _texts(soup, "#home .typography p") == ["Students."]
    assert soup.title is not None
    assert soup.title.string == "Learning X-ray scattering - Testing pages"

    # a card for each chapter
    cards = soup.select(".home-cards h2 a")
    assert [a.get_text() for a in cards] == ["Chapter 1", "Chapter 2"]
    assert [a["href"] for a in cards] == ["c1/s1/", "c2/s1/"]
    assert _texts(soup, ".home-cards p") == [
        "What comes first.",
        "4 pages",
        "4 pages",
    ]
    assert soup.select_one(".home-contents") is None
    assert _texts(soup, "#home-start") == ["Start with Chapter 1"]
    assert soup.select_one("[data-sidebar=content]") is None


def test_home_without_chapters(wsu_project: ShadcnProject):
    wsu_project.write_file("guide/index.md", "# Guide\n")
    wsu_project.write_file("guide/lesson.md", "# Lesson\n")
    guide = [{"Overview": "guide/index.md"}, {"Lesson": "guide/lesson.md"}]
    wsu_project.update_config(
        {
            "theme": {"name": "wsu", "home": True},
            "nav": [{"Home": "index.md"}, {"Guide": guide}],
        }
    )
    wsu_project.build()
    soup = _soup(wsu_project, "index.md")
    assert soup.select_one(".home-cards") is None
    assert soup.select_one("#sphere-figure") is None
    # a section leads to its index, which is not repeated next to it
    assert _texts(soup, ".home-contents a") == ["Guide", "Lesson"]
    assert _texts(soup, "#home-start") == ["Start with Guide"]


def test_chapters(wsu_project: ShadcnProject):
    soup = _soup(_course(wsu_project, chapters=2), "c1/s2/lesson.md")
    assert soup.select_one("#home") is None
    pages = ["Home", "index 1.1", "lesson 1.1", "index 1.2", "lesson 1.2"]
    for menu in ("[data-sidebar=content]", "#bottom-sidebar"):
        assert "Chapter 1" in _texts(soup, f"{menu} p")
    # the pages of the other chapters are left out, not the chapters
    assert _texts(soup, "[data-sidebar=content] a") == pages
    assert _texts(soup, "#bottom-sidebar a") == [
        "Home",
        "Chapter 2",
        *pages[1:],
    ]
    others = soup.select(".other-chapters a")
    assert [" ".join(a.get_text().split()) for a in others] == [
        "Next chapter Chapter 2"
    ]
    assert others[0]["href"] == "../../../c2/s1/"
    assert _texts(soup, ".page-link.previous small") == ["Previous"]
    assert _texts(soup, ".page-link.next small") == ["Next, Chapter 2"]


def test_single_chapter(wsu_project: ShadcnProject):
    soup = _soup(_course(wsu_project, chapters=1), "c1/s1/lesson.md")
    # nothing to tell apart
    assert soup.select_one(".other-chapters") is None
    assert "Chapter 1" not in _texts(soup, "[data-sidebar=content] p")
    assert _texts(soup, ".page-link.next small") == ["Next, Section 1.2"]


def test_home_in_browser(
    wsu_project: ShadcnProject, random_port: int, page: Page
):
    course = _course(wsu_project, chapters=2)
    server = http_server(FileHandler(course.site_dir), port=random_port)
    base = f"http://127.0.0.1:{random_port}"
    try:
        page.goto(base)
        resume = page.locator("#home-continue")
        assert not resume.is_visible()

        # the first minimum of a sphere is at qR = 4.49
        slider = page.locator("#sphere-radius")
        for radius in (20, 50, 150):
            slider.fill(str(radius))
            assert page.locator("output").inner_text() == f"{radius} Å"
            text = page.locator("#sphere-figure .value").text_content()
            assert text is not None
            q = float(text.split()[2])
            assert q * radius == pytest.approx(4.49, rel=0.03)

        # readers find the page they left
        page.goto(f"{base}/c2/s1/lesson/")
        page.goto(base)
        assert resume.inner_text() == "Continue with lesson 2.1"
        resume.click()
        page.wait_for_url(f"{base}/c2/s1/lesson/")
    finally:
        server.shutdown()
