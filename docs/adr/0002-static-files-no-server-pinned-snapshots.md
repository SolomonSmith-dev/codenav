---
status: proposed
---

# Static files only: pinned Snapshots, no server, no accounts

Each Snapshot is pinned to one commit and served as static files, and History stays in the player's browser. Tasks never drift, there are no calls to the GitHub API at play time, and no player data is held anywhere else. The cost: a re-pin means every Task for that Snapshot must be verified again, and History is lost if site data is cleared, which export and import cover. Version 1 therefore has no accounts, leaderboard or sync.
