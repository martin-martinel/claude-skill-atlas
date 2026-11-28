#!/usr/bin/env python3
"""Install the claude-skill-atlas skill set into Claude Code.

Clones each source repo listed in skills.json (pinned to the tested commit), symlinks its skill folders into
~/.claude/skills, copies the bundled skills from this repo, and writes the Skill Atlas config.

  python3 install.py --list                 show what would be installed, and what is already there
  python3 install.py --dry-run              print every action without changing anything
  python3 install.py                        install everything
  python3 install.py --only hyperframes,rea-video     only these skills (comma list of skill names)
  python3 install.py --skip universal-modder           leave these out
  python3 install.py --latest               use each repo's newest commit instead of the tested one
  python3 install.py --src-dir /Volumes/MyDrive/claude-skills-src    keep the cloned repos somewhere else
  python3 install.py --copy                 copy skill folders instead of symlinking (survives deleting src-dir)
  python3 install.py --force                replace existing skills of the same name (old ones are moved aside)
  python3 install.py --update-bundled       after git pull: refresh the bundled skills, keeping your own files

Needs: git, python3. Optional: npm (motion-libs helpers, the wan CLI with --with-wan).
"""
import argparse, datetime, json, os, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
# Some source repos keep demo videos in Git LFS. Skills don't need them, and git-lfs is often missing, so skip LFS.
GIT = ['git', '-c', 'filter.lfs.smudge=', '-c', 'filter.lfs.process=', '-c', 'filter.lfs.required=false']
MANIFEST = json.load(open(os.path.join(HERE, 'skills.json')))


def run(cmd, cwd=None, dry=False, quiet=True):
    if dry:
        print('   $', ' '.join(cmd), f'(in {cwd})' if cwd else '')
        return True
    r = subprocess.run(cmd, cwd=cwd, capture_output=quiet, text=True)
    if r.returncode != 0 and quiet:
        print('   !', (r.stderr or r.stdout).strip().splitlines()[-1:] or ['failed'])
    return r.returncode == 0


def home_repo():
    url = subprocess.run(['git', '-C', HERE, 'remote', 'get-url', 'origin'], capture_output=True, text=True).stdout.strip()
    if url.startswith('git@github.com:'):
        url = 'https://github.com/' + url.split(':', 1)[1]
    return url.removesuffix('.git')


def wanted(name, a):
    if a.only and name not in a.only:
        return False
    return name not in a.skip


