---
status: proposed
---

# No go-to-definition and no language server

A reader would expect a code viewer to jump to definitions. CodeNav does not, because finding the code without that shortcut is the skill being practiced. Players get a file tree and text search. This also sets the size of Snapshot we can use: it must stay small enough to search in the browser, which is why Version 1 uses Flask, httpx and FastAPI and not a repo the size of the Linux kernel.
