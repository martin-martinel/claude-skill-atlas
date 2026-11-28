---
name: skill-atlas
description: Build or refresh the Skill Atlas, a visual catalog of every custom skill in ~/.claude/skills (pick-by-job guide, getting-started timelines, style gallery, search) published as a claude.ai artifact. Use when the user says "/skill-atlas", "build / refresh / update the skill atlas", "update my skills overview", "which skill should I use" after installing skills, asks for a visual list of their installed skills, or asks to add a video or image they made to the atlas gallery.
---

# Skill Atlas

One HTML page, published as a claude.ai artifact, that shows every skill in `~/.claude/skills`.

Files (all in this skill folder):
- `config.json` holds `atlas_url` (empty until the first publish), `src_dir` (where source repos are cloned),
  `home_repo` (the claude-skill-atlas repo URL). Created by the installer; if missing, copy `config.example.json`.
- `scripts/atlas.py` scans `~/.claude/skills`, merges summaries, makes previews, writes `skill-atlas.html`.
- `scripts/curated.py` holds the hand-written entry for each skill:
  `"name": (category, tagline, example_ask, flags)`.
  Categories: `ads, motion, analyze, engine, 3d, brand, web, docs, dev`.
  Flags (space-separated): `star` = start here in its category, `paid` = spends credits, `zh` = docs in Chinese.
- `scripts/my_previews.py` (optional, the user's own) lists samples from their own projects. Copy
  `my_previews.example.py` to start it. It is never overwritten by updates.
- `scripts/template.html` is the page; `JOBS` is the "Pick by job" list, `JOURNEYS` the getting-started timelines.

## Build or refresh

1. Run `python3 ~/.claude/skills/skill-atlas/scripts/atlas.py`.
   If it prints **NOT LOADED**, the source repos folder is missing (often an unplugged external drive): tell the
   user and stop, since publishing now would drop those skills.
2. For each name under **NEEDS SUMMARY**, read its `SKILL.md` (frontmatter plus the first screen), then add an entry
   to `curated.py`: a plain-English tagline under ~25 words, one realistic example ask, the right category and flags.
   If a new skill is clearly the best pick for a job, add or update a row in `JOBS`.
3. Names under **CURATED BUT NOT INSTALLED** are skills this catalog knows but the user doesn't have; leave
   them unless the user uninstalled them on purpose.
4. Run the script again and confirm `NEEDS SUMMARY: none`.
5. Publish `~/.claude/skills/skill-atlas/skill-atlas.html` with the Artifact tool, plus every path printed under
   **PREVIEW FILES** in `files` (key = that path, source = `~/.claude/skills/skill-atlas/<path>`).
   - `atlas_url` empty (first run): publish a new artifact with `icon: "map"` and a one-line description, then save
     the returned URL into `config.json` as `atlas_url`.
   - `atlas_url` set: read the live artifact first (`Artifact` action `read` with that URL), then publish with
     `url` set to it. Omit `icon`.
6. Tell the user in two or three lines what changed and give the link.

## Add a sample to the gallery

When the user asks to add something they made (a video or image) to the atlas:
1. Find the file and which skill made it. For a video, pick a strong poster moment (`t`) and a 3 to 8 second loop
   (`start`, `dur`); make a quick contact sheet with ffmpeg and look at it if unsure.
2. Add `dict(src=..., t=..., start=..., dur=..., label=...)` under that skill in `scripts/my_previews.py`
   (create it from the example). Images use `(path, caption)` or `dict(src=image, label=...)`.
3. Ask before adding client or private work if the user shares the atlas link with others.
4. Rebuild and publish as above.

Needs `ffmpeg` and `ffprobe` on PATH for previews.
