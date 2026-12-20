import os, subprocess, sys, tempfile, unittest
from pathlib import Path
CLI=Path(__file__).resolve().parents[1]/'scripts/rd-agents'
class Delivery(unittest.TestCase):
    def test_sync(self):
        with tempfile.TemporaryDirectory() as tmp:
            h=Path(tmp)
            stub=h/'magpie'
            stub.write_text('#!/bin/sh\n[ "$*" = "library sync" ] || exit 2\nprintf ok > "$HOME/called"\n')
            stub.chmod(0o700)
            def run(*args):
                return subprocess.check_output([sys.executable,'-I',str(CLI),*args],env={'HOME':tmp,'PATH':tmp,'XDG_STATE_HOME':tmp+'/state','XDG_CONFIG_HOME':tmp+'/config'},text=True)
            run('install')
            run('use','ecc')
            self.assertFalse((h/'called').exists())
            for p in ['.codex/AGENTS.md','.claude/CLAUDE.md','.gemini/GEMINI.md','config/opencode/AGENTS.md']:
                target=h/p
                target.parent.mkdir(parents=True,exist_ok=True)
                target.write_bytes(b'prefix\n'+(h/'.agents/AGENTS.md').read_bytes()+b'suffix')
            self.assertEqual(run('sync').count('content present'),4)
            self.assertEqual((h/'called').read_text(),'ok')
            self.assertTrue((h/'state/rd-agents/selection.json').exists())
if __name__=='__main__': unittest.main()
