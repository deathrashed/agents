"""Install or remove one user-level inventory timer. Python 3.11+."""
import argparse
import os
from pathlib import Path
import platform
import plistlib
import subprocess
import sys

from agent_inventory import profile

LABEL = 'local.rd.agent-inventory'
UNIT = 'rd-agent-inventory'


def render(home, mac, machine, python, script):
    args = [python, '-B', script, '--machine', machine, '--apply']
    if mac:
        return {home/'Library/LaunchAgents'/(LABEL+'.plist'):plistlib.dumps({
            'Label':LABEL, 'ProgramArguments':args, 'StartInterval':21600, 'RunAtLoad':True,
            'StandardErrorPath':str(home/'Library/Logs/rd-agent-inventory.log'),
            'StandardOutPath':str(home/'Library/Logs/rd-agent-inventory.log')})}
    root = home/'.config/systemd/user'
    def quote(s):
        if any(x in s for x in ('\n','\r')):
            raise ValueError('Unsupported newline in path')
        return '"' + s.replace('\\','\\\\').replace('"','\\"').replace('%','%%').replace('$','$$') + '"'
    command = ' '.join(map(quote,args))
    return {root/(UNIT+'.service'):f"""[Unit]
Description=Sync agent inventory to Notion
[Service]
Type=oneshot
UMask=0077
TimeoutStartSec=1h
ExecStart={command}
""".encode(),root/(UNIT+'.timer'):b"""[Unit]
Description=Refresh agent inventory every six hours
[Timer]
OnStartupSec=2min
OnUnitActiveSec=6h
RandomizedDelaySec=90
[Install]
WantedBy=timers.target
"""}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('action', choices=['install','remove','preview'])
    p.add_argument('--machine',choices=['m3','fedora','cachy'])
    args = p.parse_args()
    home = Path.home()
    mac = platform.system() == 'Darwin'
    machine = args.machine or profile()
    script = str(Path(__file__).resolve().with_name('agent_inventory.py'))
    files = render(home,mac,machine,sys.executable,script)
    if args.action == 'preview':
        for path,data in files.items():
            print(path, data.decode(),sep='\n')
        return
    for path,data in files.items():
        if path.is_symlink() or (path.exists() and path.read_bytes()!=data):
            sys.exit(f'Refusing to replace or delete a different file: {path}')
    def run(*cmd,check=True):
        return subprocess.run(cmd,check=check,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    domain = 'gui/'+str(os.getuid())
    if args.action == 'remove':
        if not any(path.exists() for path in files):
            return
        if mac:
            if not run('launchctl','print',domain+'/'+LABEL,check=False).returncode:
                run('launchctl','bootout',domain+'/'+LABEL)
        else:
            run('systemctl','--user','disable','--now',UNIT+'.timer')
        for path in files:
            path.unlink(missing_ok=True)
        if not mac:
            run('systemctl','--user','daemon-reload')
        return
    # The timer must work without interactive shell variables.
    env = dict(os.environ)
    env.pop('NOTION_TOKEN',None)
    subprocess.run([sys.executable,'-B',script,'--machine',machine,'--check'],env=env,check=True)
    for path,data in files.items():
        path.parent.mkdir(parents=True,exist_ok=True)
        if not path.exists():
            with path.open('xb') as output:
                output.write(data)
    if mac:
        (home/'Library/Logs').mkdir(exist_ok=True)
        if run('launchctl','print',domain+'/'+LABEL,check=False).returncode:
            run('launchctl','bootstrap',domain,str(next(iter(files))))
    else:
        run('systemctl','--user','daemon-reload')
        run('systemctl','--user','enable','--now',UNIT+'.timer')


if __name__ == '__main__':
    main()
