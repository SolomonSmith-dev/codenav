"""The `codenav-build` command line."""

import re
from pathlib import Path
from typing import Annotated

import typer

from .errors import BuildError
from .repos import REPOS
from .snapshot import build_snapshot

app = typer.Typer(no_args_is_help=True)


@app.callback()
def main() -> None:
    """Build and check the Snapshot Bundles that CodeNav players search."""


def _known_repo(value: str) -> str:
    if value not in REPOS:
        raise typer.BadParameter(f"unknown repo. Known: {', '.join(REPOS)}")
    return value


def _full_sha(value: str) -> str:
    if not re.fullmatch(r"[0-9a-fA-F]{40}", value):
        raise typer.BadParameter("give the full 40 character commit sha")
    return value.lower()


@app.command()
def snapshot(
    repo: Annotated[str, typer.Option(help="Repo id.", callback=_known_repo)],
    sha: Annotated[str, typer.Option(help="Full 40 character commit sha.", callback=_full_sha)],
    source: Annotated[
        str | None,
        typer.Option(
            help="Fetch from this mirror of upstream (git URL or path). "
            "The metadata still names upstream, so give an upstream commit."
        ),
    ] = None,
    data_dir: Annotated[Path, typer.Option(help="Where clones and Bundles go.")] = Path("data"),
) -> None:
    """Take a Snapshot of a repo at one commit and write its Bundle."""
    chosen = REPOS[repo]
    try:
        bundle = build_snapshot(chosen, sha, source or chosen.url, data_dir)
    except BuildError as error:
        typer.echo(f"{type(error).__name__}: {error}", err=True)
        raise typer.Exit(1) from error
    typer.echo(f"Wrote {bundle}")
