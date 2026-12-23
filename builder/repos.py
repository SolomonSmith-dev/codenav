"""The upstream repos that CodeNav takes Snapshots of."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Repo:
    id: str
    name: str
    url: str


REPOS = {
    repo.id: repo
    for repo in (
        Repo("flask", "Flask", "https://github.com/pallets/flask"),
        Repo("httpx", "HTTPX", "https://github.com/encode/httpx"),
    )
}
