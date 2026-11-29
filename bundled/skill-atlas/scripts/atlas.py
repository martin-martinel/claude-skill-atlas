#!/usr/bin/env python3
"""Rebuild Skill Atlas: scan ~/.claude/skills, merge curated summaries, write skill-atlas.html.

Usage: python3 atlas.py            -> writes ../skill-atlas.html, prints skills that still need a summary
"""
import os, re, json, datetime, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from curated import C  # name -> (category, tagline, example ask, flags)
try:
    from curated import PREVIEWS
except ImportError:
    PREVIEWS = {}
try:
    from my_previews import MY_PREVIEWS  # your own samples; optional, never shipped
except ImportError:
    MY_PREVIEWS = {}
try:
    from curated import REPO_OVERRIDES  # name -> repo URL, for skills copied in without .git
except ImportError:
    REPO_OVERRIDES = {}
import subprocess, shutil


def git(path, *args):
    try:
        return subprocess.run(['git', '-C', path, *args], capture_output=True, text=True, timeout=10).stdout.strip()
    except Exception:
        return ''


def repo_info(skill_dir):
    """Return (repo_url, folder_url) for the GitHub repo a skill was cloned from."""
    real = os.path.realpath(skill_dir)
    top = git(real, 'rev-parse', '--show-toplevel')
    if not top:
        return '', ''
    url = git(top, 'remote', 'get-url', 'origin')
    m = re.match(r'(?:https://|git@)github\.com[/:]([^/]+/[^/]+?)(?:\.git)?/?$', url)
    if not m:
        return '', ''
    repo = 'https://github.com/' + m.group(1)
    rel = os.path.relpath(real, top)
    branch = git(top, 'rev-parse', '--abbrev-ref', 'HEAD') or 'main'
    folder = f'{repo}/tree/{branch}/{rel}' if rel != '.' else ''
    return repo, folder


CONFIG_PATH = os.path.join(os.path.dirname(HERE), 'config.json')
try:
    CONFIG = json.load(open(CONFIG_PATH))
except Exception:
    CONFIG = {}
ROOT = os.path.expanduser(CONFIG.get('skills_dir') or '~/.claude/skills')
SRC_DIR = os.path.realpath(os.path.expanduser(CONFIG.get('src_dir') or '~/claude-skills-src'))
HOME_REPO = (CONFIG.get('home_repo') or '').rstrip('/')
HOME_BRANCH = CONFIG.get('home_branch') or 'main'


def resolve(path):
    return os.path.expanduser(path.replace('{src}', SRC_DIR).replace('{skills}', ROOT))
OUT = os.path.join(os.path.dirname(HERE), 'skill-atlas.html')


def frontmatter_desc(text):
    m = re.match(r'---\s*\n(.*?)\n---', text, re.S)
    fm = m.group(1) if m else ''
    dm = re.search(r'^description:\s*(.*?)(?=^\w[\w-]*:|\Z)', fm, re.S | re.M)
    desc = ''
    if dm:
        desc = dm.group(1).strip()
        if desc.startswith(('|', '>')):
            desc = desc.split('\n', 1)[-1] if desc[:3] in ('|-', '>-') or desc in ('|', '>') else desc[1:]
        desc = re.sub(r'\s+', ' ', desc).strip(' "\'-')
    if not desc:
        body = text[m.end():] if m else text
        for line in body.splitlines():
            s = line.strip()
            if s and not s.startswith(('#', '```', '<', '---', '|', '!')):
                desc = s
                break
    return desc


skills, unsorted, missing_drive = [], [], []
for d in sorted(os.listdir(ROOT)):
    p = os.path.join(ROOT, d)
    f = os.path.join(p, 'SKILL.md')
    link = os.readlink(p) if os.path.islink(p) else ''
    if not os.path.exists(f):
        if link:
            missing_drive.append(d)
        continue
    text = open(f, errors='ignore').read()
    src = 'local'
    real = os.path.realpath(p)
    if real.startswith(SRC_DIR + os.sep):
        src = os.path.relpath(real, SRC_DIR).split(os.sep)[0]
    elif os.path.exists(os.path.join(p, '.bundled')):
        src = 'bundled'
    elif link:
        src = os.path.basename(link.split('/skills/')[0]) or 'linked'
    date = datetime.date.fromtimestamp(os.stat(f).st_mtime).isoformat()
    if d in C:
        cat, tag, ask, flags = C[d]
    else:
        raw = frontmatter_desc(text)
        cat, tag, ask, flags = 'unsorted', (raw[:220] + '…') if len(raw) > 220 else raw, '', ''
        unsorted.append(d)
    repo, folder = repo_info(p)
    if not repo and d in REPO_OVERRIDES:
        repo = REPO_OVERRIDES[d]
    if not repo and src == 'bundled' and HOME_REPO:
        repo, folder = HOME_REPO, f'{HOME_REPO}/tree/{HOME_BRANCH}/bundled/{d}'
    skills.append(dict(n=d, c=cat, t=tag, a=ask, f=flags.split(), d=date, src=src, p=link or p, r=repo, rf=folder))

