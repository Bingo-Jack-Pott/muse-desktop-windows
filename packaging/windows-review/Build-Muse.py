"""Validate and package only a separately approved Muse x64 publish folder.
Requires Python 3.11+ and Inno Setup 6.3+. Never runs the app or artifact.
"""
import argparse
import hashlib
import json
import os
import re
import shutil
import stat
import subprocess
import tempfile
from pathlib import Path, PureWindowsPath

SOURCE = Path(__file__).resolve().with_name('Muse.iss')
REQUIRED = {
    'Muse.exe', 'Muse.dll', 'Muse.deps.json', 'Muse.runtimeconfig.json',
    'hostfxr.dll', 'hostpolicy.dll', 'coreclr.dll', 'System.Windows.Forms.dll',
    'Microsoft.Web.WebView2.Core.dll', 'Microsoft.Web.WebView2.WinForms.dll',
}
LOADERS = {'WebView2Loader.dll', 'runtimes/win-x64/native/WebView2Loader.dll'}
PE_AMD64 = b'PE\0\0\x64\x86'
NET10_MIN_PATCH = 16  # Microsoft current security patch when reviewed, Dec 16 2026.
NAME = re.compile(r'[A-Za-z0-9_+@-][A-Za-z0-9_.+@ -]*')
BANNED = re.compile(r'^(?:CON|PRN|AUX|NUL|COM\d|LPT\d)(?:\.|$)|token|credential|secret|password|privatekey', re.I)
BANNED_EXT = {'.env', '.key', '.pem', '.log', '.pdb', '.pfx', '.p12', '.sqlite', '.db', '.bak', '.zip'}

class ReviewError(Exception):
    pass

def require(condition, message):
    if not condition:
        raise ReviewError(message)

def sha256(file):
    with file.open('rb') as src:
        return hashlib.file_digest(src, 'sha256').hexdigest()

def pe(file, expected):
    with file.open('rb') as buf:
        require(buf.read(2) == b'MZ', 'Missing Windows executable header.')
        buf.seek(60)
        offset = int.from_bytes(buf.read(4), 'little')
        require(offset >= 64, 'Malformed executable header.')
        buf.seek(offset)
        require(buf.read(len(expected)) == expected, 'Unexpected Windows executable architecture.')

def check_content(tree, files):
    require(REQUIRED <= files.keys(), 'Missing files from the self-contained Muse Desktop payload.')
    loaders = LOADERS & files.keys()
    require(loaders, 'Missing x64 WebView2 loader.')
    for name in sorted(loaders | {'Muse.exe', 'hostfxr.dll', 'hostpolicy.dll', 'coreclr.dll'}):
        pe(tree/name, PE_AMD64)
    target = json.loads((tree/'Muse.deps.json').read_text(encoding='utf-8-sig'))['runtimeTarget']['name']
    require(target.endswith('/win-x64'), 'Expected the native win-x64 runtime identifier.')
    runtime = json.loads((tree/'Muse.runtimeconfig.json').read_text(encoding='utf-8-sig'))['runtimeOptions']
    versions = {item['name']: item['version'] for item in runtime['includedFrameworks']}
    for name in ('Microsoft.NETCore.App', 'Microsoft.WindowsDesktop.App'):
        match = re.fullmatch(r'10\.0\.(\d+)', versions.get(name, ''))
        require(match and int(match[1]) >= NET10_MIN_PATCH,
                'Release hold: unsupported or out-of-date self-contained .NET 10 Desktop payload.')
    require(versions['Microsoft.NETCore.App'] == versions['Microsoft.WindowsDesktop.App'],
            'Bundled Desktop and core runtime patches must match.')

