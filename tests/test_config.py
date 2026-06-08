import unittest

from markdown_book_builder.config import ConfigError, parse_simple_yaml, validate_config


class ConfigTests(unittest.TestCase):
    def test_parse_and_validate_book_yaml(self):
        data = parse_simple_yaml(
            """title: "Example Book"
author: "Ada Writer"
output_name: "example-book"
engine: "xelatex"
index_tool: "makeindex"
chapters:
  - slug: "intro"
    title: "Introduction"
    path: "content/chapters/intro.md"
backmatter:
  - slug: "appendix"
    title: "Appendix"
    path: "content/backmatter/appendix.md"
"""
        )

        config = validate_config(data)

        self.assertEqual(config.title, "Example Book")
        self.assertEqual(config.engine, "xelatex")
        self.assertEqual(config.chapters[0].slug, "intro")
        self.assertEqual(config.backmatter[0].path.as_posix(), "content/backmatter/appendix.md")

    def test_rejects_duplicate_chapter_slugs(self):
        data = parse_simple_yaml(
            """title: "Example Book"
author: "Ada Writer"
output_name: "example-book"
engine: "xelatex"
index_tool: "makeindex"
chapters:
  - slug: "intro"
    title: "Introduction"
    path: "content/chapters/intro.md"
  - slug: "intro"
    title: "Duplicate"
    path: "content/chapters/duplicate.md"
"""
        )

        with self.assertRaises(ConfigError):
            validate_config(data)

    def test_rejects_unsupported_engine(self):
        data = parse_simple_yaml(
            """title: "Example Book"
author: "Ada Writer"
output_name: "example-book"
engine: "pdflatex"
index_tool: "makeindex"
chapters:
  - slug: "intro"
    title: "Introduction"
    path: "content/chapters/intro.md"
"""
        )

        with self.assertRaises(ConfigError):
            validate_config(data)


if __name__ == "__main__":
    unittest.main()

