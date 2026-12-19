"""Copy the personal skills from a Coherna checkout (Python 3.10+).

apps/api/data/skills in the Coherna repository is the source of the skills;
plugins/coherna/skills is its byte-identical copy. Coherna's CI compares the
two every night (scripts/check-plugin-skills.sh there).

    python3 scripts/sync_skills.py ../coherna          # copy
    python3 scripts/sync_skills.py ../coherna --check  # compare only

After a copy, review the diff, bump the plugin versions and release.
"""
import argparse
import filecmp
import json
from pathlib import Path
import shutil
import sys

ROOT = Path(__file__).resolve().parents[1]
COPY = ROOT / 'plugins/coherna/skills'


def files(base):
    return sorted(p.relative_to(base).as_posix() for p in base.rglob('*') if p.is_file())


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('coherna', type=Path, help='path to a Coherna checkout')
    parser.add_argument('--check', action='store_true', help='compare without copying')
    args = parser.parse_args()
    source = args.coherna.resolve() / 'apps/api/data/skills'
    names = json.loads((source / 'catalog.json').read_text())
    expected = ['catalog.json'] + [f'{n}/SKILL.md' for n in names]
    if files(source) != sorted(expected):
        sys.exit(f'Unexpected files in {source}: review the catalog first')
    differ = [f for f in expected if not (COPY / f).is_file()
              or not filecmp.cmp(source / f, COPY / f, shallow=False)]
    extra = [f for f in files(COPY) if f not in expected]
    if args.check:
        if differ or extra:
            sys.exit('Skills differ: ' + ', '.join(differ + extra))
        print('Skills match the Coherna checkout')
        return
    for f in extra:
        (COPY / f).unlink()
    for f in differ:
        (COPY / f).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source / f, COPY / f)
    for d in sorted((p for p in COPY.rglob('*') if p.is_dir()), reverse=True):
        if not any(d.iterdir()):
            d.rmdir()
    print('Copied: ' + (', '.join(differ + extra) if differ or extra else 'nothing, already in sync'))


if __name__ == '__main__':
    main()
