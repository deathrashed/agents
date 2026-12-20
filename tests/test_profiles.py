import os, runpy, subprocess, sys, tempfile, unittest
from pathlib import Path
CLI=Path(__file__).resolve().parents[1]/'scripts/rd-agents'
api=runpy.run_path(str(CLI))
class Tests(unittest.TestCase):
    def setUp(self):
        temp=tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.h=Path(temp.name)
        self.a=self.h/'.agents/AGENTS.md'
        self.a.parent.mkdir()
    def cli(self,*args,fail=False):
        result=subprocess.run([sys.executable,'-I',str(CLI),*args],env={'HOME':str(self.h),'PATH':str(self.h/'.local/bin')},capture_output=True,text=True)
        self.assertEqual(result.returncode!=0,fail,result.stderr)
        return result.stdout
    def test_platforms(self):
        for system,atomic,want in [('Darwin',False,'macos'),('Linux',True,'fedora-atomic'),('Linux',False,'fedora')]:
            self.assertEqual(api['detect'](system,{'ID':'fedora'},atomic),want)
    def test_switch(self):
        self.a.write_bytes(b'personal')
        self.cli('install')
        self.cli('install')
        self.cli('use','ecc','--dry-run')
        self.assertEqual(self.a.read_bytes(),b'personal')
        for n in api['NAMES']:
            self.cli('use',n)
            self.assertIn('clean',self.cli('status'))
        for n in api['NAMES']:
            self.cli('rollback')
        self.assertEqual(self.a.read_bytes(),b'personal')
        self.cli('rollback',fail=True)
    def test_fresh(self):
        self.cli('install')
        self.assertTrue(self.a.exists())
        self.cli('doctor')
        self.assertTrue(self.cli('diff','current','ecc'))
        self.cli('use','../bad',fail=True)
        self.a.write_text('edited')
        self.cli('use','minimal',fail=True)
        self.cli('sync',fail=True)
        self.assertEqual(self.a.read_text(),'edited')
    def test_link(self):
        target=self.h/'target'
        target.write_text('original')
        self.a.symlink_to(target)
        self.cli('install')
        self.cli('use','ecc',fail=True)
        self.assertEqual(target.read_text(),'original')
    def test_override(self):
        self.cli('install')
        p=self.h/'.config/rd-agents/local.md'
        p.parent.mkdir(parents=True,exist_ok=True)
        p.write_text('local override')
        self.cli('use','strict')
        self.assertTrue(self.a.read_text().endswith('local override\n'))
        p.write_text('')
        self.cli('use','ecc',fail=True)
if __name__=='__main__': unittest.main()
