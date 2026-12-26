"""Make an offline *review only* installer from a separately reviewed x64 publish tree.
No app execution or downloads. Python >=3.11, NSIS >=3.11. See README.md.
"""
import hashlib, json, os, pathlib, re, shutil, stat, subprocess, sys, tempfile
from pathlib import Path

BASE = Path(__file__).resolve().parent
WEBVIEW = 'Microsoft.Web.WebView2.'
REQUIRED = {'Muse.exe', 'Muse.dll', 'Muse.deps.json', 'Muse.runtimeconfig.json',
            'coreclr.dll', 'hostfxr.dll', 'hostpolicy.dll', 'System.Windows.Forms.dll',
            WEBVIEW + 'Core.dll', WEBVIEW + 'WinForms.dll'}
BAD = re.compile(r'^(?:CON|PRN|AUX|NUL|COM\d|LPT\d)(?:\.|$)|(?:token|password|secret|credential|privatekey)', re.I)
BAD_EXT = {'.env','.key','.pem','.log','.pdb','.pfx','.p12','.db','.sqlite','.bak','.zip'}

def require(ok, reason):
    if not ok:
        raise ValueError(reason)

def x64(file):
    with file.open('rb') as f:
        require(f.read(2)==b'MZ', 'bad PE file')
        f.seek(60)
        offset = int.from_bytes(f.read(4), 'little')
        require(offset >= 64, 'bad PE header')
        f.seek(offset)
        require(f.read(6) == b'PE\0\0\x64\x86', 'not AMD64 PE')

def inspect(tree):
    require(tree.is_dir(), 'missing folder')
    hashes, names = {}, set()
    def visit(path):
        info = path.lstat()
        require(not stat.S_ISLNK(info.st_mode) and not getattr(info,'st_file_attributes',0) & 1024,
                'links/reparse points not allowed')
        if path != tree:
            section = path.name
            require(re.fullmatch(r'[A-Za-z0-9_+@-][A-Za-z0-9_.+@ -]*', section)
                    and not section.endswith(('.', ' ')) and not BAD.search(section)
                    and path.suffix.lower() not in BAD_EXT, 'unexpected name in payload')
            name = path.relative_to(tree).as_posix()
            require(len(name) <= 160 and name.lower() not in names, 'long or colliding name')
            names.add(name.lower())
        if stat.S_ISDIR(info.st_mode):
            for child in sorted(path.iterdir()):
                visit(child)
        else:
            require(stat.S_ISREG(info.st_mode) and info.st_nlink == 1 and info.st_size > 0,
                    'unexpected file type or empty file')
            with path.open('rb') as f:
                hashes[name] = hashlib.file_digest(f,'sha256').hexdigest()
    visit(tree)
    require(REQUIRED <= hashes.keys(), 'incomplete self-contained Windows payload')
    loaders = {'WebView2Loader.dll','runtimes/win-x64/native/WebView2Loader.dll'} & hashes.keys()
    require(loaders, 'x64 WebView2 loader missing')
    for name in sorted(loaders | {'Muse.exe','hostfxr.dll','hostpolicy.dll','coreclr.dll'}):
        x64(tree/name)
    deps = json.loads((tree/'Muse.deps.json').read_text(encoding='utf-8-sig'))
    require(deps['runtimeTarget']['name'].endswith('/win-x64'), 'wrong runtime identifier')
    runtime = json.loads((tree/'Muse.runtimeconfig.json').read_text(encoding='utf-8-sig'))['runtimeOptions']
    versions = {f['name']:f['version'] for f in runtime['includedFrameworks']}
    require(all(versions.get(key,'').startswith('10.0.') for key in
                ['Microsoft.NETCore.App','Microsoft.WindowsDesktop.App']),
            'release hold: supported .NET 10 self-contained Windows Desktop build required')
    return hashes

def build(tree, approved, target, fixture=False):
    require(not target.exists() and not target.is_symlink(), 'output already exists')
    hashes = inspect(tree)
    require(approved == hashes, 'reviewed file set or digest mismatch')
    with tempfile.TemporaryDirectory() as folder:
        wd = Path(folder)
        extract, undo, dirs = [], [], set()
        allowance = max(map(len,hashes)) + len('.partial\\')
        for i,name in enumerate(sorted(hashes)):
            src, item = tree/name, pathlib.PureWindowsPath(name)
            dst = wd/f'item{i}'
            shutil.copyfile(src, dst)
            with dst.open('rb') as f:
                require(hashlib.file_digest(f,'sha256').hexdigest() == hashes[name], 'copy changed')
            dirs.update(str(d) for d in item.parents if str(d)!='.')
            parent = '$7' if str(item.parent)=='.' else '$7\\'+str(item.parent)
            extract += ['ClearErrors', f'SetOutPath "{parent}"', 'IfErrors rollback',
                        f'File "/oname={item.name}" "item{i}"', 'IfErrors rollback',
                        f'IfFileExists "$7\\{item}" +2 0', 'Goto rollback']
            undo.append(f'Delete "$7\\{item}"')
        undo += [f'RMDir "$7\\{d}"' for d in sorted(dirs,key=len,reverse=True)]
        include = (['!define FIXTURE'] if fixture else []) + [f'!define PATH_ALLOWANCE {allowance}',
            '!macro ExtractPayload', *extract, '!macroend', '!macro UndoPayload', *undo, '!macroend']
        (wd/'inputs.nsh').write_text('\n'.join(include)+'\n',encoding='ascii')
        shutil.copyfile(BASE/'setup.nsi',wd/'setup.nsi')
        shutil.copyfile(BASE/'..'/'..'/'..'/'app.ico',wd/'app.ico')
        # Do not import a user's nsisconf or emit payload names to logs.
        flag = '/' if os.name=='nt' else '-'
        result = subprocess.run(['makensis',flag+'NOCONFIG',flag+'WX',flag+'V2','setup.nsi'],
                                cwd=wd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        require(result.returncode==0,'NSIS compile failed')
        data = (wd/'candidate.exe').read_bytes()
        require(data[:2] == b'MZ', 'compiler returned no PE')
        with target.open('xb') as f:
            f.write(data)
        return hashlib.sha256(data).hexdigest()

if __name__=='__main__':
    try:
        if len(sys.argv)==4 and sys.argv[1]=='inventory':
            inventory = inspect(Path(sys.argv[2]))
            with Path(sys.argv[3]).open('x',encoding='ascii') as f:
                json.dump(inventory,f,indent=2,sort_keys=True)
            print('Inventory only. Review each file, source, signing policy and runtime before packaging.')
        elif len(sys.argv)==5 and sys.argv[1]=='package':
            print('Private unsigned candidate SHA-256:', build(Path(sys.argv[2]),
                  json.loads(Path(sys.argv[3]).read_text(encoding='ascii')), Path(sys.argv[4])))
        else:
            sys.exit('Use inventory FOLDER MANIFEST, or package FOLDER MANIFEST OUTFILE')
    except ValueError as err:
        sys.exit('Stopped: '+str(err) if type(err) is ValueError else 'Stopped: bad document')
    except (OSError,KeyError,IndexError,TypeError,AttributeError,subprocess.SubprocessError):
        sys.exit('Stopped: check input format, compiler, disk space and output permissions.')