def place(target, source, a, link=True):
    """Put a skill at target. Returns a short status word."""
    if os.path.islink(target) or os.path.exists(target):
        if os.path.islink(target) and os.path.realpath(target) == os.path.realpath(source):
            return 'ok'
        if not a.force:
            return 'exists'
        aside = f'{target}.before-atlas-{datetime.date.today().isoformat()}'
        if a.dry_run:
            print(f'   would move {target} -> {aside}')
        else:
            shutil.move(target, aside)
    if a.dry_run:
        return 'would-' + ('link' if link else 'copy')
    if link:
        os.symlink(source, target)
    else:
        shutil.copytree(source, target, symlinks=True, ignore=shutil.ignore_patterns('.git', '__pycache__', '.DS_Store'))
    return 'linked' if link else 'copied'


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--skills-dir', default='~/.claude/skills')
    ap.add_argument('--src-dir', default='~/claude-skills-src')
    ap.add_argument('--list', action='store_true')
    ap.add_argument('--dry-run', action='store_true')
    ap.add_argument('--only', default='')
    ap.add_argument('--skip', default='')
    ap.add_argument('--latest', action='store_true')
    ap.add_argument('--copy', action='store_true')
    ap.add_argument('--force', action='store_true')
    ap.add_argument('--update-bundled', action='store_true',
                    help='refresh bundled skills installed earlier from this repo, keeping files you added '
                         '(config.json, my_previews.py, previews)')
    ap.add_argument('--no-npm', action='store_true', help='skip npm install for motion-libs helpers')
    ap.add_argument('--with-wan', action='store_true', help='also npm install -g @wan-ai/cli (adds the wan-cli skill)')
    a = ap.parse_args()
    a.only = {x.strip() for x in a.only.split(',') if x.strip()}
    a.skip = {x.strip() for x in a.skip.split(',') if x.strip()}
    skills_dir = os.path.expanduser(a.skills_dir)
    src_dir = os.path.expanduser(a.src_dir)

    if a.list:
        rows = [(s['name'], src['repo'], src.get('license', '')) for src in MANIFEST['sources'] for s in src['skills']]
        rows += [(n, 'bundled in this repo', '') for n in MANIFEST['bundled']]
        rows += [(n['name'], f"npm {n['package']}", '') for n in MANIFEST['npm']]
        for name, where, lic in sorted(rows, key=lambda r: r[0].lower()):
            here = 'installed' if os.path.exists(os.path.join(skills_dir, name)) else ''
            print(f'{name:34} {where:46} {lic:12} {here}')
        print(f'\n{len(rows)} skills from {len(MANIFEST["sources"])} repos')
        return

    if not shutil.which('git'):
        sys.exit('git is missing. On a Mac run: xcode-select --install')
    os.makedirs(skills_dir, exist_ok=True)
    os.makedirs(src_dir, exist_ok=True)
    tally = {}

    # 1. Source repos: clone (or update) at the pinned commit, then link the skill folders
    for src in MANIFEST['sources']:
        picks = [s for s in src['skills'] if wanted(s['name'], a)]
        if not picks:
            continue
        repo_dir = os.path.join(src_dir, src['dir'])
        url = f"https://github.com/{src['repo']}.git"
        print(f"\n{src['repo']}  ({len(picks)} skill{'s' * (len(picks) > 1)}, {src.get('license', 'see repo')})")
        if not os.path.isdir(os.path.join(repo_dir, '.git')):
            ok = run(GIT + ['clone', '--quiet', '--no-checkout', '--filter=blob:none', url, repo_dir], dry=a.dry_run)
            if not ok and not os.path.isdir(os.path.join(repo_dir, '.git')):
                print('   ! clone failed (network or repo gone), skipping this repo')
                continue
        else:
            run(GIT + ['fetch', '--quiet', '--tags', 'origin'], cwd=repo_dir, dry=a.dry_run)
        ref = 'origin/HEAD' if a.latest else src['ref']
        if not run(GIT + ['checkout', '--quiet', '-f', ref], cwd=repo_dir, dry=a.dry_run):
            print('   ! pinned commit not found, using the newest commit instead')
            if not run(GIT + ['checkout', '--quiet', '-f', 'origin/HEAD'], cwd=repo_dir, dry=a.dry_run):
                print('   ! checkout failed, skipping this repo')
                continue
        for s in picks:
            source = os.path.normpath(os.path.join(repo_dir, s['path']))
            if not a.dry_run and not os.path.exists(os.path.join(source, 'SKILL.md')):
                print(f"   ! {s['name']}: no SKILL.md at {s['path']} (the repo layout changed)")
                tally['missing'] = tally.get('missing', 0) + 1
                continue
            st = place(os.path.join(skills_dir, s['name']), source, a, link=not a.copy)
            tally[st] = tally.get(st, 0) + 1
            print(f"   {st:10} {s['name']}")

    # 2. Bundled skills: always copied, so they work without this repo
    picks = [n for n in MANIFEST['bundled'] if wanted(n, a)]
    if picks:
        print('\nBundled in this repo')
    for n in picks:
        target = os.path.join(skills_dir, n)
        source = os.path.join(HERE, 'bundled', n)
        if a.update_bundled and os.path.exists(os.path.join(target, '.bundled')):
            if not a.dry_run:
                shutil.copytree(source, target, dirs_exist_ok=True, symlinks=True,
                                ignore=shutil.ignore_patterns('.git', '__pycache__', '.DS_Store'))
            st = 'updated'
        else:
            st = place(target, source, a, link=False)
        tally[st] = tally.get(st, 0) + 1
        print(f'   {st:10} {n}')
        if st in ('copied',):
            open(os.path.join(target, '.bundled'), 'w').write(home_repo() + '\n')
        if n == 'motion-libs' and st in ('copied', 'updated', 'ok', 'exists') and not a.no_npm:
            pkg = os.path.join(target, 'scripts')
            if shutil.which('npm') and os.path.exists(os.path.join(pkg, 'package.json')) and not os.path.isdir(os.path.join(pkg, 'node_modules')):
                print('   installing motion-libs helper packages (npm, ~50 MB)')
                run(['npm', 'install', '--silent', '--no-audit', '--no-fund'], cwd=pkg, dry=a.dry_run)
        if n == 'skill-atlas' and st in ('copied', 'updated', 'would-copy'):
            cfg_path = os.path.join(target, 'config.json')
            cfg = {}
            if os.path.exists(cfg_path):
                cfg = json.load(open(cfg_path))
            cfg.setdefault('atlas_url', '')
            cfg['src_dir'] = src_dir.replace(os.path.expanduser('~'), '~')
            cfg['home_repo'] = home_repo()
            cfg.setdefault('home_branch', 'main')
            if os.path.realpath(skills_dir) != os.path.realpath(os.path.expanduser('~/.claude/skills')):
                cfg['skills_dir'] = skills_dir
            if not a.dry_run:
                json.dump(cfg, open(cfg_path, 'w'), indent=1)

    # 3. npm-installed skills
    for n in MANIFEST['npm']:
        if not wanted(n['name'], a):
            continue
        if os.path.exists(os.path.join(skills_dir, n['name'])):
            print(f"\n{n['name']}: already installed")
        elif a.with_wan and shutil.which('npm'):
            print(f"\n{n['name']}: npm install -g {n['package']}")
            run(['npm', 'install', '-g', n['package']], dry=a.dry_run, quiet=False)
        else:
            print(f"\n{n['name']}: not installed. It comes with the Wan CLI: npm install -g {n['package']} "
                  f"(or rerun with --with-wan). See SETUP.md, Wan.")

    print('\nDone:', ', '.join(f'{v} {k}' for k, v in sorted(tally.items())) or 'nothing to do')
    if tally.get('exists'):
        print('Skills marked "exists" were already in place under that name and were left alone. '
              'Bundled ones from an earlier install: --update-bundled. Others: --force replaces them (old ones are moved aside).')
    print('Restart Claude Code (or start a new session) so it loads the new skills.')


if __name__ == '__main__':
    main()
