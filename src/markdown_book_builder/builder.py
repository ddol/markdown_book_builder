from __future__ import annotations

import re
import shutil
import subprocess
import time
from pathlib import Path

from .config import BookConfig, BookItem, ConfigError, load_book_config
from .deps import check_dependencies, missing_required


class BuildError(RuntimeError):
    """Raised when an external build command fails."""


def project_root(path: Path | None = None) -> Path:
    root = (path or Path.cwd()).resolve()
    if not (root / "book.yaml").exists():
        raise ConfigError(f"book.yaml not found in {root}")
    return root


def check_deps(root: Path) -> bool:
    config = load_book_config(root)
    statuses = check_dependencies(config.engine, config.index_tool)
    for status in statuses:
        marker = "OK" if status.found else "MISSING"
        requirement = "required" if status.required else "optional"
        location = f" ({status.path})" if status.path else ""
        print(f"{marker:7} {status.name} [{requirement}]{location}")
    missing = missing_required(statuses)
    if missing:
        print("\nInstall the missing tools, then run bookbuild check-deps again.")
        return False
    return True


def build_tex(root: Path) -> None:
    config = load_book_config(root)
    ensure_build_dirs(root)
    for item in config.chapters:
        convert_markdown(root, item, root / "build" / "tex" / "chapters" / f"{item.slug}.tex")
    for item in config.backmatter:
        convert_markdown(root, item, root / "build" / "tex" / "backmatter" / f"{item.slug}.tex")
    write_include_files(root, config)


def build_chapter(root: Path, slug: str) -> Path:
    config = load_book_config(root)
    chapter = next((item for item in config.chapters if item.slug == slug), None)
    if chapter is None:
        known = ", ".join(item.slug for item in config.chapters)
        raise ConfigError(f"unknown chapter {slug!r}; known chapters: {known}")
    ensure_build_dirs(root)
    output_path = root / "build" / "tex" / "chapters" / f"{chapter.slug}.tex"
    convert_markdown(root, chapter, output_path)
    return output_path


def build_pdf(root: Path) -> Path:
    config = load_book_config(root)
    build_tex(root)
    output_dir = root / "build" / "latex"
    output_dir.mkdir(parents=True, exist_ok=True)
    engine_flag = "-pdfxe" if config.engine == "xelatex" else "-pdflua"
    command = [
        "latexmk",
        engine_flag,
        "-interaction=nonstopmode",
        "-halt-on-error",
        "-file-line-error",
        f"-outdir={output_dir}",
        "main.tex",
    ]
    run(command, root)
    source_pdf = output_dir / "main.pdf"
    if not source_pdf.exists():
        raise BuildError(f"latexmk completed but did not produce {source_pdf}")
    dist_dir = root / "dist"
    dist_dir.mkdir(exist_ok=True)
    final_pdf = dist_dir / f"{config.output_name}.pdf"
    shutil.copy2(source_pdf, final_pdf)
    print(f"wrote {final_pdf}")
    return final_pdf


def build_print_ready(root: Path) -> Path:
    if not check_deps(root):
        raise BuildError("missing required dependencies")
    final_pdf = build_pdf(root)
    print_pdf = final_pdf.with_name(f"{final_pdf.stem}-print.pdf")
    shutil.copy2(final_pdf, print_pdf)
    print(f"wrote {print_pdf}")
    return print_pdf


def clean(root: Path, include_dist: bool = False) -> None:
    build_dir = root / "build"
    if build_dir.exists():
        shutil.rmtree(build_dir)
        print(f"removed {build_dir}")
    if include_dist:
        dist_dir = root / "dist"
        if dist_dir.exists():
            shutil.rmtree(dist_dir)
            print(f"removed {dist_dir}")


def watch(root: Path, interval: float = 2.0) -> None:
    print("watching book sources; press Ctrl-C to stop")
    previous = snapshot(root)
    build_pdf(root)
    while True:
        time.sleep(interval)
        current = snapshot(root)
        if current != previous:
            previous = current
            try:
                build_pdf(root)
            except Exception as exc:  # pragma: no cover - interactive loop
                print(f"build failed: {exc}")


def ensure_build_dirs(root: Path) -> None:
    (root / "build" / "tex" / "chapters").mkdir(parents=True, exist_ok=True)
    (root / "build" / "tex" / "backmatter").mkdir(parents=True, exist_ok=True)


def convert_markdown(root: Path, item: BookItem, output_path: Path) -> None:
    input_path = root / item.path
    if not input_path.exists():
        raise ConfigError(f"missing Markdown source for {item.slug}: {item.path}")
    preprocessed = preprocess_markdown(input_path.read_text(encoding="utf-8"))
    preprocess_dir = root / "build" / "preprocessed"
    preprocess_dir.mkdir(parents=True, exist_ok=True)
    preprocessed_path = preprocess_dir / f"{item.slug}.md"
    preprocessed_path.write_text(preprocessed, encoding="utf-8")
    command = [
        "pandoc",
        str(preprocessed_path.relative_to(root)),
        "--from=markdown+raw_tex+footnotes+citations+implicit_figures+link_attributes",
        "--to=latex",
        "--top-level-division=chapter",
        "--biblatex",
        "--metadata-file=metadata.yaml",
        "--bibliography=references.bib",
        f"--resource-path={resource_path()}",
        "--output",
        str(output_path.relative_to(root)),
    ]
    run(command, root)
    print(f"wrote {output_path.relative_to(root)}")


def preprocess_markdown(text: str) -> str:
    return re.sub(r"(?<![\w-])@(fig|dia):([A-Za-z0-9_.:-]+)", r"\\ref{\1:\2}", text)


def resource_path() -> str:
    return ".:content:content/chapters:content/backmatter:figures:diagrams"


def write_include_files(root: Path, config: BookConfig) -> None:
    body = ["% Generated by bookbuild tex. Do not edit.\n"]
    body.extend(f"\\input{{build/tex/chapters/{item.slug}.tex}}\n" for item in config.chapters)
    backmatter = ["% Generated by bookbuild tex. Do not edit.\n"]
    backmatter.extend(f"\\input{{build/tex/backmatter/{item.slug}.tex}}\n" for item in config.backmatter)
    (root / "build" / "tex" / "book-body.tex").write_text("".join(body), encoding="utf-8")
    (root / "build" / "tex" / "book-backmatter.tex").write_text("".join(backmatter), encoding="utf-8")


def run(command: list[str], cwd: Path) -> None:
    try:
        subprocess.run(command, cwd=cwd, check=True)
    except FileNotFoundError as exc:
        raise BuildError(f"missing executable: {command[0]}") from exc
    except subprocess.CalledProcessError as exc:
        joined = " ".join(command)
        raise BuildError(f"command failed with exit code {exc.returncode}: {joined}") from exc


def snapshot(root: Path) -> dict[Path, tuple[int, int]]:
    watched_suffixes = {".md", ".yaml", ".yml", ".tex", ".bib", ".png", ".jpg", ".jpeg", ".pdf"}
    ignored = {root / "build", root / "dist"}
    files: dict[Path, tuple[int, int]] = {}
    for path in root.rglob("*"):
        if any(path == item or item in path.parents for item in ignored):
            continue
        if path.is_file() and path.suffix.lower() in watched_suffixes:
            stat = path.stat()
            files[path.relative_to(root)] = (stat.st_mtime_ns, stat.st_size)
    return files
