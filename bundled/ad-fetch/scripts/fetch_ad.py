#!/usr/bin/env python3
"""Download a reference ad (Meta Ad Library, Instagram Reel/post, Facebook video, TikTok, YouTube Shorts)
to an ad-references folder so rea-video can break it down.
Folder: $AD_REFERENCES_DIR if set, else ~/ad-references.

Usage: fetch_ad.py <url> [--out DIR] [--cookies-from-browser chrome]
Prints one line per saved file:  SAVED <path>  (WxH, seconds)
"""
import argparse, datetime, json, os, re, shutil, subprocess, sys, urllib.parse

YTDLP = shutil.which('yt-dlp') or os.path.expanduser('~/.local/bin/yt-dlp')
DEFAULT_OUT = os.environ.get('AD_REFERENCES_DIR') or os.path.expanduser('~/ad-references')


def canonical(url):
    """Return (clean_url, platform, short_id)."""
    u = urllib.parse.urlparse(url.strip())
    host = u.netloc.lower()
    q = urllib.parse.parse_qs(u.query)
    if 'facebook.com' in host and u.path.startswith('/ads/library'):
        ad_id = (q.get('id') or [''])[0]
        if not ad_id:
            sys.exit('This Ad Library link has no ad id. Open the ad, click "See ad details" and copy that link '
                     '(it ends in ?id=<number>).')
        return f'https://www.facebook.com/ads/library/?id={ad_id}', 'metaad', ad_id
    if 'instagram.com' in host:
        m = re.search(r'/(reel|reels|p|tv)/([A-Za-z0-9_-]+)', u.path)
        if m:
            return f'https://www.instagram.com/{"reel" if m.group(1) == "reels" else m.group(1)}/{m.group(2)}/', 'instagram', m.group(2)
    if 'facebook.com' in host or 'fb.watch' in host:
        return url.strip(), 'facebook', ''
    if 'tiktok.com' in host:
        return url.strip(), 'tiktok', ''
    if 'youtube.com' in host or 'youtu.be' in host:
        return url.strip(), 'youtube', ''
    return url.strip(), 'web', ''


def probe(path):
    out = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries',
                          'stream=width,height:format=duration', '-of', 'json', path],
                         capture_output=True, text=True).stdout
    try:
        d = json.loads(out)
        s = d['streams'][0]
        return f"{s['width']}x{s['height']}, {float(d['format']['duration']):.1f} s"
    except Exception:
        return 'unknown size'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('url')
    ap.add_argument('--out', default=DEFAULT_OUT)
    ap.add_argument('--cookies-from-browser', dest='cookies', default=None,
                    help='only with the user\'s OK, for private or login-only posts')
    a = ap.parse_args()

    if not os.path.isdir(os.path.dirname(a.out.rstrip('/')) or '/'):
        sys.exit(f'{a.out} is not reachable. If it is on an external drive, plug it in.')
    os.makedirs(a.out, exist_ok=True)
    url, platform, short = canonical(a.url)
    stamp = datetime.date.today().isoformat()
    tmpl = os.path.join(a.out, f'{stamp}_{platform}_' + '%(id)s%(playlist_index& -{} |)s.%(ext)s')

    # Meta serves "sd" and "hd" progressive files with unknown codecs, so ask for hd by name first.
    cmd = [YTDLP, '--no-warnings', '--no-progress', '-f', 'hd/bv*+ba/b', '--merge-output-format', 'mp4',
           '--write-info-json', '--no-write-playlist-metafiles', '-o', tmpl,
           '--print', 'after_move:filepath', url]
    if a.cookies:
        cmd[1:1] = ['--cookies-from-browser', a.cookies]
    r = subprocess.run(cmd, capture_output=True, text=True)
    files = [l.strip() for l in r.stdout.splitlines() if l.strip().endswith(('.mp4', '.mov', '.webm', '.mkv'))]
    if r.returncode != 0 or not files:
        err = (r.stderr or r.stdout).strip().splitlines()[-3:]
        hint = ''
        if any(k in ' '.join(err).lower() for k in ('login', 'cookies', 'private', 'not available', 'rate')):
            hint = ('\nThis post probably needs a signed-in session. With the user\'s OK, retry with '
                    '--cookies-from-browser chrome (reads their Instagram/Facebook login from Chrome).')
        sys.exit('Download failed:\n' + '\n'.join(err) + hint)
    for f in files:
        info = os.path.splitext(f)[0] + '.info.json'
        meta = {}
        if os.path.exists(info):
            try:
                j = json.load(open(info))
                meta = {k: j.get(k) for k in ('title', 'uploader', 'channel', 'webpage_url', 'timestamp')}
            except Exception:
                pass
            # keep a small provenance file instead of yt-dlp's large info dump
            json.dump({**meta, 'source_url': a.url, 'fetched': stamp}, open(os.path.splitext(f)[0] + '.source.json', 'w'),
                      indent=1, ensure_ascii=False)
            os.remove(info)
        who = meta.get('uploader') or meta.get('channel') or ''
        print(f'SAVED {f}  ({probe(f)}){"  · " + who if who else ""}')


if __name__ == '__main__':
    main()
