"""Check that the plugin names only tools of the Coherna MCP contract (Python 3.10+).

scripts/mcp-contract.json is copied by sync_skills.py from the same Coherna
commit as the skills: the contract version (MAJOR.MINOR, Coherna ADR 0031)
and the tools each credential profile lists. This script looks for tool names
in the skills, the eval cases, the synthetic answers (evals/mocks/coherna,
one file per tool, dots as underscores) and the OpenAI review cases, and
fails on any name the contract does not have.

    python3 scripts/check_tools.py
"""
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
CONTRACT = ROOT / 'scripts/mcp-contract.json'
NAME = re.compile(r'\b[a-z_]+\.[a-z_]+\b')


def main():
    contract = json.loads(CONTRACT.read_text())
    version = contract['version']
    if not re.fullmatch(r'\d+\.\d+', version):
        sys.exit(f'{CONTRACT.name}: version {version!r} is not MAJOR.MINOR')
    tools = {name for names in contract['tools'].values() for name in names}
    namespaces = {name.split('.')[0] for name in tools if '.' in name}
    unknown = []

    def scan(path, text):
        for name in sorted(set(NAME.findall(text))):
            if name.split('.')[0] in namespaces and name not in tools:
                unknown.append(f'{path.relative_to(ROOT)}: {name}')

    for path in sorted((ROOT / 'plugins/coherna/skills').rglob('*.md')):
        scan(path, path.read_text())
    for path in sorted((ROOT / 'evals').rglob('*.md')):
        if 'mocks' not in path.parts:
            scan(path, path.read_text())
    stems = {name.replace('.', '_'): name for name in tools}
    for path in sorted((ROOT / 'evals/mocks/coherna').glob('*.md')):
        if path.stem not in stems:
            unknown.append(f'{path.relative_to(ROOT)}: no tool {path.stem}')
    openai = ROOT / 'scripts/openai.json'
    review = json.loads(openai.read_text()).get('review', {}).get('test_cases', {})
    for case in review.get('positive', []) + review.get('negative', []):
        for name in filter(None, (n.strip() for n in case.get('tools_triggered', '').split(','))):
            if name not in tools:
                unknown.append(f'{openai.relative_to(ROOT)}: {case["description"]}: {name}')
        scan(openai, case.get('prompt', '') + '\n' + case.get('expected_behavior', ''))
    if unknown:
        sys.exit(f'Not in the Coherna MCP contract {version}:\n  ' + '\n  '.join(unknown))
    print(f'Every tool named is in the Coherna MCP contract {version} ({len(tools)} tools)')


if __name__ == '__main__':
    main()
