import os
import pathlib
import subprocess
import sys

import pytest

SCRIPT = pathlib.Path(__file__).resolve().parent.parent / 'run_webui.sh'


@pytest.mark.skipif(os.name == 'nt', reason='run_webui.sh is a POSIX launcher')
@pytest.mark.parametrize('has_bindings', [True, False])
def test_builds_only_when_bindings_do_not_import(tmp_path, has_bindings):
    (tmp_path / 'run_webui.sh').write_bytes(SCRIPT.read_bytes().replace(b'\r\n', b'\n'))
    pkg = tmp_path / 'python_interface'
    pkg.mkdir()
    (pkg / 'web_app.py').write_text('')
    if has_bindings:
        (pkg / 'clma_core.py').write_text('')
    bin_dir = tmp_path / 'bin'
    bin_dir.mkdir()
    for name, body in [('cmake', ''), ('make', ''), ('python3', f'exec {sys.executable} "$@"')]:
        (bin_dir / name).write_text(f'#!/bin/sh\n{body}\n')
        (bin_dir / name).chmod(0o755)

    out = subprocess.run(
        ['bash', str(tmp_path / 'run_webui.sh')], capture_output=True, text=True, check=True,
        env={**os.environ, 'PATH': f'{bin_dir}{os.pathsep}{os.environ["PATH"]}'},
    ).stdout

    assert ('Building Python bindings' in out) is not has_bindings
    assert (tmp_path / 'build').is_dir() is not has_bindings
