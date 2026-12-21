"""Copy the personal skills from Coherna's main branch (Python 3.10+).

apps/api/data/skills in the Coherna repository is the source of the skills;
plugins/coherna/skills is its byte-identical copy. Coherna's CI compares the
two every night (job plugin-skills).

From the same commit the script writes scripts/mcp-contract.json: the version
of the MCP tool contract (Coherna ADR 0031) and the tools of each credential
profile, from apps/api/src/mcp/contract.snapshot.json. check_tools.py checks
the skills and the evals against it.

The script reads the files at a git ref of a Coherna checkout, origin/main by
default, never the working tree: a local branch cannot leak into a release.

    git -C ../coherna fetch origin
    python3 scripts/sync_skills.py ../coherna          # copy
    python3 scripts/sync_skills.py ../coherna --check  # compare only

After a copy, review the diff, bump both plugin versions and release. A new
contract MAJOR means a tool the skills may name has changed: read its entry
in Coherna's docs/ops/integrations/mcp-contract.md before releasing.
"""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
COPY = ROOT / 'plugins/coherna/skills'
SOURCE = 'apps/api/data/skills'
CONTRACT = ROOT / 'scripts/mcp-contract.json'
SNAPSHOT = 'apps/api/src/mcp/contract.snapshot.json'


def git(repo, *args):
    done = subprocess.run(['git', '-C', str(repo), *args], capture_output=True)
    if done.returncode:
        sys.exit(f'git {args[0]} failed in {repo}: ' + done.stderr.decode().strip())
    return done.stdout


def refuse_links():
    # A link in the copy could make a write land outside the repository.
    for p in [COPY, *COPY.parents]:
        if p.is_symlink():
            sys.exit(f'{p} is a symbolic link: replace it with a regular directory')
        if p == ROOT:
            break
    for top, dirs, names in os.walk(COPY):
        for n in dirs + names:
            if os.path.islink(os.path.join(top, n)):
                sys.exit(f'{os.path.join(top, n)} is a symbolic link: remove it first')


def contract_of(snapshot):
    """The version and, per profile, the sorted tool names: what the plugin relies on."""
    profiles = {}
    for name, variants in snapshot['tools'].items():
        for variant in variants:
            for profile in variant['profiles']:
                profiles.setdefault(profile, []).append(name)
    tools = {profile: sorted(names) for profile, names in sorted(profiles.items())}
    return (json.dumps({'version': snapshot['version'], 'tools': tools}, indent=2) + '\n').encode()


def files(base):
    return sorted(p.relative_to(base).as_posix() for p in base.rglob('*') if p.is_file())


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('coherna', type=Path, help='path to a Coherna checkout')
    parser.add_argument('--ref', default='origin/main', help='git ref to read (default origin/main)')
    parser.add_argument('--check', action='store_true', help='compare without copying')
    args = parser.parse_args()
    refuse_links()
    # One commit for every read: a fetch while the script runs cannot mix two.
    commit = git(args.coherna, 'rev-parse', '--verify', f'{args.ref}^{{commit}}').decode().strip()
    listed = git(args.coherna, 'ls-tree', '-r', '--name-only', commit, '--', SOURCE).decode()
    present = sorted(line[len(SOURCE) + 1:] for line in listed.splitlines())
    read = lambda f: git(args.coherna, 'show', f'{commit}:{SOURCE}/{f}')
    names = json.loads(read('catalog.json'))
    expected = sorted(['catalog.json'] + [f'{n}/SKILL.md' for n in names])
    if present != expected:
        sys.exit(f'Unexpected files in {SOURCE} at {args.ref}: review the catalog first')
    source = {f: read(f) for f in expected}
    differ = [f for f in expected if not (COPY / f).is_file() or (COPY / f).read_bytes() != source[f]]
    extra = [f for f in files(COPY) if f not in expected]
    if not git(args.coherna, 'ls-tree', '--name-only', commit, '--', SNAPSHOT).strip():
        sys.exit(f'No {SNAPSHOT} at {args.ref}: that Coherna commit predates the MCP contract')
    contract = contract_of(json.loads(git(args.coherna, 'show', f'{commit}:{SNAPSHOT}')))
    stale = not CONTRACT.is_file() or CONTRACT.read_bytes() != contract
    if args.check:
        if differ or extra or stale:
            sys.exit('Skills differ: ' + ', '.join(differ + extra + ([CONTRACT.name] if stale else [])))
        print(f'Skills and MCP contract match Coherna {args.ref} ({commit[:12]})')
        return
    if stale:
        CONTRACT.write_bytes(contract)
    for f in extra:
        (COPY / f).unlink()
    for f in differ:
        (COPY / f).parent.mkdir(parents=True, exist_ok=True)
        (COPY / f).write_bytes(source[f])
    for d in sorted((p for p in COPY.rglob('*') if p.is_dir()), reverse=True):
        if not any(d.iterdir()):
            d.rmdir()
    copied = differ + extra + ([CONTRACT.name] if stale else [])
    print(f'From Coherna {args.ref} ({commit[:12]}). Copied: ' + (', '.join(copied) if copied else 'nothing, already in sync'))


if __name__ == '__main__':
    main()
