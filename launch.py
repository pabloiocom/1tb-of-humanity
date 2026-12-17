"""Start an offline session from a built library."""
import hashlib
import json
from pathlib import Path
import platform
import subprocess
import sys
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parent


def checked(suffix):
    item = next((x for x in json.loads((ROOT / 'library.json').read_text())
                 if x['path'].endswith(suffix)), None)
    if not item:
        sys.exit('Pack missing. See READ ME FIRST.txt.')
    p = ROOT / item['path']
    if not p.is_file() or p.stat().st_size != item['bytes']:
        sys.exit('Missing or incomplete file: ' + p.name)
    if not suffix.endswith('.gguf'):
        with p.open('rb') as f:
            if hashlib.file_digest(f, 'sha256').hexdigest() != item['sha256']:
                sys.exit('Software check failed: ' + p.name)
    return p


def run(mode):
    if sys.platform != 'darwin' or platform.machine() != 'arm64' or sys.version_info < (3, 11):
        sys.exit('Use native Python 3.11+ on an Apple Silicon Mac.')
    with tempfile.TemporaryDirectory() as tmp:
        bundle = checked('macos-arm64.tar.gz')
        subprocess.run(['/usr/bin/tar', '-xzf', str(bundle), '-C', tmp], check=True)
        runner = Path(tmp) / 'llama-b13171' / 'llama-cli'
        if mode == 'wiki':
            with zipfile.ZipFile(checked('.whl')) as wheel:
                wheel.extractall(tmp)
            return subprocess.call([sys.executable, '-I', str(ROOT / 'ask_wiki.py'),
                                    str(runner), tmp], cwd=ROOT)
        small = mode == 'chat'
        weights = checked('0.8B-Q4_K_M.gguf' if small else '-9B-Q4_K_M.gguf')
        print('Loading offline chat. Type /exit to finish.', flush=True)
        cmd = [str(runner), '--offline', '-m', str(weights), '-c', '4096',
               '--reasoning', 'off', '--no-warmup']
        if small:
            cmd.extend(['-ngl', '0', '-t', '3', '-b', '96', '-ub', '96'])
        return subprocess.call(cmd, cwd=ROOT)


if __name__ == '__main__':
    sys.exit(run(sys.argv[1]))
