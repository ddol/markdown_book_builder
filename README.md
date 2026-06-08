# Markdown Book Builder

`markdown-book-builder` is a small Python package for scaffolding and building book projects whose source content is Markdown and whose final output is a LaTeX-built PDF.

The generated book project is intentionally boring:

- Markdown is the source of truth.
- Pandoc converts Markdown to generated LaTeX.
- `main.tex` is the LaTeX entrypoint.
- `latexmk` compiles the final PDF.
- `biblatex` and `biber` handle citations.
- Generated files live in `build/`.
- Final PDFs live in `dist/`.

## Install For Development

```sh
python3 -m pip install -e .
```

The package has no runtime Python dependencies. System build tools are still required for real PDF output: Pandoc, `latexmk`, `xelatex`, `biber`, and `makeindex`.

## Create A Book

```sh
bookbuild init my-book --title "My Book" --author "Author Name"
cd my-book
make check-deps
make pdf
```

The same commands can be run without the console script:

```sh
python3 -m markdown_book_builder init my-book
```

## CLI Commands

```sh
bookbuild init [path]
bookbuild check-deps
bookbuild tex
bookbuild pdf
bookbuild chapter chapter-slug
bookbuild clean
bookbuild distclean
bookbuild watch
bookbuild print-ready
```

Run commands from a generated book project root unless using `init`.

## Generated Project Workflow

Inside a generated book project:

```sh
make tex          # Markdown -> build/tex/**/*.tex
make pdf          # Markdown -> LaTeX -> dist/<output>.pdf
make chapter CH=sample-chapter
make print-ready
```

Edit `book.yaml` to control chapter order and output settings. Edit `metadata.yaml` for Pandoc document metadata.

## Tests

```sh
python3 -m unittest
```
