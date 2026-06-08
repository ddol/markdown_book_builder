# Road Safety Signals

This is an example book for `markdown-book-builder`. It contains three short chapters, four graph figures, two Markdown tables, and five road-safety references.

## Build

From this directory:

```sh
make check-deps
make pdf
```

Or, without installing the package entrypoint:

```sh
PYTHONPATH=../../src python3 -m markdown_book_builder pdf
```

The final PDF is written under `dist/`.

## Contents

- `content/chapters/01-risk-landscape.md`
- `content/chapters/02-speed-and-design.md`
- `content/chapters/03-data-and-interventions.md`
- `figures/graph-crash-trend.png`
- `figures/graph-speed-risk.png`
- `figures/graph-intervention-cost.png`
- `figures/graph-mode-share-risk.png`

