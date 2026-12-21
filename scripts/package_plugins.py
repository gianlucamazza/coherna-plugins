"""Build both marketplace archives from reviewed files only (Python 3.10+)."""
import hashlib
import json
from pathlib import Path
import re
import struct
import zipfile

ROOT = Path(__file__).resolve().parents[1]
PLUGIN = ROOT / 'plugins/coherna'
ORIGIN = 'https://coherna.gianlucamazza.it'
OUT = ROOT / 'dist'


def encode(obj):
    return (json.dumps(obj, ensure_ascii=False, indent=2) + '\n').encode()


def archive(name, files):
    path = OUT / name
    with zipfile.ZipFile(path, 'w') as z:
        for key, data in sorted(files.items()):
            item = zipfile.ZipInfo(key)
            item.external_attr = 0o100644 << 16
            item.create_system = 3
            z.writestr(item, data, compress_type=zipfile.ZIP_DEFLATED)
    with zipfile.ZipFile(path) as z:
        if z.testzip() or {f: z.read(f) for f in z.namelist()} != files:
            raise ValueError('Archive verification failed')
    return hashlib.sha256(path.read_bytes()).hexdigest() + '  ' + name + '\n'


def source(name):
    path = PLUGIN / name
    if path.resolve() != path or not path.is_file():
        raise ValueError(name)
    return path.read_bytes()


def validate_icon(icon):
    if (icon[:8] != b'\x89PNG\r\n\x1a\n' or len(icon) >= 2_000_000
            or struct.unpack('>II', icon[16:24]) != (512, 512)):
        raise ValueError('Use the approved 512 by 512 PNG icon under 2 MB.')


def build():
    icon = source('.claude-plugin/icon.png')
    dark_path = ROOT / 'scripts/icon-dark.png'
    if dark_path.resolve() != dark_path or not dark_path.is_file():
        raise ValueError('Invalid dark icon path')
    dark = dark_path.read_bytes()
    validate_icon(icon)
    validate_icon(dark)
    manifest = json.loads(source('.claude-plugin/plugin.json'))
    server = json.loads(source('.mcp.json'))
    if server != {'coherna': {'type': 'http', 'url': ORIGIN + '/mcp'}}:
        raise ValueError('Unexpected public MCP configuration')
    version = manifest['version']
    if not re.fullmatch(r'\d+\.\d+\.\d+', version):
        raise ValueError('Use a numeric release version')
    skills = json.loads(source('skills/catalog.json'))
    if sorted(skills) != ['coherna-daily', 'coherna-decisions', 'coherna-handover', 'coherna-messages',
                          'coherna-proposals']:
        raise ValueError('Review the skill inventory before changing the distribution')
    shared = {'LICENSE': source('LICENSE')}
    for name in skills:
        path = f'skills/{name}/SKILL.md'
        data = source(path)
        if not data.decode().startswith(f'---\nname: {name}\ndescription: '):
            raise ValueError(path)
        shared[path] = data
    # Claude's directory fields: the OpenAI listing has its own in the interface.
    claude_only = {'displayName', 'icon', 'privacyPolicyUrl', 'termsOfServiceUrl', 'documentationUrl', 'supportUrl'}
    base = {key: value for key, value in manifest.items() if key not in claude_only}
    claude = {
        **shared, 'README.md': source('README.md'),
        '.claude-plugin/plugin.json': encode(manifest),
        '.claude-plugin/icon.png': icon, '.mcp.json': encode(server),
    }
    listing = json.loads((ROOT / 'scripts/openai.json').read_text())
    openai_version = listing['version']
    if not re.fullmatch(r'\d+\.\d+\.\d+', openai_version):
        raise ValueError('Use a numeric OpenAI release version')
    interface = listing['interface']
    if len(interface['shortDescription']) > 30 or len(interface['longDescription']) > 4000:
        raise ValueError('Listing exceeds the submission limit')
    cases = listing['review']['test_cases']
    if (len(cases['positive']), len(cases['negative'])) != (5, 3):
        raise ValueError('Expected five positive and three negative review cases')
    interface.update({
        'developerName': manifest['author']['name'], 'websiteURL': ORIGIN,
        'privacyPolicyURL': ORIGIN + '/en/legal/privacy',
        'termsOfServiceURL': ORIGIN + '/en/legal/terms', 'supportURL': ORIGIN + '/en/help/mcp',
        'logo': './assets/icon.png', 'composerIcon': './assets/icon.png',
        'logoDark': './assets/icon-dark.png', 'composerIconDark': './assets/icon-dark.png',
    })
    auth = {
        'type': 'oauth', 'authorizationUrl': ORIGIN + '/oauth/authorize',
        'tokenUrl': ORIGIN + '/oauth/token', 'client': {'mode': 'cimd'},
    }
    remote = {'url': server['coherna']['url'], 'extensions': {'com.openai': {'auth': auth}}}
    codex = {
        **shared, 'LICENSE': (ROOT / 'LICENSE').read_bytes(),
        'assets/icon.png': icon, 'assets/icon-dark.png': dark,
        '.codex-plugin/plugin.json': encode({
            **base, 'skills': './skills/', 'mcpServers': './.mcp.json',
            'version': openai_version, 'interface': interface,
            'extensions': {'com.openai': {
                'review': listing['review'], 'publication': listing['publication'],
            }},
        }),
        '.mcp.json': encode({'mcpServers': {'coherna': remote}}),
    }
    OUT.mkdir(exist_ok=True)
    sums = ''.join(archive(f'coherna-{target}-{release}.zip', files)
                   for target, files, release in [('claude', claude, version), ('openai', codex, openai_version)])
    (OUT / 'SHA256SUMS').write_text(sums)
    print(sums, end='')


if __name__ == '__main__':
    build()
