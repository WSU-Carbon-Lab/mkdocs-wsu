import os
import re
from base64 import b64encode
from hashlib import sha384
from pathlib import Path
from typing import Annotated

import typer

from internal.common import THEME_PATH, info, log

SCRIPT_TAG = re.compile(r"<script\b(?:[^>\"]|\"[^\"]*\")*>")
SOURCE = re.compile(r"src=\"[^\"]*'([a-zA-Z0-9_./-]+[.]js)'")
INTEGRITY = re.compile(r" ?integrity=\"[^\"]*\"")


def list_templates(directory: Path):
    out = set()
    for file in os.listdir(directory):
        fp = directory / file
        if file.endswith(".html"):
            out.add(fp)
    return out


def get_templates():
    out = {THEME_PATH / "main.html"}
    out.update(list_templates(THEME_PATH / "templates"))
    out.update(list_templates(THEME_PATH / "templates" / "external"))
    return out


def integrity(
    force: Annotated[
        bool, typer.Option(help="Force update of all integrity attributes")
    ] = False,
):
    """Generate integrity attributes for all <script src=""></script>
    tags in the templates. The rest of the templates is left as is.
    """

    def update(match: re.Match) -> str:
        tag = match.group(0)
        source = SOURCE.search(tag)
        if not source or (INTEGRITY.search(tag) and not force):
            return tag
        log(f"Processing script: {source.group(1)}")
        digest = sha384((THEME_PATH / source.group(1)).read_bytes()).digest()
        attribute = f' integrity="sha384-{b64encode(digest).decode()}"'
        if INTEGRITY.search(tag):
            return INTEGRITY.sub(attribute, tag)
        return "<script" + attribute + tag[len("<script") :]

    for file in get_templates():
        content = file.read_text(encoding="utf-8")
        updated = SCRIPT_TAG.sub(update, content)
        if updated != content:
            file.write_text(updated, encoding="utf-8")
            info(f"Updated integrity attributes in {file}")
