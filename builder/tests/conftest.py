"""A local fixture repo stands in for the upstream repo, so no test touches the network."""

import gzip
import json
import os
import subprocess
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path

import pytest
from typer.testing import CliRunner, Result

from builder.cli import app

# Written out by hand from the SPDX BSD-3-Clause text.
BSD_3_CLAUSE = """\
Copyright 2010 Example Authors

Redistribution and use in source and binary forms, with or without
modification, are permitted provided that the following conditions are
met:

1.  Redistributions of source code must retain the above copyright
    notice, this list of conditions and the following disclaimer.

2.  Redistributions in binary form must reproduce the above copyright
    notice, this list of conditions and the following disclaimer in the
    documentation and/or other materials provided with the distribution.

3.  Neither the name of the copyright holder nor the names of its
    contributors may be used to endorse or promote products derived from
    this software without specific prior written permission.

THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS
"AS IS" AND ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT
LIMITED TO, THE IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS FOR A
PARTICULAR PURPOSE ARE DISCLAIMED. IN NO EVENT SHALL THE COPYRIGHT
HOLDER OR CONTRIBUTORS BE LIABLE FOR ANY DIRECT, INDIRECT, INCIDENTAL,
SPECIAL, EXEMPLARY, OR CONSEQUENTIAL DAMAGES (INCLUDING, BUT NOT LIMITED
TO, PROCUREMENT OF SUBSTITUTE GOODS OR SERVICES; LOSS OF USE, DATA, OR
PROFITS; OR BUSINESS INTERRUPTION) HOWEVER CAUSED AND ON ANY THEORY OF
LIABILITY, WHETHER IN CONTRACT, STRICT LIABILITY, OR TORT (INCLUDING
NEGLIGENCE OR OTHERWISE) ARISING IN ANY WAY OUT OF THE USE OF THIS
SOFTWARE, EVEN IF ADVISED OF THE POSSIBILITY OF SUCH DAMAGE.
"""

COMMIT_DATE = "2024-03-05T12:00:00+00:00"


def git(repo: Path, *args: str) -> str:
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env |= {
        "GIT_CONFIG_GLOBAL": os.devnull,
        "GIT_CONFIG_NOSYSTEM": "1",
        "GIT_AUTHOR_NAME": "Fixture",
        "GIT_AUTHOR_EMAIL": "fixture@example.invalid",
        "GIT_COMMITTER_NAME": "Fixture",
        "GIT_COMMITTER_EMAIL": "fixture@example.invalid",
        "GIT_AUTHOR_DATE": COMMIT_DATE,
        "GIT_COMMITTER_DATE": COMMIT_DATE,
    }
    done = subprocess.run(
        ["git", "-C", str(repo), *args], check=True, capture_output=True, text=True, env=env
    )
    return done.stdout.strip()


@dataclass
class Upstream:
    """The fixture repo. `commit` writes the given files and returns the commit's sha."""

    path: Path

    def commit(self, files: Mapping[str, str | bytes], symlinks: Mapping[str, str] = {}) -> str:
        for name, content in files.items():
            target = self.path / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(content.encode() if isinstance(content, str) else content)
        for name, points_to in symlinks.items():
            (self.path / name).symlink_to(points_to)
        git(self.path, "add", "--all", "--force")
        git(self.path, "commit", "--quiet", "--allow-empty", "--message", "fixture")
        return git(self.path, "rev-parse", "HEAD")


@pytest.fixture
def upstream(tmp_path: Path) -> Upstream:
    path = tmp_path / "upstream"
    path.mkdir()
    git(path, "init", "--quiet")
    return Upstream(path)


@dataclass
class Build:
    """Runs `codenav-build snapshot` against the fixture repo and reads back what it wrote."""

    source: Path
    data_dir: Path

    def snapshot(self, sha: str, repo: str = "flask") -> Result:
        args = ["snapshot", "--repo", repo, "--sha", sha]
        args += ["--source", str(self.source), "--data-dir", str(self.data_dir)]
        return CliRunner().invoke(app, args)

    def bundle(self, repo: str = "flask") -> Path:
        return self.data_dir / "bundles" / repo

    def meta(self, repo: str = "flask") -> dict[str, object]:
        loaded: dict[str, object] = json.loads((self.bundle(repo) / "meta.json").read_text())
        return loaded

    def tree(self, repo: str = "flask") -> list[dict[str, object]]:
        loaded = json.loads((self.bundle(repo) / "tree.json").read_text())
        files: list[dict[str, object]] = loaded["files"]
        return files

    def contents(self, repo: str = "flask") -> dict[str, str]:
        """Every file in the Snapshot, found the way a reader would: tree first, then its pack."""
        found: dict[str, str] = {}
        for entry in self.tree(repo):
            pack = (self.bundle(repo) / str(entry["pack"])).read_bytes()
            path = str(entry["path"])
            found[path] = json.loads(gzip.decompress(pack))[path]
        return found


@pytest.fixture
def build(upstream: Upstream, tmp_path: Path) -> Build:
    return Build(source=upstream.path, data_dir=tmp_path / "data")
