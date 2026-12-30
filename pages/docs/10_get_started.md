---
title: Get started
summary: Add the theme to a project
---

## Install

The theme is installed from GitHub.

=== "uv"

        :::bash
        uv add --dev "mkdocs-wsu @ git+https://github.com/WSU-Carbon-Lab/mkdocs-wsu"

=== "pip"

        :::bash
        pip install "mkdocs-wsu @ git+https://github.com/WSU-Carbon-Lab/mkdocs-wsu"

!!! warning "Do not install it next to mkdocs-shadcn"
    Both packages provide the same `shadcn` Python module. Uninstall `mkdocs-shadcn` first if your project uses it.

## Create the documentation

From the root of your project:

```shell
uv run mkdocs new .
```

Then select the theme in `mkdocs.yml`:

```yaml
site_name: My project
theme:
  name: wsu
```

And open <http://127.0.0.1:8000> while you write:

```shell
uv run mkdocs serve --livereload
```

## Migrate from mkdocs-rsoxs

Change the name of the theme and remove the `rsoxs` plugin, which has no equivalent here: `search` does the work. The `extra.als_group` block becomes the [`lab`](./15_configuration.md#lab-dict) option of the theme.

```diff
 theme:
-  name: rsoxs
+  name: wsu

 plugins:
-  - rsoxs
   - search
```
