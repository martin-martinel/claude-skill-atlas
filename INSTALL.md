# Install guide (for Claude Code)

Claude: follow these steps when the user asks you to install this repo, for example
"Install the skills from https://github.com/martin-martinel/claude-skill-atlas". Keep the user informed in short lines.

## 1. Get the repo

If you are not already inside a clone of it:

```bash
git clone https://github.com/martin-martinel/claude-skill-atlas ~/claude-skill-atlas
cd ~/claude-skill-atlas
```

## 2. Agree on the plan before installing

1. Run `python3 install.py --list` and summarise it for the user: 117 skills (111 from 30 GitHub repos, 5 bundled, plus wan-cli via npm),
   grouped roughly as AI ads and story videos, code-made motion graphics, video analysis, video engines
   (HyperFrames, Remotion, GSAP), 3D and Blender, brand and design, web and UI, docs and decks, dev tools.
   Mention which ones are already installed.
2. Ask the user (one message, with defaults):
   - **Everything, or only some groups?** Default: everything. Map their answer to `--only` / `--skip` skill names.
   - **Where to keep the cloned repos?** Default `~/claude-skills-src` (about 1 GB). If their disk is tight,
     suggest an external drive (`--src-dir /Volumes/<Drive>/claude-skills-src`).
   - **Replace skills they already have with the same name?** Default: no (leave theirs alone).
3. Run the same command with `--dry-run` first if they want to see every step.

## 3. Install

```bash
python3 install.py [--src-dir ...] [--only ...] [--skip ...] [--force]
```

- Repos are cloned at the commit this repo was tested with. `--latest` uses each repo's newest commit instead.
- Skills from repos are symlinked; the 5 bundled skills are copied.
- The `wan-cli` skill comes with the Wan CLI (`npm install -g @wan-ai/cli`); install it only if the user wants
  Wan (`--with-wan`, or see SETUP.md).
- Report the summary line, and any `!` lines (failed clones, moved skill folders).

## 4. Tools and accounts

Run the quick check at the top of `SETUP.md`, then tell the user what is missing **for the skills they chose**,
in plain words with the install command for each. Offer to run the free, no-password ones (Homebrew packages,
pipx, npm). Never type passwords, API keys or payment details; point the user to the exact SETUP.md section
(Blender, Wan, ElevenLabs) and let them do it.

## 5. Build their Skill Atlas

Tell the user to start a new Claude Code session (so the new skills load), then say `/skill-atlas`.
If skills already load in this session, run it now: load the `skill-atlas` skill and follow it. The first run
publishes a new private artifact for them and saves its link in
`~/.claude/skills/skill-atlas/config.json`; later runs update that same page.

The atlas starts without gallery samples. Each time they make something with a skill, they can say
"add this to the Skill Atlas gallery".

## 6. Updating later

```bash
cd ~/claude-skill-atlas && git pull && python3 install.py --update-bundled
```

Then `/skill-atlas` to refresh the page. `--update-bundled` refreshes the 5 bundled skills in place and keeps files the user added (`config.json`,
`scripts/my_previews.py`, previews). It does overwrite shipped files they edited, such as `curated.py`; if they
customised those, ask before updating.
