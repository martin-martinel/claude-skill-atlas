# claude-skill-atlas

This repo installs a set of Claude Code skills and the Skill Atlas overview page.

- To install for the user, follow `INSTALL.md` step by step. Ask before installing; never enter API keys,
  passwords or payment details for them (see `SETUP.md`).
- `skills.json` is the source of truth (repos, pinned commits, skill paths). `install.py` reads it.
- Bundled skills live in `bundled/`; keep them free of personal paths, client names and secrets.
