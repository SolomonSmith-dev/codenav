"""A Bundle over 15 MB compressed, or over 3,000 files, fails the build."""

import base64
import random

from .conftest import BSD_3_CLAUSE, Build, Upstream


def numbered_files(count: int) -> dict[str, str]:
    return {f"src/m{n}.py": "" for n in range(count)}


def incompressible_text(size: int) -> str:
    """Base64 of seeded random bytes: gzip can only shrink it to about three quarters."""
    return base64.b64encode(random.Random(0).randbytes(size * 3 // 4)).decode()


def test_3000_files_are_allowed(upstream: Upstream, build: Build) -> None:
    sha = upstream.commit(numbered_files(2999) | {"LICENSE": BSD_3_CLAUSE})

    result = build.snapshot(sha)

    assert result.exit_code == 0, result.output
    assert build.meta()["file_count"] == 3000


def test_3001_files_fail_the_build(upstream: Upstream, build: Build) -> None:
    sha = upstream.commit(numbered_files(3000) | {"LICENSE": BSD_3_CLAUSE})

    result = build.snapshot(sha)

    assert result.exit_code == 1
    assert "TooManyFiles" in result.output
    assert "3001" in result.output
    assert not build.bundle().exists()


def test_a_bundle_over_15_mb_compressed_fails_the_build(upstream: Upstream, build: Build) -> None:
    sha = upstream.commit({"LICENSE": BSD_3_CLAUSE, "big.txt": incompressible_text(21_000_000)})

    result = build.snapshot(sha)

    assert result.exit_code == 1
    assert "BundleTooLarge" in result.output
    assert not build.bundle().exists()


def test_the_size_limit_counts_compressed_bytes(upstream: Upstream, build: Build) -> None:
    sha = upstream.commit({"LICENSE": BSD_3_CLAUSE, "big.txt": "a line\n" * 3_000_000})

    result = build.snapshot(sha)

    assert result.exit_code == 0, result.output


def test_a_failed_build_keeps_the_earlier_bundle(upstream: Upstream, build: Build) -> None:
    good = upstream.commit({"LICENSE": BSD_3_CLAUSE})
    assert build.snapshot(good).exit_code == 0
    bad = upstream.commit(numbered_files(3000))

    result = build.snapshot(bad)

    assert result.exit_code == 1
    assert build.meta()["sha"] == good
    assert [path.name for path in (build.data_dir / "bundles").iterdir()] == ["flask"]
