from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any


class ConfigError(ValueError):
    """Raised when book.yaml cannot be parsed or validated."""


@dataclass(frozen=True)
class BookItem:
    slug: str
    title: str
    path: Path


@dataclass(frozen=True)
class BookConfig:
    title: str
    author: str
    output_name: str
    engine: str
    index_tool: str
    chapters: tuple[BookItem, ...]
    backmatter: tuple[BookItem, ...]


def load_book_config(project_root: Path) -> BookConfig:
    config_path = project_root / "book.yaml"
    if not config_path.exists():
        raise ConfigError(f"missing config file: {config_path}")
    parsed = parse_simple_yaml(config_path.read_text(encoding="utf-8"))
    return validate_config(parsed)


def validate_config(data: dict[str, Any]) -> BookConfig:
    title = required_string(data, "title")
    author = required_string(data, "author")
    output_name = required_string(data, "output_name")
    engine = required_string(data, "engine")
    index_tool = required_string(data, "index_tool")
    if engine not in {"xelatex", "lualatex"}:
        raise ConfigError("engine must be xelatex or lualatex")
    chapters = parse_items(data.get("chapters"), "chapters")
    backmatter = parse_items(data.get("backmatter", []), "backmatter")
    if not chapters:
        raise ConfigError("chapters must contain at least one item")
    return BookConfig(
        title=title,
        author=author,
        output_name=output_name,
        engine=engine,
        index_tool=index_tool,
        chapters=tuple(chapters),
        backmatter=tuple(backmatter),
    )


def required_string(data: dict[str, Any], key: str) -> str:
    value = data.get(key)
    if not isinstance(value, str) or not value.strip():
        raise ConfigError(f"{key} must be a non-empty string")
    return value.strip()


def parse_items(value: Any, key: str) -> list[BookItem]:
    if not isinstance(value, list):
        raise ConfigError(f"{key} must be a list")
    items: list[BookItem] = []
    seen: set[str] = set()
    for index, raw in enumerate(value, start=1):
        if not isinstance(raw, dict):
            raise ConfigError(f"{key}[{index}] must be a mapping")
        slug = required_string(raw, "slug")
        title = required_string(raw, "title")
        path = required_string(raw, "path")
        if slug in seen:
            raise ConfigError(f"duplicate slug in {key}: {slug}")
        seen.add(slug)
        items.append(BookItem(slug=slug, title=title, path=Path(path)))
    return items


def parse_simple_yaml(text: str) -> dict[str, Any]:
    """Parse the small YAML subset emitted by bookbuild init.

    Supported forms are top-level scalar keys and top-level lists of mappings:

    key: "value"
    items:
      - slug: "example"
        title: "Example"
        path: "content/example.md"
    """

    result: dict[str, Any] = {}
    current_list_name: str | None = None
    current_item: dict[str, str] | None = None

    for line_number, raw_line in enumerate(text.splitlines(), start=1):
        line = strip_comment(raw_line).rstrip()
        if not line.strip():
            continue
        indent = len(line) - len(line.lstrip(" "))
        stripped = line.strip()

        if indent == 0:
            current_list_name = None
            current_item = None
            key, value = split_key_value(stripped, line_number)
            if value == "":
                result[key] = []
                current_list_name = key
            else:
                result[key] = parse_scalar(value)
            continue

        if current_list_name is None:
            raise ConfigError(f"unsupported indentation at line {line_number}")

        if indent == 2 and stripped.startswith("- "):
            item_text = stripped[2:].strip()
            current_item = {}
            existing = result.get(current_list_name)
            if not isinstance(existing, list):
                raise ConfigError(f"{current_list_name} is not a list at line {line_number}")
            existing.append(current_item)
            if item_text:
                key, value = split_key_value(item_text, line_number)
                current_item[key] = parse_scalar(value)
            continue

        if indent != 4:
            raise ConfigError(f"unsupported indentation at line {line_number}")
        if current_item is None:
            raise ConfigError(f"list item value before list item at line {line_number}")
        key, value = split_key_value(stripped, line_number)
        current_item[key] = parse_scalar(value)

    return result


def split_key_value(text: str, line_number: int) -> tuple[str, str]:
    if ":" not in text:
        raise ConfigError(f"expected key/value pair at line {line_number}")
    key, value = text.split(":", 1)
    key = key.strip()
    if not key:
        raise ConfigError(f"empty key at line {line_number}")
    return key, value.strip()


def parse_scalar(value: str) -> Any:
    if value in {"true", "True"}:
        return True
    if value in {"false", "False"}:
        return False
    if len(value) >= 2 and value[0] == value[-1] == '"':
        return value[1:-1].replace('\\"', '"').replace("\\\\", "\\")
    if len(value) >= 2 and value[0] == value[-1] == "'":
        return value[1:-1].replace("''", "'")
    return value


def strip_comment(line: str) -> str:
    in_single = False
    in_double = False
    for index, char in enumerate(line):
        if char == "'" and not in_double:
            in_single = not in_single
        elif char == '"' and not in_single:
            in_double = not in_double
        elif char == "#" and not in_single and not in_double:
            return line[:index]
    return line
