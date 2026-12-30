# mkdocs-wsu

MkDocs theme of the [WSU Carbon Lab](https://labs.wsu.edu/carbon/), for Python projects and courses. It shares the look of [X-ray Atlas](https://xrayatlas.wsu.edu).

![The home page of the X-ray scattering course](./.github/assets/screenshot.png)

## Quick start

```shell
uv add --dev "mkdocs-wsu @ git+https://github.com/WSU-Carbon-Lab/mkdocs-wsu"
```

```yaml
# mkdocs.yml
site_name: My project
theme:
  name: wsu
```

See [Python projects](./pages/docs/12_python_projects.md) for a complete configuration, and [Get started](./pages/docs/10_get_started.md#migrate-from-mkdocs-rsoxs) to migrate from `mkdocs-rsoxs`.

## Relation to mkdocs-shadcn

This is a fork of [mkdocs-shadcn](https://github.com/asiffer/mkdocs-shadcn) by [@asiffer](https://github.com/asiffer), released under the same [MIT license](./LICENSE). The Python module is still called `shadcn`, which keeps upstream updates easy to merge:

```shell
git remote add upstream https://github.com/asiffer/mkdocs-shadcn
git fetch upstream
git merge upstream/master
bun run build
```

The identity is in [`tailwind/wsu.css`](./tailwind/wsu.css) (colors, typography, footer) and in `shadcn/css/pygments/wsu-*.css` (code). Because of the shared module, do not install both packages in the same environment.

## Development

You need [uv](https://docs.astral.sh/uv/) and [bun](https://bun.sh/).

```shell
uv sync --all-extras
bun install
uv run pre-commit install
```

The site in `pages/` is both the documentation and the test bench. Run these two commands in parallel:

```shell
uv run manage.py runserver  # serve pages/
bun dev                     # compile tailwind/ to shadcn/css/base.css
```

After a change in `shadcn/js/`, refresh the integrity attributes of the templates, or browsers will refuse the script:

```shell
uv run manage.py integrity --force
```

The curve above the footer is the computed scattering of a sphere. Its parameters are in `internal/curve.py`:

```shell
uv run manage.py curve
```

### Tests

```shell
uv run playwright install chromium
uv run pytest
```
