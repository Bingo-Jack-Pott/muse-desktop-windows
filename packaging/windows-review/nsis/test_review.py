"""No real app. Synthetic compiler input, discarded after test. Never run output."""
import hashlib, json, pathlib, sys, tempfile, unittest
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

    def test_valid_inventory_hashes(self):
        self.assertTrue(REQUIRED <= self.reviewed.keys())
        self.assertEqual(self.reviewed['Muse.dll'], hashlib.sha256((self.tree/'Muse.dll').read_bytes()).hexdigest())

    def test_reject_empty_payload_file(self):
        (self.tree/'Muse.dll').write_bytes(b'')
        with self.assertRaisesRegex(ValueError, 'unexpected file type or empty file'):
            inspect(self.tree)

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
    if sys.argv[1:] == ['--unit-only']:
        # CI builds the app but does not need NSIS to verify the packaging guards.
        # The existing synthetic compiler test remains a separate release gate.
        print('Unit checks only; synthetic NSIS compile requires the release test command.', flush=True)
        names = [name for name in unittest.defaultTestLoader.getTestCaseNames(Tests)
                 if name != 'test_compile_fixture']
        result = unittest.TextTestRunner(verbosity=2).run(
            unittest.TestSuite(Tests(name) for name in names))
        # Refuse an empty or all-skipped suite; one symlink test may skip on Windows.
        sys.exit(0 if result.wasSuccessful() and result.testsRun - len(result.skipped) > 0 else 1)
    unittest.main(verbosity=2)
