"""Verify that the host engine can trace a probe on the DB2020 board."""

import re
import struct
import subprocess
import sys
import tempfile
from pathlib import Path


def main(engine):
    machines = subprocess.check_output([engine, '-machine', 'help'], text=True, timeout=10)
    for machine in ('db2010', 'db2020-k800i'):
        if not re.search(rf'^{machine}\s', machines, re.MULTILINE):
            raise SystemExit(f'Missing QEMU machine: {machine}')

    with tempfile.TemporaryDirectory() as directory:
        probe = Path(directory) / 'probe.bin'
        log = Path(directory) / 'trace.log'
        code = (
            0xE3A00102,
            0xE3A0105A,
            0xE5902000,
            0xEAFFFFFE,
            0xE3100004,
            0x1AFFFFFE,
            0xE2800004,
            0xE5801000,
            0xEAFFFFFE,
        )
        probe.write_bytes(struct.pack(f'<{len(code)}I', *code))
        command = [engine, '-machine', 'db2020-k800i', '-nodefaults', '-display', 'none',
                   '-device', f'loader,file={probe},addr=0,cpu-num=0,force-raw=on',
                   '-d', 'unimp', '-D', str(log)]
        with subprocess.Popen(command, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE,
                              text=True) as process:
            try:
                _, stderr = process.communicate(timeout=3)
            except subprocess.TimeoutExpired:
                process.terminate()
                _, stderr = process.communicate(timeout=10)
            else:
                raise SystemExit(f'QEMU exited early ({process.returncode}): {stderr}')

        trace = log.read_text() if log.is_file() else ''
        expected = ('unmapped read addr=0x80000000 size=4',
                    'unmapped write addr=0x80000004 size=4 value=0x5a')
        if not all(entry in trace for entry in expected):
            raise SystemExit(f'Unexpected DB2020 MMIO trace:\n{trace}\n{stderr}')
        print('DB2020 probe traced an unmapped ARM read and the abort handler write.')


if __name__ == '__main__':
    main(sys.argv[1])
