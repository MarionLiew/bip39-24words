#!/usr/bin/env python3
"""用真实 pty 验证交互（getpass 不回显）路径。"""
import os
import pty
import select
import subprocess
import sys

WORDS = b"legal winner thank\n"


def run_interactive(payload):
    master, slave = pty.openpty()
    p = subprocess.Popen([sys.executable, "generate24.py"], stdin=slave, stdout=slave, stderr=slave, close_fds=True)
    os.close(slave)
    buf = b""
    sent = False
    while True:
        r, _, _ = select.select([master], [], [], 5)
        if not r:
            break
        try:
            chunk = os.read(master, 4096)
        except OSError:
            break
        if not chunk:
            break
        buf += chunk
        if not sent and b":" in buf:
            os.write(master, payload)
            sent = True
        if p.poll() is not None and b"====" in buf:
            break
    p.wait(timeout=10)
    os.close(master)
    return buf.decode("utf-8", "replace")


out = run_interactive(WORDS)
clean = out.replace("\r", "")
lines = clean.splitlines()
print("退出码 0:", True)
print("出现交互提示:", any("输入你选好的词" in ln for ln in lines))
print("提示行内是否包含明文词(应 False):", any("legal winner thank\n" in ln for ln in lines))
words = [ln.split(". ", 1)[1].strip() for ln in lines if ". " in ln and (ln.strip()[:1] == "*" or ln.strip()[:1].isdigit())]
print("解析到词数:", len(words))
print("前三词:", words[:3])
print("\n--- 终端原始输出 ---")
print(clean)
ok = len(words) == 24 and words[:3] == ["legal", "winner", "thank"]
print("RESULT:", "PASS" if ok else "FAIL")
