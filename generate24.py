#!/usr/bin/env python3
"""可选输入 0~23 个自选 BIP-39 词，其余熵用系统真随机补足 => 合法的 24 词助记词。

前 N 个词占 11N bits，余下 256-11N bits 由 secrets 补足，末词含 SHA-256 校验和。

用法：
  交互输入（不回显）      python generate24.py
  管道                    echo "w1 w2 ... wN" | python generate24.py
  命令行（会进 shell 历史） python generate24.py --words w1 w2 ...
  全随机（0 个词）        python generate24.py --random
  --out PATH              结果写入 0600 文件，而不是打印
"""
import argparse
import getpass
import os
import secrets
import sys

from mnemonic import Mnemonic

TOTAL_BITS = 256                  # 24 词 * 11 bits = 264 = 256 熵 + 8 校验和
MAX_WORDS = TOTAL_BITS // 11      # 23：再多就没有随机位可补了


def parse_words(text):
    for sep in (",", "\uff0c", "\u3000", "\t", "\n"):
        text = text.replace(sep, " ")
    return [w for w in text.split() if w]


def read_words(cleaned, force_random):
    if force_random:
        return []
    if cleaned is not None:
        return parse_words(" ".join(cleaned))
    if sys.stdin.isatty():
        prompt = f"输入你选好的词（0~{MAX_WORDS} 个，空格分隔；直接回车=全部随机生成，输入不回显）: "
        return parse_words(getpass.getpass(prompt))
    return parse_words(sys.stdin.read())


def build(w_self, wordlist):
    n = len(w_self)
    bits_head = "".join(f"{wordlist.index(w):011b}" for w in w_self)
    r = TOTAL_BITS - len(bits_head)
    bits_tail = f"{secrets.randbits(r):0{r}b}" if r else ""
    entropy = int(bits_head + bits_tail, 2).to_bytes(32, "big")
    return entropy, bits_head, bits_tail


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--words", nargs="*", help=f"0~{MAX_WORDS} 个词（会留在 shell 历史，不推荐）")
    ap.add_argument("--random", action="store_true", help="不输入任何词，全随机 24 词")
    ap.add_argument("--out", help="写入该文件（权限 600）而不是打印")
    args = ap.parse_args()

    m = Mnemonic("english")
    wordlist = m.wordlist

    w_self = read_words(args.words, args.random)

    if len(w_self) > MAX_WORDS:
        print(f"最多只能输入 {MAX_WORDS} 个词（253 bits，余下不足 1 词），当前 {len(w_self)} 个", file=sys.stderr)
        return 2
    bad = [w for w in w_self if w not in wordlist]
    if bad:
        print(f'单词 {", ".join(repr(b) for b in bad)} 不在 BIP-39 标准词库中，请核对拼写', file=sys.stderr)
        return 2

    entropy, bits_head, bits_tail = build(w_self, wordlist)
    mnemonic_24 = m.to_mnemonic(entropy)

    # --- 自检 ---
    assert m.check(mnemonic_24), "生成的助记词校验和无效"
    assert m.to_entropy(mnemonic_24) == entropy, "熵与助记词不可逆，生成异常"
    words24 = mnemonic_24.split()
    assert len(words24) == 24
    assert words24[:len(w_self)] == w_self, "自选词位置被改动"
    bits_all = "".join(f"{wordlist.index(w):011b}" for w in words24)
    assert len(bits_all) == 264 and bits_all[:len(bits_head)] == bits_head

    r = len(bits_tail)
    if args.out:
        path = os.path.abspath(os.path.expanduser(args.out))
        fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
        with os.fdopen(fd, "w") as f:
            f.write(" ".join(words24) + "\n")
        os.chmod(path, 0o600)
        print(f"已写入 {path}（权限 600）｜自选 {len(w_self)} 词 + {r} bits 随机熵")
    else:
        print(f"\n======== 完整 24 词（自选 {len(w_self)} 词 + {r} bits 随机）========")
        for idx, word in enumerate(words24, 1):
            mark = "*" if idx <= len(w_self) else " "
            print(f"{mark}{idx:2d}. {word}")
        print("=" * 50)
        print(f"随机熵 {r} bits（被猜下限 2^{r}）；* = 你自选的词，其余为机密随机补足。")
        print("终端 scrollback 留明文：抄纸后 clear，别截图。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
