"""Copy the reviewed skills from a Coherna checkout, or check they match (Python 3.10+).

The skills are read from a Git ref (origin/main by default), never from the
working tree, so local edits or an old branch cannot reach the plugins.

python3 scripts/sync_skills.py ../coherna           copy
python3 scripts/sync_skills.py ../coherna --check   compare only, exit 1 on drift
"""
import argparse
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys

SOURCE = 'apps/api/data/skills'
TARGET = Path(__file__).resolve().parents[1] / 'plugins/coherna/skills'


def git(checkout, *args):
    return subprocess.run(['git', '-C', str(checkout), *args], check=True, stdout=subprocess.PIPE).stdout


def read_source(checkout, ref):
    commit = git(checkout, 'rev-parse', '--verify', '--end-of-options', ref + '^{commit}').decode().strip()
    names = json.loads(git(checkout, 'show', f'{commit}:{SOURCE}/catalog.json'))
    if not names or any(not re.fullmatch(r'coherna-[a-z-]+', name) for name in names):
        raise ValueError('Unexpected skill catalog')
    files = {}
    # Only the catalog and the skills it lists, never nearby files or links.
    for key in ['catalog.json', *(f'{name}/SKILL.md' for name in names)]:
        entry = git(checkout, 'ls-tree', '--full-tree', commit, f'{SOURCE}/{key}').decode()
        if not entry.startswith('100644 blob '):
            raise ValueError(f'Not a regular file: {key}')
        files[key] = git(checkout, 'show', f'{commit}:{SOURCE}/{key}')
    return commit, files


def drift(files):
    # A link counts as drift even if its content matches: packaging refuses it.
    current = {p.relative_to(TARGET).as_posix(): None if p.is_symlink() else p.read_bytes()
               for p in TARGET.rglob('*') if p.is_symlink() or p.is_file()}
    return sorted(key for key in files.keys() | current.keys() if key not in files or files[key] != current.get(key))


def main():
    parser = argparse.ArgumentParser(description='Sync the skills from a Coherna checkout.')
    parser.add_argument('checkout', type=Path)
    parser.add_argument('--ref', default='origin/main')
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    commit, files = read_source(args.checkout, args.ref)
    print(f'source: {args.ref} {commit[:12]}')
    changed = drift(files)
    for key in changed:
        print(('differs: ' if args.check else 'updated: ') + key)
    if args.check:
        sys.exit(1 if changed else 0)
    if changed:
        if TARGET.exists():
            shutil.rmtree(TARGET)
        for key, data in files.items():
            (TARGET / key).parent.mkdir(parents=True, exist_ok=True)
            (TARGET / key).write_bytes(data)
        print('Review the diff and raise both plugin versions before a release.')


if __name__ == '__main__':
    main()
