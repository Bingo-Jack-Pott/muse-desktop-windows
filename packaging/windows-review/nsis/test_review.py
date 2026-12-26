"""No real app. Synthetic compiler input, discarded after test. Never run output."""
import hashlib, json, pathlib, tempfile, unittest
from build_review import REQUIRED, inspect, build

class Tests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = pathlib.Path(tmp.name)
        self.tree = self.root/'synthetic'
        self.tree.mkdir()
        self.out = self.root/'synthetic-not-an-app.exe'
        header = b'MZ' + bytes(58) + (64).to_bytes(4,'little') + b'PE\0\0\x64\x86'
        for name in REQUIRED | {'WebView2Loader.dll','nested/demo file.dll','x/y/z.dll'}:
            path = self.tree/name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(header)
        (self.tree/'Muse.deps.json').write_text('{"runtimeTarget":{"name":"fake/win-x64"}}')
        self.runtime('10.0.16')
        self.reviewed = inspect(self.tree)

    def runtime(self,v):
        payload = {'runtimeOptions':{'includedFrameworks':[{'name':k,'version':v}
                   for k in ('Microsoft.NETCore.App','Microsoft.WindowsDesktop.App')]}}
        (self.tree/'Muse.runtimeconfig.json').write_text(json.dumps(payload))

    def test_compile_fixture(self):
        digest = build(self.tree,self.reviewed,self.out,fixture=True)
        data = self.out.read_bytes()
        self.assertEqual(digest,hashlib.sha256(data).hexdigest())
        pe = int.from_bytes(data[60:64],'little')
        self.assertEqual(data[pe:pe+4],b'PE\0\0')
        print('NSIS synthetic compile only: PE header OK,',len(data),'bytes. No app. Not executed.')

    def test_reject_arm64(self):
        path = self.tree/'Muse.exe'
        path.write_bytes(path.read_bytes()[:-2]+b'\x64\xaa')
        self.assertRaises(ValueError,inspect,self.tree)

    def test_missing_loader(self):
        (self.tree/'WebView2Loader.dll').rename(self.tree/'other.dll')
        self.assertRaises(ValueError,inspect,self.tree)

    def test_no_overwrite(self):
        self.out.write_bytes(b'keep')
        self.assertRaises(ValueError,build,self.tree,self.reviewed,self.out,True)
        self.assertEqual(self.out.read_bytes(),b'keep')

    def test_no_net8(self):
        self.runtime('8.0.34')
        self.assertRaises(ValueError,inspect,self.tree)

    def test_no_changed_or_extra_files(self):
        for name in ('unexpected.dll','Muse.dll'):
            (self.tree/name).write_bytes(b'modified')
            self.assertRaises(ValueError,build,self.tree,self.reviewed,self.out,True)
            self.assertFalse(self.out.exists())
            if name == 'unexpected.dll':
                (self.tree/name).rename(self.root/'excluded.dll')

    def test_disallow_suspicious_names(self):
        for i,name in enumerate(['owner-token.txt','account.pfx','.env','a$.dll','bridge.log']):
            p = self.tree/name
            p.write_bytes(b'fixture')
            self.assertRaises(ValueError,inspect,self.tree)
            p.rename(self.root/str(i))

    def test_wrong_rid(self):
        (self.tree/'Muse.deps.json').write_text('{"runtimeTarget":{"name":"fake/win-arm64"}}')
        self.assertRaises(ValueError,inspect,self.tree)

    def test_reject_symlinks(self):
        try:
            (self.tree/'alias.dll').symlink_to(self.tree/'Muse.dll')
        except OSError:
            self.skipTest('symlink creation unavailable')
        self.assertRaises(ValueError,inspect,self.tree)

if __name__=='__main__':
    unittest.main(verbosity=2)
