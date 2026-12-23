"""Read one pinned commit from git without checking it out.

Reading blobs straight from the object store means no upstream file is written to disk,
no symlink is followed and no checkout filter or hook runs.
"""

import subprocess
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path

from .errors import FetchFailed

REGULAR_FILE_MODES = (b"100644", b"100755")


@dataclass(frozen=True)
class Commit:
    git_dir: Path
    sha: str

    def date(self) -> str:
        """The day the commit was made, in UTC."""
        seconds = int(_git(self.git_dir, "show", "--no-patch", "--format=%ct", self.sha))
        return datetime.fromtimestamp(seconds, UTC).date().isoformat()

    def files(self) -> list[tuple[str, bytes]]:
        """Path and bytes of every regular file, ordered by path."""
        wanted: list[tuple[str, bytes]] = []
        for record in _git(self.git_dir, "ls-tree", "-r", "-z", self.sha).split(b"\0"):
            if not record:
                continue
            info, raw_path = record.split(b"\t", 1)
            mode, _, blob = info.split()
            if mode in REGULAR_FILE_MODES:
                wanted.append((raw_path.decode(), blob))
        blobs = _git(
            self.git_dir, "cat-file", "--batch", stdin=b"".join(b + b"\n" for _, b in wanted)
        )
        files: list[tuple[str, bytes]] = []
        offset = 0
        for path, _ in wanted:
            header_end = blobs.index(b"\n", offset)
            size = int(blobs[offset:header_end].split()[2])
            start = header_end + 1
            files.append((path, blobs[start : start + size]))
            offset = start + size + 1
        return sorted(files)


def fetch(source: str, sha: str, git_dir: Path) -> Commit:
    """Fetch one commit from `source` into the bare clone at `git_dir`."""
    try:
        if not git_dir.exists():
            git_dir.parent.mkdir(parents=True, exist_ok=True)
            _git(git_dir, "init", "--quiet", "--bare")
        _git(git_dir, "fetch", "--quiet", "--depth=1", "--no-tags", "--end-of-options", source, sha)
        kind = _git(git_dir, "cat-file", "-t", sha).decode().strip()
    except subprocess.CalledProcessError as error:
        reason = error.stderr.decode(errors="replace").strip()
        raise FetchFailed(f"git could not fetch {sha} from {source}: {reason}") from error
    if kind != "commit":
        raise FetchFailed(f"{sha} is a {kind}, not a commit")
    return Commit(git_dir, sha)


def _git(git_dir: Path, *args: str, stdin: bytes = b"") -> bytes:
    command = ["git", f"--git-dir={git_dir}", *args]
    return subprocess.run(command, check=True, capture_output=True, input=stdin).stdout
