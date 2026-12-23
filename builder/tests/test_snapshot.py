from .conftest import BSD_3_CLAUSE, Build, Upstream

SOURCES = {
    "LICENSE.txt": BSD_3_CLAUSE,
    "src/app.py": "def dispatch_request():\n    return 'héllo'\n",
    "README.md": "# Fixture\n",
}


def test_snapshot_writes_tree_packs_and_metadata(upstream: Upstream, build: Build) -> None:
    sha = upstream.commit(SOURCES)

    result = build.snapshot(sha)

    assert result.exit_code == 0, result.output
    assert [entry["path"] for entry in build.tree()] == ["LICENSE.txt", "README.md", "src/app.py"]
    assert build.contents() == SOURCES
    meta = build.meta()
    assert meta["id"] == "flask"
    assert meta["name"] == "Flask"
    assert meta["url"] == "https://github.com/pallets/flask"
    assert meta["license_spdx"] == "BSD-3-Clause"
    assert meta["sha"] == sha
    assert meta["snapshot_date"] == "2024-03-05"
    assert meta["file_count"] == 3
    on_disk = [path for path in build.bundle().iterdir() if path.name != "meta.json"]
    assert meta["bytes"] == sum(path.stat().st_size for path in on_disk)


def test_upstream_license_is_inside_the_bundle(upstream: Upstream, build: Build) -> None:
    sha = upstream.commit(SOURCES)

    result = build.snapshot(sha)

    assert result.exit_code == 0, result.output
    assert (build.bundle() / "LICENSE").read_bytes() == BSD_3_CLAUSE.encode()


def test_only_text_source_files_are_kept(upstream: Upstream, build: Build) -> None:
    sha = upstream.commit(
        SOURCES
        | {
            "logo.png": b"\x89PNG\r\n\x1a\n\x00\x00",
            "latin1.txt": "café".encode("latin-1"),
            "nul.dat": b"text\x00text",
        },
        symlinks={"link.py": "src/app.py"},
    )

    result = build.snapshot(sha)

    assert result.exit_code == 0, result.output
    assert sorted(build.contents()) == ["LICENSE.txt", "README.md", "src/app.py"]
    assert build.meta()["file_count"] == 3


def test_large_repos_are_split_into_several_packs(upstream: Upstream, build: Build) -> None:
    big = {f"src/part{n}.py": f"# {n}\n" + "x = 1\n" * 100_000 for n in range(4)}
    sha = upstream.commit(SOURCES | big)

    result = build.snapshot(sha)

    assert result.exit_code == 0, result.output
    assert len(list(build.bundle().glob("files-*.json.gz"))) > 1
    assert build.contents() == SOURCES | big


def test_the_same_command_works_for_httpx(upstream: Upstream, build: Build) -> None:
    sha = upstream.commit(SOURCES)

    result = build.snapshot(sha, repo="httpx")

    assert result.exit_code == 0, result.output
    assert build.contents("httpx") == SOURCES
    assert build.meta("httpx")["name"] == "HTTPX"
    assert build.meta("httpx")["url"] == "https://github.com/encode/httpx"


def test_building_again_replaces_the_bundle(upstream: Upstream, build: Build) -> None:
    first = upstream.commit(SOURCES | {"src/old.py": "OLD = True\n"})
    assert build.snapshot(first).exit_code == 0
    (build.bundle() / "files-999.json.gz").write_bytes(b"stale")
    (upstream.path / "src" / "old.py").unlink()
    second = upstream.commit({})

    result = build.snapshot(second)

    assert result.exit_code == 0, result.output
    assert sorted(build.contents()) == sorted(SOURCES)
    assert build.meta()["sha"] == second
    assert not (build.bundle() / "files-999.json.gz").exists()
    assert [path.name for path in (build.data_dir / "bundles").iterdir()] == ["flask"]
