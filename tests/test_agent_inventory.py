import tempfile, unittest, json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"scripts"))
import agent_inventory as inv

class Inventory(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name)
        self.write(".claude/CLAUDE.md","private marker")
        self.write(".claude/skills/one/SKILL.md","---\nname: first\n---\nprivate marker")
        self.write(".claude.json",'{"mcpServers":{"example":{"env":{"token":"private marker"}}}}')
        self.write(".claude/settings.json",'{"hooks":{"PreToolUse":[{"command":"private marker"}]}}')

    def write(self,name,s):
        p=self.home/name
        p.parent.mkdir(parents=True,exist_ok=True)
        p.write_text(s)

    def test_platforms_and_privacy(self):
        for profile in ("fedora","cachy","m3"):
            data=inv.scan(self.home,profile)
            self.assertTrue({"MCP","Hook","Configuration","Skill"} <= {r["Category"] for r in data})
            self.assertNotIn("private marker",json.dumps(data))
            self.assertNotIn(str(self.home),json.dumps(data))
        self.assertEqual((self.home/".claude/CLAUDE.md").read_text(),"private marker")

    def test_merge_and_repeat(self):
        (self.home/".agents").mkdir()
        (self.home/".agents/skills").symlink_to(self.home/".claude/skills")
        data=inv.scan(self.home,"fedora")
        skills=[r for r in data if r["Category"]=="Skill"]
        self.assertEqual(len(skills),1)
        self.assertIn("codex",skills[0]["Clients"])
        old=[dict(r,id="123",Notes="preserve") for r in data]
        self.assertEqual(inv.plan(data,old,"fedora"),[])
        self.assertEqual(inv.plan([],old,"m3",True),[])
        self.assertEqual(inv.plan([],old,"fedora"),[])
        self.assertRaises(ValueError,inv.plan,data,old+old,"fedora")

    def test_bad_config(self):
        self.write(".claude.json","bad")
        self.assertRaises(ValueError,inv.scan,self.home,"fedora")

    def test_remote_repeat_and_pagination(self):
        from unittest.mock import patch
        db, writes = [], []

        def fake(method,path,payload):
            if path.endswith('/query'):
                i=int(payload.get('start_cursor',0))
                return dict(results=db[i:i+2],has_more=i+2<len(db),next_cursor=str(i+2))
            writes.append(method)
            if method=='POST':
                self.assertEqual(payload['parent']['data_source_id'],inv.SOURCE)
                db.append(dict(id=str(len(db)),properties={'Notes':'manual'}))
                record=db[-1]
            else:
                record=db[int(path.split('/')[-1])]
            for name, v in payload['properties'].items():
                k=next(iter(v))
                value=v[k] if k=='select' else [{'plain_text':t['text']['content']} for t in v[k]]
                record['properties'][name]={'type':k,k:value}

        with patch.object(inv,'request',fake):
            data=inv.scan(self.home,'fedora')
            inv.sync(data,'fedora')
            self.assertFalse(writes)
            inv.sync(data,'fedora',True)
            self.assertEqual(len(writes),len(data))
            writes.clear()
            inv.sync(data,'fedora',True)
            self.assertFalse(writes)
            self.write('.claude/CLAUDE.md','new text')
            inv.sync(inv.scan(self.home,'fedora'),'fedora',True)
            self.assertEqual(writes,['PATCH'])
            self.assertTrue(all(r['properties']['Notes']=='manual' for r in db))

    def test_extra_roots_and_clients(self):
        self.write('.config/agent-inventory/roots.toml','skill_roots=["~/external"]')
        self.write('external/owned/SKILL.md','docs')
        self.write('.codex/config.toml','model="sample"\n[mcp_servers.demo]\ncommand="private marker"')
        self.write('.config/magpie/config.json','private marker')
        self.write('.claude/plugins/installed_plugins.json','{"plugins":{"plugin@market":[]}}')
        self.write('.claude/plugins/known_marketplaces.json','{"market":{}}')
        self.write('.agents/rules/test.md','private marker')
        data=inv.scan(self.home,'fedora')
        self.assertTrue({'owned','sample','demo','Magpie','plugin@market','market','test.md'} <=
                        {r['Component'] for r in data})
        self.assertNotIn("private marker",json.dumps(data))

    def test_marking_and_recovery(self):
        data=inv.scan(self.home,'fedora')
        old=[dict(r,id=str(i)) for i,r in enumerate(data)]
        self.assertRaises(ValueError,inv.plan,[],old,'fedora',True)
        self.assertEqual(inv.plan(data[1:],old,'fedora',True),[('0',{'State':'Missing'})])
        old[0]['State']='Missing'
        self.assertEqual(inv.plan(data,old,'fedora'),[('0',{'State':'Detected'})])

    def test_schedules(self):
        import inventory_schedule as timer
        for platform in ('fedora','cachy','m3'):
            files=timer.render(self.home,platform=='m3',platform,'/usr/bin/python3','/a path/script.py')
            if platform=='m3':
                import plistlib
                config=plistlib.loads(next(iter(files.values())))
                self.assertEqual(config['StartInterval'],21600)
                self.assertIn('/a path/script.py',config['ProgramArguments'])
            else:
                self.assertIn(b'OnUnitActiveSec=6h',b''.join(files.values()))
            self.assertNotIn(b'NOTION_TOKEN',b''.join(files.values()))

    def test_credentials(self):
        from unittest.mock import patch
        with patch.dict(inv.os.environ,{},clear=True):
            self.write('.config/agent-inventory/token','fake')
            token=self.home/'.config/agent-inventory/token'
            token.chmod(0o644)
            self.assertRaises(ValueError,inv.credential,self.home)
            token.chmod(0o600)
            self.assertEqual(inv.credential(self.home),'fake')
