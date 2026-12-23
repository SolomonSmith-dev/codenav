---
status: proposed
---

# The container image carries the Snapshots, so it runs without a clone

The first Docker setup served the app from the image and mounted Bundles from a local `data/` folder, which only works on a machine that has cloned the repo and built them. We propose one self-contained image: the Bundles are copied into the web build, and CI publishes the image when a version tag is pushed. Someone else can then run CodeNav on a clean Linux host with only a Compose file. The cost: a re-pinned Snapshot needs a new image.

Awaiting owner confirmation.
