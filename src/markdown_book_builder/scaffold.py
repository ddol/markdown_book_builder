from __future__ import annotations

import re
import struct
import zlib
from pathlib import Path


class ScaffoldError(RuntimeError):
    """Raised when a project cannot be scaffolded."""


def init_project(path: Path, title: str, author: str, force: bool = False) -> None:
    root = path.resolve()
    if root.exists() and any(root.iterdir()) and not force:
        raise ScaffoldError(f"{root} is not empty; pass --force to write into it")
    root.mkdir(parents=True, exist_ok=True)
    output_name = slugify(title)

    directories = [
        "content/chapters",
        "content/backmatter",
        "figures",
        "diagrams",
        "build/tex/chapters",
        "build/tex/backmatter",
        "dist",
    ]
    for directory in directories:
        (root / directory).mkdir(parents=True, exist_ok=True)

    files = {
        "book.yaml": book_yaml(title, author, output_name),
        "metadata.yaml": metadata_yaml(title, author),
        "main.tex": main_tex(title, author),
        "references.bib": references_bib(),
        "content/chapters/sample-chapter.md": sample_chapter(),
        "content/backmatter/appendix-a.md": appendix(),
        "content/backmatter/plates.md": plates(),
        "Makefile": makefile(),
        "README.md": project_readme(title),
        ".gitignore": gitignore(),
        "DECISIONS.md": project_decisions(),
        "diagrams/.gitkeep": "",
    }
    for relative_path, content in files.items():
        destination = root / relative_path
        if destination.exists() and not force:
            raise ScaffoldError(f"{destination} already exists; pass --force to overwrite it")
        destination.write_text(content, encoding="utf-8")

    figure_path = root / "figures" / "sample-placeholder.png"
    if not figure_path.exists() or force:
        figure_path.write_bytes(placeholder_png())
    print(f"initialized book project at {root}")


def slugify(text: str) -> str:
    slug = re.sub(r"[^a-zA-Z0-9]+", "-", text.lower()).strip("-")
    return slug or "book"


def book_yaml(title: str, author: str, output_name: str) -> str:
    return f"""title: {yaml_quote(title)}
author: {yaml_quote(author)}
output_name: {yaml_quote(output_name)}
engine: "xelatex"
index_tool: "makeindex"
chapters:
  - slug: "sample-chapter"
    title: "Sample Chapter"
    path: "content/chapters/sample-chapter.md"
backmatter:
  - slug: "appendix-a"
    title: "Appendix A"
    path: "content/backmatter/appendix-a.md"
  - slug: "plates"
    title: "Figure Plates"
    path: "content/backmatter/plates.md"
"""


def metadata_yaml(title: str, author: str) -> str:
    return f"""---
title: {yaml_quote(title)}
author: {yaml_quote(author)}
lang: en-US
bibliography: references.bib
link-citations: true
---
"""


def main_tex(title: str, author: str) -> str:
    return rf"""\documentclass[11pt,openany]{{book}}

\usepackage{{fontspec}}
\usepackage{{graphicx}}
\usepackage{{longtable}}
\usepackage{{booktabs}}
\usepackage{{array}}
\usepackage{{calc}}
\usepackage{{caption}}
\usepackage{{microtype}}
\usepackage{{csquotes}}
\usepackage{{makeidx}}
\usepackage[hidelinks]{{hyperref}}
\usepackage{{bookmark}}
\usepackage[backend=biber,style=authoryear,sorting=nyt]{{biblatex}}

\addbibresource{{references.bib}}
\graphicspath{{{{figures/}}{{diagrams/}}}}
\makeindex
\newcounter{{none}}
\providecommand{{\tightlist}}{{%
  \setlength{{\itemsep}}{{0pt}}\setlength{{\parskip}}{{0pt}}}}

\title{{{latex_escape(title)}}}
\author{{{latex_escape(author)}}}
\date{{\today}}

\begin{{document}}

\frontmatter
\maketitle
\tableofcontents

\mainmatter
\input{{build/tex/book-body.tex}}

\appendix
\input{{build/tex/book-backmatter.tex}}

\backmatter
\printbibliography
\printindex

\end{{document}}
"""


def references_bib() -> str:
    return """@book{Jacobs1961,
  author = {Jacobs, Jane},
  title = {The Death and Life of Great American Cities},
  year = {1961},
  publisher = {Random House},
  location = {New York}
}
"""


def sample_chapter() -> str:
    return r"""# Sample Chapter

This chapter demonstrates citations, footnotes, figures, and index entries. Jane Jacobs is cited with Pandoc citation syntax [@Jacobs1961].

This sentence points to Figure @fig:sample-placeholder and includes an index entry.\index{sample term}

![Sample placeholder figure.](figures/sample-placeholder.png){#fig:sample-placeholder width=70%}

## A Section Heading

Markdown remains the source of truth. Generated LaTeX under `build/` should not be hand-edited.[^sample-note]

[^sample-note]: This is a Markdown footnote that Pandoc converts to LaTeX.
"""


def appendix() -> str:
    return """# Appendix A

Use back matter files for appendices, notes, glossaries, or other material that should appear after the main chapters.
"""


def plates() -> str:
    return """# Figure Plates

Optional plates can collect important figures and diagrams at the back of the book while chapters still reference the original figures.

![Sample plate placeholder.](figures/sample-placeholder.png){#fig:plate-placeholder width=80%}
"""


