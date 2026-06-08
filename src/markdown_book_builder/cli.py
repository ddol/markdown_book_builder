from __future__ import annotations

import argparse
import sys
from pathlib import Path

from . import __version__
from .builder import (
    BuildError,
    build_chapter,
    build_pdf,
    build_print_ready,
    build_tex,
    check_deps,
    clean,
    project_root,
    watch,
)
from .config import ConfigError
from .scaffold import ScaffoldError, init_project


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        return int(args.func(args) or 0)
    except (BuildError, ConfigError, ScaffoldError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print("\nstopped", file=sys.stderr)
        return 130


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="bookbuild")
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    subparsers = parser.add_subparsers(dest="command", required=True)

    init = subparsers.add_parser("init", help="create a new book project")
    init.add_argument("path", nargs="?", default=".", help="project directory to create")
    init.add_argument("--title", default="Starter Book")
    init.add_argument("--author", default="Author Name")
    init.add_argument("--force", action="store_true", help="write into a non-empty directory")
    init.set_defaults(func=cmd_init)

    deps = subparsers.add_parser("deps", help="print dependency installation guidance")
    deps.set_defaults(func=cmd_deps)

    check = subparsers.add_parser("check-deps", help="check required external tools")
    check.set_defaults(func=cmd_check_deps)

    tex = subparsers.add_parser("tex", help="convert configured Markdown files to LaTeX")
    tex.set_defaults(func=cmd_tex)

    pdf = subparsers.add_parser("pdf", help="build the final PDF")
    pdf.set_defaults(func=cmd_pdf)

    chapter = subparsers.add_parser("chapter", help="convert one configured chapter")
    chapter.add_argument("slug")
    chapter.set_defaults(func=cmd_chapter)

    clean_parser = subparsers.add_parser("clean", help="remove generated build files")
    clean_parser.set_defaults(func=cmd_clean)

    distclean = subparsers.add_parser("distclean", help="remove generated build files and PDFs")
    distclean.set_defaults(func=cmd_distclean)

    watch_parser = subparsers.add_parser("watch", help="watch sources and rebuild the PDF")
    watch_parser.add_argument("--interval", type=float, default=2.0)
    watch_parser.set_defaults(func=cmd_watch)

    print_ready = subparsers.add_parser("print-ready", help="build a printer handoff PDF")
    print_ready.set_defaults(func=cmd_print_ready)

    return parser


def cmd_init(args: argparse.Namespace) -> int:
    init_project(Path(args.path), title=args.title, author=args.author, force=args.force)
    return 0


def cmd_deps(args: argparse.Namespace) -> int:
    del args
    print_install_guidance()
    return 0


def cmd_check_deps(args: argparse.Namespace) -> int:
    del args
    return 0 if check_deps(project_root()) else 1


def cmd_tex(args: argparse.Namespace) -> int:
    del args
    build_tex(project_root())
    return 0


def cmd_pdf(args: argparse.Namespace) -> int:
    del args
    build_pdf(project_root())
    return 0


def cmd_chapter(args: argparse.Namespace) -> int:
    output = build_chapter(project_root(), args.slug)
    print(f"chapter generated at {output}")
    return 0


def cmd_clean(args: argparse.Namespace) -> int:
    del args
    clean(project_root())
    return 0


def cmd_distclean(args: argparse.Namespace) -> int:
    del args
    clean(project_root(), include_dist=True)
    return 0


def cmd_watch(args: argparse.Namespace) -> int:
    watch(project_root(), interval=args.interval)
    return 0


def cmd_print_ready(args: argparse.Namespace) -> int:
    del args
    build_print_ready(project_root())
    return 0


def print_install_guidance() -> None:
    print(
        """Install the external publishing toolchain:

macOS:
  brew install pandoc
  brew install --cask mactex

Ubuntu/Debian:
  sudo apt-get update
  sudo apt-get install -y pandoc latexmk texlive-xetex texlive-latex-extra texlive-bibtex-extra biber makeindex

Then run:
  bookbuild check-deps
"""
    )
