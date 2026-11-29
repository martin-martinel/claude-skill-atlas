# Claude Skill Atlas

A ready-made set of **116 Claude Code skills for marketers and content creators**: AI animated ads, code-made
motion graphics, video breakdowns, HyperFrames and Remotion, Blender 3D, brand and web design. It comes with the
**Skill Atlas**, a visual page that shows every skill, what it's for and where to start.

## Install (let Claude do it)

Open Claude Code and say:

> Install the skills from https://github.com/martin-martinel/claude-skill-atlas, following its INSTALL.md

Claude clones this repo, shows you the list, asks a few questions (everything or some groups, where to keep the
files), installs, checks which tools you're missing, and then builds your own Skill Atlas page.

Prefer to do it yourself:

```bash
git clone https://github.com/martin-martinel/claude-skill-atlas ~/claude-skill-atlas
cd ~/claude-skill-atlas
python3 install.py --list       # see what you'd get
python3 install.py              # install everything
```

Then start a new Claude Code session and type `/skill-atlas`.

## What's inside

- **`skills.json`**: the 29 GitHub repos the skills come from, each pinned to the commit it was tested with.
  Nothing is copied from those repos; the installer clones them so each skill keeps its own license and README.
- **`bundled/`**: 5 skills that have no other public home:
  - `skill-atlas` builds and refreshes the visual overview page.
  - `ad-fetch` turns a Meta Ad Library, Instagram Reel or Facebook video link into an MP4 for analysis.
  - `trendjack-animator` makes trending animated ad formats end to end (MIT, from the agentchad.io library).
  - `blender-studio` is a tested Blender playbook for Macs.
  - `motion-libs` has frame-exact recipes for physics, particles, generative visuals, charts and synth sound in video.
- **`install.py`**: clone, pin, link and copy, with `--list`, `--dry-run`, `--only`, `--skip`, `--latest`.
- **`SETUP.md`**: the apps and accounts some skills need (ffmpeg, Node, Blender, Wan, ElevenLabs, Suno and more),
  with install steps and costs.
- **`THIRD_PARTY.md`**: every source repo, its license and the tested commit.

## The Skill Atlas

After installing, `/skill-atlas` publishes a private page in your claude.ai account with:

- **Getting started**: four step-by-step routes (remake an ad you like, your first AI animated ad, a launch video
  without AI credits, a weekly content engine).
- **Style gallery**: your own output, added as you go ("add this to the Skill Atlas gallery").
- **Pick by job**: the best skill for 17 common jobs, with alternatives.
- **Every skill as a card**: plain-English summary, an example request, cost and language tags, its source repo,
  and sample images where the authors publish them. Search, filter and sort.

Install or remove skills later and run `/skill-atlas` again; it writes summaries for new skills and updates the
same page.

## A typical first hour

1. `brand-intake`: set up your brand once (colours, type, motion rules every motion skill reads).
2. Paste an ad you like: "How was this ad made? https://www.facebook.com/ads/library/?id=..." (`ad-fetch`
   downloads it, `rea-video` breaks it down shot by shot).
3. Build your version with the skill it points to (`trendjack-animator`, `kinetic-reel`, `directing-stickman-videos`, ...).
4. `reel-export` for clean 9:16 Reels and TikToks.

## Updating

```bash
cd ~/claude-skill-atlas && git pull && python3 install.py --update-bundled
```

## Credits

The skills belong to their authors; see [THIRD_PARTY.md](THIRD_PARTY.md). This repo's own files (installer,
docs, `skill-atlas`, `ad-fetch`, `blender-studio`, `motion-libs`) are MIT licensed.
