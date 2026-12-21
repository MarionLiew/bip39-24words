import os
import pty
import re
import select
import subprocess
import sys
import time
import unittest

class Tests(unittest.TestCase):
    def run_cli(self, payload, confirm=False):
        master, slave = pty.openpty()
        with subprocess.Popen([sys.executable, 'generate24.py'], stdin=slave, stdout=slave, stderr=slave) as proc:
            os.close(slave)
            data = b''
            sent = confirmed = False
            try:
                deadline = time.monotonic() + 5
                while time.monotonic() < deadline:
                    if not select.select([master], [], [], 0.1)[0]:
                        if proc.poll() is not None:
                            break
                        continue
                    try:
                        chunk = os.read(master, 4096)
                    except OSError:
                        break
                    if not chunk:
                        break
                    data += chunk
                    if not sent and b': ' in data:
                        os.write(master, payload + b'\n')
                        sent = True
                    if confirm and not confirmed and b'[y/N] ' in data:
                        os.write(master, b'y\n')
                        confirmed = True
                code = proc.wait(timeout=1)
            finally:
                if proc.poll() is None:
                    proc.kill()
                os.close(master)
        return code, data

    def test_prefix(self):
        code, data = self.run_cli(b'legal winner thank', confirm=True)
        words = re.findall(rb'^\*?\s*\d+\. (\w+)', data, re.M)
        self.assertEqual(code, 0)
        self.assertEqual(len(words), 21)
        self.assertEqual(data.count("[自选词已隐藏]".encode()), 3)
        self.assertFalse(re.search(rb"^\s*[123]\. \w+", data, re.M))
        self.assertFalse(b'legal winner thank' in data)

    def test_blank(self):
        code, data = self.run_cli(b'')
        self.assertEqual(code, 0)
        self.assertEqual(len(re.findall(rb'^ *\d+\. ', data, re.M)), 24)

    def test_evm_address_shown_short(self):
        code, data = self.run_cli(b"")
        self.assertEqual(code, 0)
        line = [ln for ln in data.decode().splitlines() if "OKX Wallet" in ln][0]
        shown = line.split("：")[-1].strip()
        self.assertRegex(shown, r"^0x[0-9a-fA-F]{4}\.\.\.[0-9a-fA-F]{4}$")
        self.assertNotIn(b"bc1q", data)
        self.assertEqual(data.count(b"0x"), 1)

    def test_invalid(self):
        code, data = self.run_cli(b'notaword')
        self.assertEqual(code, 2)
        self.assertFalse(b'notaword' in data)

    def test_pipe_refused(self):
        result = subprocess.run([sys.executable, 'generate24.py', '--random'], capture_output=True)
        self.assertEqual(result.returncode, 2)
        self.assertFalse(result.stdout)

if __name__ == '__main__':
    unittest.main()
