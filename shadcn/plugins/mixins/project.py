from __future__ import annotations

import sys
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path
from typing import Any

from mkdocs.config.defaults import MkDocsConfig
from mkdocs.plugins import get_plugin_logger

from shadcn.plugins.mixins.base import Mixin

if sys.version_info >= (3, 11):
    import tomllib
else:
    import tomli as tomllib  # ty:ignore[unresolved-import]

PROJECT_KEY = "project"

# these point to the site being built, or repeat the repository link
IGNORED_URLS = {"documentation", "docs", "homepage"}

logger = get_plugin_logger("mixins/project")


def find_pyproject(config_file_path: str | None) -> Path | None:
    """Find pyproject.toml next to mkdocs.yml, or one folder above"""
    if not config_file_path:
        return None
    root = Path(config_file_path).resolve().parent
    for directory in (root, root.parent):
        candidate = directory / "pyproject.toml"
        if candidate.is_file():
            return candidate
    return None


def read_project(pyproject: Path) -> dict[str, Any]:
    """Extract what the templates need from pyproject.toml"""
    data = tomllib.loads(pyproject.read_text(encoding="utf-8"))
    project = data.get("project", {})
    if not project:
        return {}

    name = project.get("name", "")
    number = project.get("version")
    if number is None and "version" in project.get("dynamic", []):
        try:
            number = version(name)
        except PackageNotFoundError:
            logger.debug(f"'{name}' is not installed, its version is unknown")

    return {
        "name": name,
        "version": number,
        "description": project.get("description"),
        "requires_python": project.get("requires-python"),
        "urls": {
            label: url
            for label, url in project.get("urls", {}).items()
            if label.lower() not in IGNORED_URLS
        },
        # without a build system there is nothing to install or release
        "is_package": "build-system" in data,
    }


class ProjectMixin(Mixin):
    """A mixin to expose pyproject.toml metadata as `config.extra.project`"""

    def on_config(self, config: MkDocsConfig):
        pyproject = find_pyproject(config.config_file_path)
        project: dict[str, Any] = {}
        if pyproject:
            try:
                project = read_project(pyproject)
            except (OSError, tomllib.TOMLDecodeError) as err:
                logger.warning(f"Could not read {pyproject}: {err}")

        # values from mkdocs.yml have priority
        project.update(config.extra.get(PROJECT_KEY) or {})
        config.extra[PROJECT_KEY] = project
        return super().on_config(config)
