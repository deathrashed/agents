#!/usr/bin/env python3
"""Read-only agent discovery. Only --apply writes inventory metadata to Notion."""
import argparse
import fcntl
import getpass
import stat
import hashlib
import http.client
import json
import os
import platform
import re
import sys
import time
from collections import defaultdict
from pathlib import Path

import agents_check as checks

SOURCE = '43711ec5-5644-81bc-bf5b-000b6c94989d'
CONFIG = Path(__file__).resolve().parents[1] / 'checks/agents.toml'
FIELDS = ('Component', 'Machine', 'Category', 'Clients', 'Inventory Key', 'Fingerprint', 'State')
IDENT = re.compile(r'[a-zA-Z0-9_@][a-zA-Z0-9_.@+:/-]{0,119}')


def profile():
    if platform.system() == 'Darwin':
        return 'm3'
    distro = platform.freedesktop_os_release().get('ID')
    if distro in ('fedora', 'cachyos'):
        return {'fedora': 'fedora', 'cachyos': 'cachy'}[distro]
    raise ValueError('Unknown OS. Specify --machine explicitly.')


def scan(home, machine):
    records = defaultdict(lambda: (set(), set()))
    config = checks.load_any(str(CONFIG))
    def observe(category, name, client, file=None):
        if not isinstance(name, str) or not IDENT.fullmatch(name) or '://' in name:
            return
        if re.search(r'(?i)(sk-|ghp_|github_pat_|secret_|ntn_|xox[baprs]-|bearer|[a-z0-9]{40})', name):
            return
        clients, hashes = records[category, name]
        clients.add(client)
        if file and file.is_file():
            hashes.add(hashlib.sha256(file.read_bytes()).hexdigest())

    def locate(path):
        if not path.startswith('~/'):
            raise ValueError('Expected a home-relative configuration path')
        return home / path[2:]

    def inspect(client, path):
        if path.is_dir():
            for child in path.iterdir():
                if not child.name.startswith('.') and child.is_file():
                    observe('Plugin' if 'plugin' in path.name else 'Hook', child.name, client)
            return
        if not path.is_file():
            return
        try:
            obj = checks.load_any(str(path))
        except (ValueError, OSError):
            raise ValueError('Unreadable configuration for ' + client + ': ' + path.name) from None
        if not isinstance(obj, dict):
            raise ValueError('Expected configuration object for ' + client)
        if path.name == 'known_marketplaces.json':
            for key in obj:
                observe('Marketplace', key, client)
            return
        for key in ('mcpServers', 'mcp_servers', 'mcp'):
            if isinstance(obj.get(key), dict):
                for name in obj[key]:
                    observe('MCP', name, client)
        for key in ('plugins', 'enabledPlugins', 'plugin', 'extraKnownMarketplaces'):
            if isinstance(obj.get(key), (dict, list)):
                for name in obj[key]:
                    observe('Marketplace' if key == 'extraKnownMarketplaces' else 'Plugin', name, client)
        if isinstance(obj.get('model'), str):
            observe('Model', obj['model'], client)
        for parts, _ in checks.hook_commands(obj.get('hooks', {})):
            observe('Hook', parts[0] if parts else 'event', client)

    for client, base in config['tools'].items():
        spec = checks.tool_paths(base, machine)
        paths = spec.get('mcp', []) + spec.get('hooks', [])
        if spec.get('plugins'):
            paths.append(spec['plugins'])
        if client == 'claude':
            paths += ['~/.claude/plugins/known_marketplaces.json', '~/.claude/settings.json']
        for path in sorted(set(paths)):
            inspect(client, locate(path))
        for path in spec.get('instructions', []):
            file = locate(path)
            if file.is_file():
                observe('Configuration', str(file.relative_to(home)).lstrip('.'), client, file)
        for path in spec.get('skills', []):
            for name, entries in checks.skill_entries(str(locate(path))).items():
                for entry, _ in entries:
                    observe('Skill', name, client, Path(entry) / 'SKILL.md')

    for client in ('agents', 'claude', 'codex'):
        root = home / ('.' + client) / 'rules'
        for file in root.rglob('*.md'):
            if file.is_file():
                observe('Rule', file.relative_to(root).as_posix(), client, file)
    shared = home / '.agents/main.md'
    if shared.is_file():
        observe('Configuration', 'agents/main.md', 'agents', shared)
    for path in (home/'.config/magpie', home/'.magpie'):
        if path.is_dir():
            observe('Router', 'Magpie', 'magpie')
    extra = home / '.config/agent-inventory/roots.toml'
    if extra.is_file():
        for directory in checks.load_any(str(extra)).get('skill_roots', []):
            for name, entries in checks.skill_entries(str(locate(directory))).items():
                for entry, _ in entries:
                    observe('Skill', name, 'custom', Path(entry)/'SKILL.md')
    result = []
    for (category, name), (clients, hashes) in sorted(records.items()):
        key = hashlib.sha256(json.dumps([machine, category, name]).encode()).hexdigest()
        digest = hashlib.sha256(''.join(sorted(hashes)).encode()).hexdigest() if hashes else ''
        result.append(dict(zip(FIELDS, [name, machine, category, ', '.join(sorted(clients)),
                                        key, digest, 'Detected'])))
    return result


