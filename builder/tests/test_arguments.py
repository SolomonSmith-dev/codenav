"""Bad input ends with a named error, not a traceback."""

import pytest

from .conftest import BSD_3_CLAUSE, Build, Upstream, git


@pytest.mark.parametrize("sha", ["main", "abc1234", "--upload-pack=x", "z" * 40])
def test_the_commit_must_be_a_full_sha(upstream: Upstream, build: Build, sha: str) -> None:
    upstream.commit({"LICENSE": BSD_3_CLAUSE})

    result = build.snapshot(sha)

    assert result.exit_code == 2
    assert "40" in result.output
    assert not build.data_dir.exists()


def test_a_commit_that_the_source_lacks_fails(upstream: Upstream, build: Build) -> None:
    upstream.commit({"LICENSE": BSD_3_CLAUSE})

    result = build.snapshot("0" * 40)

    assert result.exit_code == 1
    assert "FetchFailed" in result.output
    assert not build.bundle().exists()


def test_a_sha_that_is_not_a_commit_fails(upstream: Upstream, build: Build) -> None:
    upstream.commit({"LICENSE": BSD_3_CLAUSE})
    tree_sha = git(upstream.path, "rev-parse", "HEAD^{tree}")

    result = build.snapshot(tree_sha)

    assert result.exit_code == 1
    assert "FetchFailed" in result.output
    assert not build.bundle().exists()


def test_an_unknown_repo_id_names_the_known_ones(upstream: Upstream, build: Build) -> None:
    sha = upstream.commit({"LICENSE": BSD_3_CLAUSE})

    result = build.snapshot(sha, repo="django")

    assert result.exit_code == 2
    assert "flask" in result.output
    assert "httpx" in result.output
