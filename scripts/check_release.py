"""Check the plugin version against the published tags (Python 3.10+).

Claude Code installs a new copy only when the version changes, so a change to
a distributed file without a new version reaches nobody. One version covers
both packages: the tag v<version> is the release of both archives.

python3 scripts/check_release.py           exit 1 if the version is wrong
python3 scripts/check_release.py --next    also print the tag to publish, if any
"""
import argparse
import json
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
SEMVER = re.compile(r'(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)')
# Everything that ends up in an archive or in a Claude Code install.
DISTRIBUTED = ['LICENSE', 'plugins/coherna', 'scripts/icon-dark.png', 'scripts/openai.json',
               'scripts/package_plugins.py']


def git(*args):
    return subprocess.run(['git', '-C', str(ROOT), *args], check=True, stdout=subprocess.PIPE,
                          text=True).stdout.strip()


def parse(version):
    match = SEMVER.fullmatch(version)
    return tuple(map(int, match.groups())) if match else None


def check():
    claude = json.loads((ROOT / 'plugins/coherna/.claude-plugin/plugin.json').read_text())['version']
    openai = json.loads((ROOT / 'scripts/openai.json').read_text())['version']
    if claude != openai:
        return None, f'plugin.json says {claude} and openai.json says {openai}: use one version'
    current = parse(claude)
    if current is None:
        return None, f'{claude} is not MAJOR.MINOR.PATCH'
    tag = f'v{claude}'
    released = {parse(t[1:]): t for t in git('tag', '--list', 'v*').split() if parse(t[1:])}
    if current in released:
        changed = git('diff', '--name-only', f'{tag}^{{commit}}', 'HEAD', '--', *DISTRIBUTED)
        if changed:
            return None, (f'{tag} is already released and these files changed since:\n  '
                          + changed.replace('\n', '\n  ') + '\nRaise the version in plugin.json and openai.json.')
        return '', f'{tag} is released and nothing distributed changed'
    latest = max(released, default=None)
    if latest is not None and current < latest:
        return None, f'{tag} is lower than the latest release {released[latest]}'
    return tag, f'{tag} is new: merging it to main releases it'


def main():
    parser = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    parser.add_argument('--next', action='store_true')
    args = parser.parse_args()
    tag, message = check()
    print(message, file=sys.stderr)
    if tag is None:
        sys.exit(1)
    if args.next and tag:
        print(tag)


if __name__ == '__main__':
    main()
