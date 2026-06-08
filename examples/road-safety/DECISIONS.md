# Decisions

- This example uses `book.yaml` for explicit chapter and backmatter ordering.
- The four graphs are PNG files so they work with the default `xelatex`/`graphicx` setup.
- The example keeps tables in Markdown so Pandoc owns table conversion.
- Citations use five surname-year style keys in `references.bib`.
- Figure references use Pandoc identifiers such as `{#fig:crash-trend}` and references such as `@fig:crash-trend`.
- Index entries use raw LaTeX such as `\index{speed management}`.