# --- style previews: small poster JPG + muted looping MP4 per sample, cached in previews/
PREV_DIR = os.path.join(os.path.dirname(HERE), 'previews')
os.makedirs(PREV_DIR, exist_ok=True)
IMG_EXT = ('.jpg', '.jpeg', '.png', '.webp')
SCALE = "scale='if(gt(iw,ih),640,-2)':'if(gt(iw,ih),-2,640)'"
preview_files, preview_missing = [], []


def ff(*args):
    return subprocess.run(['ffmpeg', '-v', 'error', '-y', *args], capture_output=True, text=True).returncode == 0


def aspect(path):
    try:
        w, h = (int(x) for x in subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries',
                'stream=width,height', '-of', 'csv=p=0', path], capture_output=True, text=True).stdout.strip().split(',')[:2])
        return round(w / h, 3)
    except Exception:
        return 1.778


def make_preview(skill, i, s):
    if isinstance(s, (tuple, list)):  # (image path, caption): copy full size, e.g. a repo's style sheet
        src, label = resolve(s[0]), s[1]
        if not os.path.exists(src):
            preview_missing.append(f'{skill}: {src}')
            return None
        rel = f'previews/{skill}-{os.path.basename(src)}'
        if rel in preview_files:  # several samples share a file name (e.g. examples/*/brag.jpg)
            rel = f'previews/{skill}-{i}-{os.path.basename(src)}'
        shutil.copyfile(src, os.path.join(os.path.dirname(HERE), rel))
        preview_files.append(rel)
        return dict(img=rel, label=label, full=True, ar=aspect(os.path.join(os.path.dirname(HERE), rel)))
    src = resolve(s['src'])
    if not os.path.exists(src):
        preview_missing.append(f'{skill}: {src}')
        return None
    base = f'{skill}-{i}'
    poster, clip = f'previews/{base}.jpg', f'previews/{base}.mp4'
    pp, cp = os.path.join(PREV_DIR, base + '.jpg'), os.path.join(PREV_DIR, base + '.mp4')
    stale = lambda p: not os.path.exists(p) or os.path.getmtime(p) < os.path.getmtime(src)
    is_img = src.lower().endswith(IMG_EXT)
    if stale(pp):
        if is_img:
            ff('-i', src, '-vf', SCALE, '-q:v', '4', pp)
        else:
            ff('-ss', str(s.get('t', 0)), '-i', src, '-frames:v', '1', '-vf', SCALE, '-q:v', '4', pp)
    out = dict(img=poster, label=s.get('label', ''))
    if not is_img:
        if stale(cp):
            ff('-ss', str(s.get('start', 0)), '-t', str(s.get('dur', 4)), '-i', src, '-an', '-vf', SCALE + ',fps=24',
               '-c:v', 'libx264', '-preset', 'slow', '-crf', '30', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', cp)
        if os.path.exists(cp):
            out['vid'] = clip
            preview_files.append(clip)
    if not os.path.exists(pp):
        preview_missing.append(f'{skill}: ffmpeg failed on {src}')
        return None
    preview_files.append(poster)
    out['ar'] = aspect(pp)
    return out


for s in skills:
    samples = list(MY_PREVIEWS.get(s['n'], [])) + list(PREVIEWS.get(s['n'], []))
    s['pv'] = [x for x in (make_preview(s['n'], i, p) for i, p in enumerate(samples)) if x]

tpl = open(os.path.join(HERE, 'template.html')).read()
snap = datetime.date.today().strftime('%-d %b %Y')
html = tpl.replace('/*DATA*/[]', json.dumps(skills, ensure_ascii=False)).replace('{{SRC_DIR}}', SRC_DIR.replace(os.path.expanduser('~'), '~')).replace('{{HOME_REPO}}', HOME_REPO).replace('{{SNAPSHOT}}', snap)
open(OUT, 'w').write(html)

print(f'Wrote {OUT}')
print(f'{len(skills)} skills ({sum(s["src"] not in ("local", "bundled") for s in skills)} linked from source repos in {SRC_DIR})')
gone = sorted(set(C) - {s["n"] for s in skills} - set(missing_drive))
if missing_drive:
    print('NOT LOADED (link target missing; is the drive with the source repos plugged in?):', ', '.join(missing_drive))
norepo = [s['n'] for s in skills if not s['r']]
print('NO REPO (custom or copied in):', ', '.join(norepo) or 'none')
print('PREVIEW FILES:', ' '.join(preview_files) or 'none')
if preview_missing:
    print('PREVIEW SOURCES MISSING:', '; '.join(preview_missing))
print('NEEDS SUMMARY:', ', '.join(unsorted) if unsorted else 'none')
if gone:
    print('CURATED BUT NOT INSTALLED (fine to keep; delete only if the user removed them for good):', ', '.join(gone))
