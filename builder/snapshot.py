"""Build the Bundle for one Snapshot.

A Bundle is a folder with:

- `meta.json`: what the Snapshot is (`id`, `name`, `url`, `license_spdx`, `sha`,
  `snapshot_date`, `file_count`, `bytes`)
- `tree.json`: `{"files": [{"path", "size", "pack"}]}`, ordered by path
- `files-NNN.json.gz`: gzipped `{path: text}` packs
- `LICENSE`: the upstream license, byte for byte
"""

import gzip
import json
import re
import tempfile
from pathlib import Path

from . import gitrepo
from .errors import BundleTooLarge, LicenseNotAllowed, TooManyFiles
from .license import identify
from .repos import Repo

MAX_FILES = 3_000
# 15 MB, counted over everything a player downloads: packs, tree and LICENSE.
MAX_BUNDLE_BYTES = 15_000_000
PACK_TARGET_BYTES = 1_000_000
# `LICENSE`, `LICENSE.txt`, `COPYING.LESSER`, `LICENSE-APACHE`: a file at the root, not code.
LICENSE_NAME = re.compile(r"(LICEN[CS]E|COPYING)([._-][^/]*)?", re.IGNORECASE)
CODE_SUFFIXES = (".py", ".pyi", ".js", ".ts", ".sh", ".json", ".yml", ".yaml", ".toml")


def build_snapshot(repo: Repo, sha: str, source: str, data_dir: Path) -> Path:
    """Write `data_dir/bundles/<repo id>/`. A failed build leaves any earlier Bundle as it was."""
    commit = gitrepo.fetch(source, sha, data_dir / "repos" / f"{repo.id}.git")
    files = commit.files()
    license_file, license_spdx = _license(files)
    kept = [(path, data, text) for path, data in files if (text := _as_text(data)) is not None]
    if len(kept) > MAX_FILES:
        raise TooManyFiles(f"{len(kept)} files, the limit is {MAX_FILES}")

    bundles = data_dir / "bundles"
    bundles.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=f".{repo.id}-", dir=bundles) as scratch:
        staging = Path(scratch) / repo.id
        staging.mkdir()
        (staging / "LICENSE").write_bytes(license_file)
        _write_files(staging, kept)
        size = sum(path.stat().st_size for path in staging.iterdir())
        if size > MAX_BUNDLE_BYTES:
            raise BundleTooLarge(f"{size} bytes compressed, the limit is {MAX_BUNDLE_BYTES}")
        meta = {
            "id": repo.id,
            "name": repo.name,
            "url": repo.url,
            "license_spdx": license_spdx,
            "sha": commit.sha,
            "snapshot_date": commit.date(),
            "file_count": len(kept),
            "bytes": size,
        }
        (staging / "meta.json").write_bytes(_json(meta))

        bundle = bundles / repo.id
        _replace(bundle, staging, aside=Path(scratch) / "previous")
    return bundle


def _replace(bundle: Path, staging: Path, aside: Path) -> None:
    """Move `staging` to `bundle`. The earlier Bundle is moved, not deleted, until that works."""
    if bundle.exists():
        bundle.rename(aside)
    try:
        staging.rename(bundle)
    except BaseException:
        if aside.exists():
            aside.rename(bundle)
        raise


def _license(files: list[tuple[str, bytes]]) -> tuple[bytes, str]:
    """The upstream license file at the root of the repo, and its SPDX id."""
    found = [
        (path, data)
        for path, data in files
        if LICENSE_NAME.fullmatch(path) and not path.lower().endswith(CODE_SUFFIXES)
    ]
    if len(found) != 1:
        names = ", ".join(path for path, _ in found) or "none"
        raise LicenseNotAllowed(f"expected one license file at the repo root, found: {names}")
    path, data = found[0]
    text = _as_text(data)
    if text is None:
        raise LicenseNotAllowed(f"{path} is not text")
    return data, identify(text)


def _as_text(data: bytes) -> str | None:
    """The file as text, or None when it is binary and so not a source file."""
    if b"\0" in data:
        return None
    try:
        return data.decode()
    except UnicodeDecodeError:
        return None


def _write_files(folder: Path, kept: list[tuple[str, bytes, str]]) -> None:
    packs: list[dict[str, str]] = [{}]
    pack_bytes = 0
    tree = []
    for path, data, text in kept:
        if packs[-1] and pack_bytes + len(data) > PACK_TARGET_BYTES:
            packs.append({})
            pack_bytes = 0
        packs[-1][path] = text
        pack_bytes += len(data)
        tree.append({"path": path, "size": len(data), "pack": _pack_name(len(packs) - 1)})
    for number, pack in enumerate(packs):
        (folder / _pack_name(number)).write_bytes(gzip.compress(_json(pack), mtime=0))
    (folder / "tree.json").write_bytes(_json({"files": tree}))


def _pack_name(number: int) -> str:
    return f"files-{number:03d}.json.gz"


def _json(value: object) -> bytes:
    return json.dumps(value, ensure_ascii=False, separators=(",", ":")).encode()
