import tempfile
import unittest
from pathlib import Path
from unittest import mock

from markdown_book_builder.builder import build_chapter, build_tex, preprocess_markdown
from markdown_book_builder.cli import main
from markdown_book_builder.scaffold import init_project


class ScaffoldTests(unittest.TestCase):
    def test_init_project_writes_expected_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "book"
            init_project(root, title="Test Book", author="Test Author")

            self.assertTrue((root / "book.yaml").exists())
            self.assertTrue((root / "main.tex").exists())
            self.assertTrue((root / "content" / "chapters" / "sample-chapter.md").exists())
            self.assertTrue((root / "figures" / "sample-placeholder.png").exists())
            self.assertEqual((root / "figures" / "sample-placeholder.png").read_bytes()[:8], b"\x89PNG\r\n\x1a\n")
            self.assertIn(r"\newcounter{none}", (root / "main.tex").read_text(encoding="utf-8"))

    def test_cli_init(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "cli-book"
            code = main(["init", str(root), "--title", "CLI Book", "--author", "CLI Author"])

            self.assertEqual(code, 0)
            self.assertIn('title: "CLI Book"', (root / "book.yaml").read_text(encoding="utf-8"))

    def test_preprocesses_figure_and_diagram_refs_only(self):
        text = "See Figure @fig:sample and Diagram @dia:flow, with citation [@Jacobs1961]."

        converted = preprocess_markdown(text)

        self.assertIn(r"\ref{fig:sample}", converted)
        self.assertIn(r"\ref{dia:flow}", converted)
        self.assertIn("[@Jacobs1961]", converted)

    def test_build_chapter_invokes_pandoc(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "book"
            init_project(root, title="Test Book", author="Test Author")

            with mock.patch("markdown_book_builder.builder.run") as run:
                output = build_chapter(root, "sample-chapter")

            self.assertEqual(output, root / "build" / "tex" / "chapters" / "sample-chapter.tex")
            self.assertTrue((root / "build" / "preprocessed" / "sample-chapter.md").exists())
            self.assertEqual(run.call_count, 1)
            self.assertEqual(run.call_args.args[0][0], "pandoc")

    def test_build_tex_writes_include_files_in_config_order(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "book"
            init_project(root, title="Test Book", author="Test Author")

            with mock.patch("markdown_book_builder.builder.run"):
                build_tex(root)

            body = (root / "build" / "tex" / "book-body.tex").read_text(encoding="utf-8")
            backmatter = (root / "build" / "tex" / "book-backmatter.tex").read_text(encoding="utf-8")
            self.assertIn(r"\input{build/tex/chapters/sample-chapter.tex}", body)
            self.assertIn(r"\input{build/tex/backmatter/appendix-a.tex}", backmatter)
            self.assertIn(r"\input{build/tex/backmatter/plates.tex}", backmatter)


if __name__ == "__main__":
    unittest.main()

