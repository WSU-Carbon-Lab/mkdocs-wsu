from __future__ import annotations

from mkdocs.config.defaults import MkDocsConfig
from mkdocs.plugins import get_plugin_logger

from shadcn.plugins.mixins.base import Mixin

HIGHLIGHT = "pymdownx.highlight"
SUPERFENCES = "pymdownx.superfences"

logger = get_plugin_logger("mixins/code")


class CodeMixin(Mixin):
    """A mixin to align the pymdownx code extensions with the theme.

    The stylesheets target the `codehilite` class whereas pymdownx uses
    `highlight` by default. The language class lets us style terminals.
    """

    def on_config(self, config: MkDocsConfig):
        extensions = config.markdown_extensions
        if SUPERFENCES in extensions and HIGHLIGHT not in extensions:
            extensions.append(HIGHLIGHT)

        if HIGHLIGHT in extensions:
            highlight = config.mdx_configs.setdefault(HIGHLIGHT, {})
            highlight.setdefault("css_class", "codehilite")
            highlight.setdefault("pygments_lang_class", True)

        if SUPERFENCES in extensions:
            self._add_mermaid(config)

        return super().on_config(config)

    def _add_mermaid(self, config: MkDocsConfig):
        from pymdownx.superfences import fence_code_format

        superfences = config.mdx_configs.setdefault(SUPERFENCES, {})
        fences = list(superfences.get("custom_fences") or [])
        if any(fence.get("name") == "mermaid" for fence in fences):
            return
        logger.debug("Adding the mermaid fence")
        fences.append(
            {
                "name": "mermaid",
                "class": "mermaid",
                "format": fence_code_format,
            }
        )
        superfences["custom_fences"] = fences