def makefile() -> str:
    return """.PHONY: deps check-deps tex pdf chapter clean distclean watch print-ready

deps:
\tbookbuild deps

check-deps:
\tbookbuild check-deps

tex:
\tbookbuild tex

pdf:
\tbookbuild pdf

chapter:
\t@test -n "$(CH)" || (echo "usage: make chapter CH=chapter-slug" && exit 2)
\tbookbuild chapter "$(CH)"

clean:
\tbookbuild clean

distclean:
\tbookbuild distclean

watch:
\tbookbuild watch

print-ready:
\tbookbuild print-ready
"""


def project_readme(title: str) -> str:
    return f"""# {title}

This book project produces a professional LaTeX-built PDF from Markdown-authored content.

## Workflow

1. Write chapters and back matter in Markdown.
2. Run Pandoc to convert Markdown into generated LaTeX under `build/tex/`.
3. Compile `main.tex` with `latexmk`.
4. Collect final PDFs under `dist/`.

Markdown files are the source of truth. Do not hand-edit generated files under `build/`.

## Install Dependencies

### macOS

```sh
brew install pandoc
brew install --cask mactex
```

After installing MacTeX, open a new shell so TeX binaries are on your `PATH`.

### Ubuntu/Debian

```sh
sudo apt-get update
sudo apt-get install -y pandoc latexmk texlive-xetex texlive-latex-extra texlive-bibtex-extra biber makeindex
```

Some distributions provide `makeindex` through TeX Live packages rather than a package named `makeindex`.

### Optional Docker Build

From this directory, run a Pandoc/TeX image with the project mounted:

```sh
docker run --rm -it -v "$PWD:/work" -w /work pandoc/latex:latest make pdf
```

## Build The Book

```sh
make check-deps
make tex
make pdf
```

The final PDF is written to `dist/`.

## Build Or Check One Chapter

```sh
make chapter CH=sample-chapter
```

This converts only the configured chapter with slug `sample-chapter` to `build/tex/chapters/sample-chapter.tex`.

## Add A Chapter

1. Create a Markdown file under `content/chapters/`.
2. Add an entry to the `chapters` list in `book.yaml`.
3. Run `make tex` or `make pdf`.

Chapter order is the order in `book.yaml`.

## Add A Citation

Add a BibLaTeX entry to `references.bib` using a surname-year key such as `Smith2020`.

Reference it in Markdown with Pandoc citation syntax:

```md
This claim cites Smith [@Smith2020].
```

The book uses `biblatex` with `biber`.

## Add A Figure Or Diagram

Place figures under `figures/` and diagrams under `diagrams/`.

Use Pandoc image identifiers:

```md
![Caption text.](figures/example.png){{#fig:example width=80%}}

See Figure @fig:example.
```

`bookbuild` converts `@fig:example` and `@dia:example` references into LaTeX references during conversion.

## Add Index Entries

Use raw LaTeX in Markdown:

```md
Important term\\index{{Important term}}
```

The index is generated during the LaTeX build and printed at the end of the book.

## Print-Ready PDF

```sh
make print-ready
```

This checks dependencies, builds the PDF, and writes a `*-print.pdf` copy under `dist/`.

Printer-specific requirements such as trim size, bleed, embedded profile, or PDF/X validation should be confirmed with the printer before final delivery.
"""


def gitignore() -> str:
    return """build/
dist/
*.aux
*.bbl
*.bcf
*.blg
*.fdb_latexmk
*.fls
*.idx
*.ilg
*.ind
*.log
*.out
*.run.xml
*.synctex.gz
"""


def project_decisions() -> str:
    return """# Decisions

- Markdown files under `content/` are the source of truth.
- Generated LaTeX under `build/` must not be hand-edited.
- Final PDFs are written under `dist/`.
- `book.yaml` controls build settings and chapter/backmatter order.
- `main.tex` is the stable LaTeX entrypoint.
- Pandoc converts Markdown to LaTeX.
- `latexmk` compiles the PDF with `xelatex` by default.
- Citations use `biblatex` and `biber`.
- Citation keys use surname-year style, for example `Jacobs1961`.
- Markdown citations use Pandoc syntax, for example `[@Jacobs1961]`.
- Index entries use raw LaTeX, for example `\\index{term}`.
- Figure references use identifiers such as `{#fig:example}` and references such as `@fig:example`.
"""


def latex_escape(value: str) -> str:
    replacements = {
        "\\": r"\textbackslash{}",
        "&": r"\&",
        "%": r"\%",
        "$": r"\$",
        "#": r"\#",
        "_": r"\_",
        "{": r"\{",
        "}": r"\}",
    }
    return "".join(replacements.get(char, char) for char in value)


def yaml_quote(value: str) -> str:
    escaped = value.replace("\\", "\\\\").replace('"', '\\"')
    return f'"{escaped}"'


def placeholder_png(width: int = 800, height: int = 450) -> bytes:
    rows = []
    for y in range(height):
        row = bytearray([0])
        for x in range(width):
            border = x < 8 or y < 8 or x >= width - 8 or y >= height - 8
            diagonal = abs((x / width) - (y / height)) < 0.01 or abs((x / width) + (y / height) - 1) < 0.01
            if border or diagonal:
                row.extend((40, 60, 70))
            else:
                row.extend((230, 235, 238))
        rows.append(bytes(row))
    raw = b"".join(rows)
    return (
        b"\x89PNG\r\n\x1a\n"
        + png_chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0))
        + png_chunk(b"IDAT", zlib.compress(raw))
        + png_chunk(b"IEND", b"")
    )


def png_chunk(kind: bytes, data: bytes) -> bytes:
    payload = kind + data
    return struct.pack(">I", len(data)) + payload + struct.pack(">I", zlib.crc32(payload) & 0xFFFFFFFF)
