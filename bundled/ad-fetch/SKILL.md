---
name: ad-fetch
description: Download a reference video ad from a link so it can be broken down or remade - Meta Ad Library ads (facebook.com/ads/library/?id=...), Instagram Reels and posts, Facebook videos and reels, TikTok and YouTube Shorts. Saves an MP4 to your ad-references folder, then hands it to rea-video. Use whenever the user pastes one of these links and asks how the ad was made, to reverse engineer, analyze, remake or copy its style, or just to save it.
---

# Ad fetch

Turns a pasted ad link into a local MP4 that `rea-video` (and `reference-to-motion`, `reverse-any-video`) can read.

## Steps

1. Run:
   ```bash
   python3 ~/.claude/skills/ad-fetch/scripts/fetch_ad.py "<url>"
   ```
   Each saved file prints as `SAVED <path> (WxH, seconds) · <advertiser>`. Files land in
   `~/ad-references/` (or `$AD_REFERENCES_DIR` if set) as `<date>_<platform>_<id>.mp4`, with a small `.source.json`
   next to each (advertiser, original link, date) so the reference stays traceable.
   An Ad Library ad with several videos saves each one, numbered.
2. If it says the folder isn't reachable, ask the user to plug in the drive it lives on.
3. If an Ad Library link has no `id=`, ask the user to open the ad, click **See ad details** and copy that link.
4. If the download fails because the post needs a login (private account, age-gated, some Facebook videos),
   ask the user before retrying with `--cookies-from-browser chrome`. That reads their signed-in
   Instagram/Facebook session from Chrome on this Mac; never do it without a yes in this conversation.
5. Tell the user what was saved (size, length, advertiser), then continue with what they asked for:
   - "how was it made / reverse engineer / remake" → load the `rea-video` skill on the saved file
     (reply in English: `--lang en`).
   - "use its moves for my brand" → `reference-to-motion`.

## Notes

- Downloader: yt-dlp, installed with pipx at `~/.local/bin/yt-dlp`. If Meta or Instagram downloads
  start failing, update it first: `pipx upgrade yt-dlp`.
- Meta Ad Library serves at most 720p; that is the original quality available there, not a fault.
- Reference ads are for study and internal remakes; don't republish someone else's ad.
