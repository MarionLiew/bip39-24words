#!/usr/bin/env python3
"""独立验证 generate24.py：自己按 BIP-39 算 SHA-256 校验和，覆盖 0/1/12/23 词与越界输入。"""
import hashlib
import subprocess
import sys

# 用 mnemonic 库只拿标准词表，校验逻辑自己写
from mnemonic import Mnemonic

WORDLIST = Mnemonic("english").wordlist
IDX = {w: i for i, w in enumerate(WORDLIST)}


def run(words=None, args=()):
    """words=None -> 关闭 stdin；否则用空格拼接喂进去。"""
    r = subprocess.run(
        [sys.executable, "generate24.py", *args],
        input=(words if isinstance(words, str) else " ".join(words)) if words is not None else "",
        capture_output=True, text=True,
    )
    out = []
    for ln in r.stdout.splitlines():
        s = ln.strip()
        if ". " in s and (s[:1] == "*" or s[:1].isdigit()):
            out.append(s.split(". ", 1)[1].strip())
    return r, out


def check(words):
    """返回 (bits, 末词校验和位, 独立计算的校验和位)。"""
    assert len(words) == 24, f"词数 {len(words)}"
    for w in words:
        assert w in IDX, f"非词表词 {w}"
    bits = "".join(f"{IDX[w]:011b}" for w in words)
    assert len(bits) == 264
    ent, cs = bits[:256], bits[256:]
    digest = hashlib.sha256(int(ent, 2).to_bytes(32, "big")).digest()
    return bits, cs, f"{digest[0]:08b}"


results = []


def case(label, words, args=()):
    r, out = run(words, args)
    assert r.returncode == 0, f"{label}: 退出码 {r.returncode} {r.stderr}"
    bits, cs, expect = check(out)
    head = "".join(f"{IDX[w]:011b}" for w in words) if words else ""
    prefix_ok = bits[:len(head)] == head
    order_ok = out[:len(words)] == list(words)
    ok = cs == expect and prefix_ok and order_ok
    print(f"{label:24s} 自选{len(words):2d}词 校验和{cs}=={expect} 前缀={prefix_ok} 顺序={order_ok} -> {'PASS' if ok else 'FAIL'}")
    results.append(ok)
    return out


case("0 词 --random", [], ["--random"])
case("0 词 空 stdin", [])
case("1 词", ["legal"])
case("3 词", ["legal", "winner", "thank"])
case("12 词", "legal winner thank year wave sausage worth useful legal winner thank yellow".split())
out23 = case("23 词", WORDLIST[:23])

# 23 词时随机只剩 3 bits -> 末词只能落在 8 个值上
last_candidates = set()
for probe in range(64):
    r, out = run(WORDLIST[:23])
    last_candidates.add(out[-1])
print(f"23 词模式末词去重后 {len(last_candidates)} 个候选（理论 <=8）:", len(last_candidates) <= 8)
results.append(len(last_candidates) <= 8)

r, _ = run(WORDLIST[:24])
print(f"24 词越界: 退出码 {r.returncode} | {r.stderr.strip()}")
results.append(r.returncode == 2)

r, _ = run(["legal", "notaword"])
print(f"非法词: 退出码 {r.returncode} | {r.stderr.strip()}")
results.append(r.returncode == 2)

_, a = run([], ["--random"])
_, b = run([], ["--random"])
print("两次全随机不同:", a != b)
results.append(a != b)

_, c = run("legal, winner，thank")
print("逗号/全角分隔解析:", c[:3])
results.append(c[:3] == ["legal", "winner", "thank"])

print("\nRESULT:", "PASS" if all(results) else "FAIL")
