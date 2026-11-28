# Tools, apps and accounts

The skills are instructions; many of them drive real tools. Install what you need for the work you plan to do.
Everything below is for macOS. Claude can run most of these commands for you: say "set up ffmpeg and Node from
SETUP.md". Anything that needs your password, a payment or an API key is yours to enter.

Quick check of what you already have:

```bash
for t in git python3 node npm ffmpeg yt-dlp uvx wan; do printf '%-8s ' $t; command -v $t || echo MISSING; done
```

## 1. Basics (almost every skill)

| Tool | Needed by | Install |
|---|---|---|
| Xcode command line tools (git, compilers) | the installer, everything | `xcode-select --install` |
| Homebrew | the commands below | see [brew.sh](https://brew.sh) |
| ffmpeg | every video skill, Skill Atlas previews | `brew install ffmpeg` |
| Python 3.12 + pipx | scripts in many skills, yt-dlp | `brew install python@3.12 pipx && pipx ensurepath` |
| Node.js 22 or newer | HyperFrames (needs 22+), Remotion, motion-libs, cinecode, kinetic-reel, painted-animation | `brew install node@22` (or [nvm](https://github.com/nvm-sh/nvm)) |
| uv (runs MCP servers) | Blender and ElevenLabs MCP below | `brew install uv` |
| Google Chrome | headless rendering of HTML-based videos | `brew install --cask google-chrome` |

Low on disk space? Keep the cloned repos and your projects on an external drive:
`python3 install.py --src-dir /Volumes/<YourDrive>/claude-skills-src`.

## 2. Blender (3D skills: blender-*, blender-studio, anatomy-reveal 3D work)

1. Install Blender 5.x for Apple Silicon from [blender.org/download](https://www.blender.org/download/)
   (or `brew install --cask blender`). It lands at `/Applications/Blender.app`; the binary is
   `/Applications/Blender.app/Contents/MacOS/Blender` and is not on PATH. That is fine, the skills call it there.
2. Headless renders (no window) work right away.
3. Optional, to let Claude drive a live Blender window: install the Blender MCP add-on and server from
   [ahujasid/blender-mcp](https://github.com/ahujasid/blender-mcp). In short: download its `addon.py`, then in
   Blender go to **Edit → Preferences → Add-ons → Install from Disk**, enable it, open the sidebar (N) →
   **BlenderMCP → Connect**. Then register the server with Claude Code:
   ```bash
   claude mcp add blender -- uvx blender-mcp
   ```
   Keep Blender in front while Claude works in it; commands stall when it is in the background.

## 3. Wan (AI images and video: trendjack-animator on the Wan engine, wan-cli, stickman Model Engine)

1. Make an account at [wan.video](https://wan.video) and buy or claim points. Every generation costs points;
   the skills show the cost and ask before spending.
2. Install the CLI. Its install step also adds the `wan-cli` skill to Claude Code:
   ```bash
   npm install -g @wan-ai/cli
   ```
3. Sign in (you'll paste an access key from your wan.video account; Claude never types it for you):
   ```bash
   wan login
   ```
4. Check it works: `wan credits`.
5. In trendjack-animator, set the engine per ad (`models.engine` = `wan`), or tell Claude "use Wan for this ad".

## 4. ElevenLabs (voiceovers: trendjack-animator, explainers, launch videos)

1. Make an account at [elevenlabs.io](https://elevenlabs.io) and create an API key
   (profile menu → **API keys**). Voice generation uses your character credits.
2. For the skills' scripts, save the key in a file only you can read:
   ```bash
   mkdir -p ~/.config/elevenlabs && printf 'ELEVENLABS_API_KEY=%s\n' 'PASTE_KEY_HERE' > ~/.config/elevenlabs/.env && chmod 600 ~/.config/elevenlabs/.env
   ```
   (trendjack-animator reads `ELEVENLABS_API_KEY` from the environment or from that file.)
3. Optional, to let Claude use ElevenLabs tools directly (voices, sound effects, music):
   ```bash
   claude mcp add elevenlabs --env ELEVENLABS_API_KEY=PASTE_KEY_HERE -- uvx elevenlabs-mcp
   ```
   Run it in your own terminal; the key ends up in Claude Code's config and your shell history, so keep both private.

Never paste API keys into a chat with Claude; put them in the file or the command yourself.

## 5. Other accounts some skills use

| Service | Used by | Notes |
|---|---|---|
| [Starpop](https://starpop.ai/) | trendjack-animator (its default picture engine) | Paid credits. Not needed if you use Wan instead. |
| [Suno](https://suno.com) | song ads in trendjack-animator | Made in the browser; you download the song into the ad folder. |
| HeyGen / HyperFrames Pro | reverse-any-video | Needs a HyperFrames Pro sign-in. The other HyperFrames skills are free. |
| Remotion | all remotion-* skills | Free for individuals and small teams; larger companies need a license. Ask the `remotion-license` skill. |

## 6. Per-skill helpers

| Skill | One-time setup |
|---|---|
| ad-fetch | `pipx install yt-dlp` (update with `pipx upgrade yt-dlp` if Meta or Instagram downloads break). Downloads go to `~/ad-references`, or set `AD_REFERENCES_DIR`. |
| rea-video | The skill installs its own `rea-video` command on first use. A vision-model key is optional and gives richer shot reads; see [its README](https://github.com/JuneYaooo/rea-video). |
| trendjack-animator | A shared Python for word timings: `python3.12 -m venv ~/.venvs/agentchad && ~/.venvs/agentchad/bin/pip install numpy scipy soundfile pillow faster-whisper 'av<19' yt-dlp`. The skill walks you through its folders on first run. |
| motion-libs | `npm install` in `~/.claude/skills/motion-libs/scripts` (the installer does this unless you pass `--no-npm`). |
| hyperframes, hyperframes-cli | Node 22+. The skill runs its CLI with `npx`. |
| Skill Atlas | ffmpeg (for gallery previews). Nothing else. |

## 7. Costs at a glance

Free: everything built in code (Remotion, HyperFrames, GSAP, kinetic-reel, launch-video, animated-chart,
milestone-reveal, painted-animation, Blender renders, Skill Atlas, ad-fetch, rea-video without a vision key).
Paid per use: Wan points, Starpop credits, ElevenLabs characters, Suno, HyperFrames Pro. Skills that spend money
say so on their card in the Skill Atlas ("Uses paid credits") and ask before each paid step.