def plan(data, old, machine, mark=False):
    known = {}
    for row in old:
        key = row['Inventory Key']
        if not key or row['Machine'] != machine:
            continue
        if key in known:
            raise ValueError('Duplicate inventory key. Resolve in Notion before syncing.')
        known[key] = row
    changes = []
    for row in data:
        current = known.pop(row['Inventory Key'], None)
        if current is None:
            changes.append((None, row))
        else:
            delta = {k: v for k, v in row.items() if current.get(k) != v}
            if delta:
                changes.append((current['id'], delta))
    if mark and known:
        if not data:
            raise ValueError('Refusing to mark missing from an empty scan')
        changes.extend((r['id'], {'State':'Missing'}) for r in known.values()
                       if r['State'] == 'Detected')
    return changes


def props(row):
    def encode(k, v):
        if k in ('Category','State'):
            return {'select': {'name':v}}
        return {'title' if k == 'Component' else 'rich_text':
                [{'type':'text','text':{'content':v}}] if v else []}
    return {k:encode(k,v) for k,v in row.items()}


def credential(home):
    token = os.environ.get('NOTION_TOKEN')
    if token:
        return token
    path = home/'.config/agent-inventory/token'
    if not path.exists():
        raise ValueError('No local token. Use --setup first.')
    with os.fdopen(os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)) as f:
        info = os.fstat(f.fileno())
        if not stat.S_ISREG(info.st_mode) or info.st_uid != os.getuid() or info.st_mode & 0o077:
            raise ValueError('Use an owner-only token file (chmod 600).')
        token = f.read().strip()
    if not token:
        raise ValueError('Empty token file')
    return token


def setup(home):
    if not sys.stdin.isatty():
        raise ValueError('Use an interactive terminal for setup.')
    directory = home/'.config/agent-inventory'
    directory.mkdir(parents=True, mode=0o700, exist_ok=True)
    token = getpass.getpass('Notion integration token (hidden): ').strip()
    if not token:
        raise ValueError('Empty token')
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW
    with os.fdopen(os.open(directory/'token', flags, 0o600), 'w') as f:
        f.write(token)


def request(method, path, payload):
    token = credential(Path.home())
    for attempt in range(5):
        time.sleep(.36)
        conn = http.client.HTTPSConnection('api.notion.com', timeout=40)
        try:
            conn.request(method, '/v1/'+path, json.dumps(payload), {
                'Authorization': 'Bearer '+token, 'Notion-Version':'2026-03-11',
                'Content-Type':'application/json'})
            response = conn.getresponse()
            raw = response.read()
            if response.status == 429:
                time.sleep(int(response.getheader('Retry-After','5')))
                continue
            if not 200 <= response.status < 300:
                raise RuntimeError('Notion HTTP '+str(response.status))
            return json.loads(raw)
        finally:
            conn.close()
    raise RuntimeError('Notion rate limit. Retry later.')


def existing(machine):
    query = {'filter':{'property':'Machine','rich_text':{'equals':machine}}, 'page_size':100}
    while True:
        page = request('POST', 'data_sources/'+SOURCE+'/query', query)
        for item in page['results']:
            row = {'id':item['id']}
            for k in FIELDS:
                field = item['properties'][k]
                val = field[field['type']]
                row[k] = ((val or {}).get('name','') if field['type']=='select'
                          else ''.join(t['plain_text'] for t in val))
            yield row
        if not page['has_more']:
            return
        query['start_cursor'] = page['next_cursor']


def sync(data, machine, apply=False, mark=False):
    changes = plan(data, existing(machine), machine, mark)
    print(f'{len(data)} detected, {len(changes)} pending')
    if not apply:
        return
    for uid, fields in changes:
        payload = {'properties':props(fields)}
        if uid:
            request('PATCH', 'pages/'+uid, payload)
        else:
            payload['parent'] = {'type':'data_source_id','data_source_id':SOURCE}
            request('POST', 'pages', payload)
    if changes and plan(data,existing(machine),machine,mark):
        raise RuntimeError('Readback mismatch. Check inventory before rerunning.')
    print('Verified')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--machine',choices=['m3','cachy','fedora'])
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--setup',action='store_true')
    mode.add_argument('--apply',action='store_true')
    mode.add_argument('--check',action='store_true')
    parser.add_argument('--mark-missing',action='store_true')
    args = parser.parse_args()
    if args.setup:
        return setup(Path.home())
    machine = args.machine or profile()
    home = Path.home()
    data = scan(home,machine)
    if not (args.apply or args.check):
        print(json.dumps(data,indent=2))
        return
    state = home/'.local/state/agent-inventory'
    state.mkdir(mode=0o700,parents=True,exist_ok=True)
    with (state/'sync.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        sync(data,machine,args.apply,args.mark_missing)


if __name__ == '__main__':
    try:
        main()
    except Exception as error:
        print('Inventory failed:', str(error) if type(error) in (ValueError, RuntimeError) and not isinstance(error, UnicodeError)
              else type(error).__name__,file=sys.stderr)
        sys.exit(1)
