---
status: proposed
---

# The public site is static assets on Cloudflare Workers, not Cloudflare Pages

The first design chose Cloudflare Pages at `codenav.solomonsmith.dev`. We propose Cloudflare Workers static assets at the same address, built through the Git integration, with no Worker script. Cloudflare recommends Workers for new static sites. The site stays plain static files, so moving to another static host remains cheap apart from the response header and routing config.

Awaiting owner confirmation: this changes an earlier choice.
