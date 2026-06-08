# Decisions

This project implements a reusable Python package for building Markdown-authored books through Pandoc and LaTeX.

## Locked Decisions

- Package/import name: `markdown_book_builder`.
- CLI entrypoints: `bookbuild` and `python -m markdown_book_builder`.
- CLI implementation: standard-library `argparse`; no runtime Python dependencies.
- Default LaTeX engine: `xelatex`.
- Build configuration: `book.yaml` owns engine, output name, ordered chapters, ordered backmatter, and optional plates/back matter entries.
- Pandoc metadata: `metadata.yaml` remains available for document metadata passed to Pandoc.
- Chapter inclusion: generated LaTeX includes are derived from explicit `book.yaml` order, never filesystem sorting.
- Shell scripts: omitted; `Makefile` targets call the Python CLI directly.
- Docker: documented as an optional command path only; no Dockerfile in v1.
- Figure references: Markdown uses Pandoc-style identifiers such as `{#fig:sample}` and references such as `@fig:sample`.
- Index entries: Markdown may use raw LaTeX `\index{term}`.
- Generated LaTeX under `build/` is disposable and must not be hand-edited.
- Final PDFs are written under `dist/`.

## Implementation Notes

- `main.tex` is the stable LaTeX entrypoint and inputs generated files under `build/tex/`.
- `bookbuild tex` converts Markdown sources and writes generated include files from `book.yaml`.
- `bookbuild pdf` runs `bookbuild tex`, invokes `latexmk`, and copies the resulting PDF to `dist/`.
- `bookbuild print-ready` validates dependencies, builds the PDF, and writes a `*-print.pdf` copy in `dist/`.
- `bookbuild init` scaffolds a compiling starter book and writes a generated PNG placeholder figure.

