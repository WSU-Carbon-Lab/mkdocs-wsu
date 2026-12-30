---
title: Python projects
summary: A complete configuration, and what it gives you.
new: true
---

## Configuration

This `mkdocs.yml` suits most of our packages and tutorials. Copy it next to `pyproject.toml`.

```yaml
site_name: my-package
site_url: https://wsu-carbon-lab.github.io/my-package
repo_url: https://github.com/WSU-Carbon-Lab/my-package

theme:
  name: wsu

plugins:
  - search
  - mkdocstrings:
      handlers:
        python:
          paths: [src]
          options:
            docstring_style: numpy # or google

markdown_extensions:
  - admonition
  - tables
  - pymdownx.details
  - pymdownx.highlight
  - pymdownx.superfences
  - pymdownx.tabbed:
      alternate_style: true
  - pymdownx.arithmatex:
      generic: true
  - toc:
      permalink: true
```

The API reference also needs `mkdocstrings[python]`.

## Project metadata

The theme reads `pyproject.toml`, next to `mkdocs.yml` or one folder above. If the project has a `[build-system]`, it is a package: its version appears in the top bar, and with the supported Python versions in the footer. A course or an analysis repository has none, so nothing is shown.

The links of `[project.urls]` are listed in the footer.

Everything is available in your own templates as `config.extra.project`. To change a value, set it in `mkdocs.yml`:

```yaml
extra:
  project:
    version: 2.0.0rc1
```

## API reference

Write `:::` followed by the path of a module, a class or a function.

::: internal.curve.form_factor
    options:
      heading_level: 3

## Terminal sessions

Use the `console` language. The copy button takes the commands only, without the prompts and the output.

````markdown
```console
$ uv add numpy
Resolved 2 packages in 12ms
$ uv run python fit.py
```
````

!!! note
    It relies on `pymdownx.highlight`, which this site does not use. Other extensions keep the regular style.

## Notes on a line of code

End a line with a numbered comment, and put a numbered list right after the block. Each number becomes a marker that leads to its explanation.

````markdown
```python
q = np.logspace(-3, 0, 500)  # (1)
```

1. 500 points, evenly spaced on a log scale.
````

```python
import numpy as np

q = np.logspace(-3, 0, 500)  # (1)
P = form_factor(q, R=50)  # (2)
```

1. 500 points, evenly spaced on a log scale.
2. The radius is in angstroms, so $q$ is in inverse angstroms.

## Exercises

The `example` admonition is made for exercises. Follow it with a collapsible `success` block for the solution.

```markdown
!!! example "Try it yourself"
    Where is the first minimum of $P(q)$ for a sphere of 50 Å?

??? success "Solution"
    At $q = 4.49 / R$, that is 0.09 Å$^{-1}$.
```

!!! example "Try it yourself"
    Where is the first minimum of $P(q)$ for a sphere of 50 Å?

/// details | Solution
    type: success

At $q = 4.49 / R$, that is 0.09 Å$^{-1}$.
///

## Diagrams

With `pymdownx.superfences`, a `mermaid` block is drawn with the colors of the theme.

````markdown
```mermaid
flowchart LR
    A[Source] --> B[Sample] --> C[Detector]
```
````