def inventory(tree):
    require(tree.is_dir(), 'Missing publish folder.')
    files, looked_at = {}, set()
    def visit(entry):
        info = entry.lstat()
        require(not stat.S_ISLNK(info.st_mode) and not (getattr(info,'st_file_attributes',0) & 1024),
                'Payload may not contain links or reparse points.')
        if entry != tree:
            require(NAME.fullmatch(entry.name) and not BANNED.search(entry.name)
                    and not entry.name.endswith(('.', ' ')) and entry.suffix.lower() not in BANNED_EXT,
                    'A payload name is not approved for packaging.')
            name = entry.relative_to(tree).as_posix()
            require(len(name) <= 145 and name.casefold() not in looked_at, 'Long or colliding names.')
            looked_at.add(name.casefold())
        if stat.S_ISDIR(info.st_mode):
            for child in sorted(entry.iterdir()):
                visit(child)
        else:
            require(stat.S_ISREG(info.st_mode) and info.st_nlink == 1 and info.st_size > 0,
                    'Payload has an empty, linked, or special file.')
            files[name] = sha256(entry)
    visit(tree)
    check_content(tree, files)
    return files

def lines_for(tree, files, work):
    rows = []
    for index, name in enumerate(sorted(files)):
        dest = work/f'item{index}'
        shutil.copyfile(tree/name, dest)
        require(sha256(dest) == files[name], 'Payload changed during copying.')
        original = PureWindowsPath(name)
        parent = '{app}' if str(original.parent) == '.' else '{app}\\'+str(original.parent)
        rows.append(f'Source: "{dest.name}"; DestDir: "{parent}"; DestName: "{original.name}"')
    return rows

def package(tree, reviewed, license, compiler, output):
    require(os.name == 'nt', 'Compile with native Inno Setup on a Windows build VM.')
    require(compiler.is_file(), 'Verified ISCC.exe must be supplied by the maintainer.')
    require(license.is_file() and license.stat().st_size > 0, 'Include a reviewed upstream license file.')
    require(not output.exists() and not output.is_symlink(), 'Output already exists.')
    files = inventory(tree)
    require(reviewed == files, 'Publish folder does not match the approved manifest.')
    with tempfile.TemporaryDirectory() as scratch:
        work = Path(scratch)
        (work/'reviewed-files.iss').write_text('\r\n'.join(lines_for(tree, files, work))+'\r\n', encoding='ascii')
        shutil.copyfile(SOURCE, work/'Muse.iss')
        shutil.copyfile(license, work/'payload-license.txt')
        proc = subprocess.run([str(compiler.resolve()), '/DReviewedPayload=1', '/Qp', 'Muse.iss'],
                              cwd=work, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, check=False)
        require(proc.returncode == 0, f'Inno Setup failed (exit {proc.returncode}); no package copied.')
        made = work/'Muse-Review-x64.exe'
        pe(made, b'PE\0\0')  # Setup's own executable need not be AMD64.
        with made.open('rb') as source, output.open('xb') as target:
            shutil.copyfileobj(source, target)
        return sha256(output)

def main():
    args = argparse.ArgumentParser(description=__doc__)
    modes = args.add_subparsers(dest='mode', required=True)
    record = modes.add_parser('inventory')
    record.add_argument('publish', type=Path)
    record.add_argument('manifest', type=Path)
    build = modes.add_parser('package')
    for name in ('publish','manifest','license','compiler','output'):
        build.add_argument(name, type=Path)
    a = args.parse_args()
    try:
        if a.mode == 'inventory':
            files = inventory(a.publish)
            with a.manifest.open('x', encoding='ascii') as manifest:
                json.dump(files, manifest, sort_keys=True, indent=2)
            print('File inventory saved. This is not proof of provenance or permission to package.')
        else:
            require(a.output.suffix.lower() == '.exe', 'Use an .exe output name.')
            reviewed = json.loads(a.manifest.read_text(encoding='ascii'))
            print('Private unsigned candidate SHA-256:', package(a.publish, reviewed, a.license, a.compiler, a.output))
    except ReviewError as err:
        raise SystemExit(str(err)) from None
    except (OSError, ValueError, KeyError, TypeError, IndexError, AttributeError,
            subprocess.SubprocessError):
        raise SystemExit('Stopped: verify disk access, file formats and compiler. No app was run.') from None

if __name__ == '__main__':
    main()
