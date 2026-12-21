#!/usr/bin/env python3
"""可选输入 0~23 个自选 BIP-39 词，其余熵用系统真随机补足 => 合法的 24 词助记词。

前 N 个词占 11N bits，余下 256-11N bits 由 secrets 补足，末词含 SHA-256 校验和。

用法：交互输入，回车留空即全随机；--random 跳过输入。
"""
import argparse
import getpass
import warnings
import secrets
import sys

from mnemonic import Mnemonic

from addresses import derive_addresses

TOTAL_BITS = 256                  # 24 词 * 11 bits = 264 = 256 熵 + 8 校验和
MAX_WORDS = TOTAL_BITS // 11      # 23：再多就没有随机位可补了


def parse_words(text):
    for sep in (",", "\uff0c", "\u3000", "\t", "\n"):
        text = text.replace(sep, " ")
    return [w for w in text.split() if w]


def read_words(force_random):
    if force_random:
        return []
    prompt = f"输入自选词（0~{MAX_WORDS} 个，用空格或中英文逗号分隔；输入不回显；直接回车则全随机）: "
    with warnings.catch_warnings():
        warnings.simplefilter("error", getpass.GetPassWarning)
        return parse_words(getpass.getpass(prompt).lower())


def build(w_self, wordlist):
    n = len(w_self)
    bits_head = "".join(f"{wordlist.index(w):011b}" for w in w_self)
    r = TOTAL_BITS - len(bits_head)
    bits_tail = f"{secrets.randbits(r):0{r}b}" if r else ""
    entropy = int(bits_head + bits_tail, 2).to_bytes(32, "big")
    return entropy, bits_head, bits_tail


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--random", action="store_true", help="跳过输入，全随机生成")
    args = ap.parse_args()
    if not all(stream.isatty() for stream in (sys.stdin, sys.stdout, sys.stderr)):
        ap.error("请在本机交互终端运行，不支持管道或重定向")

    m = Mnemonic("english")
    wordlist = m.wordlist

    try:
        w_self = read_words(args.random)
    except (getpass.GetPassWarning, EOFError, OSError, KeyboardInterrupt):
        print("无法安全读取输入或已取消，未生成助记词。", file=sys.stderr)
        return 2

    if len(w_self) > MAX_WORDS:
        print(f"最多只能输入 {MAX_WORDS} 个词（253 bits，余下不足 1 词），当前 {len(w_self)} 个", file=sys.stderr)
        return 2
    bad = [str(i) for i, w in enumerate(w_self, 1) if w not in wordlist]
    if bad:
        print(f"第 {', '.join(bad)} 个词不在 BIP-39 英文词库中", file=sys.stderr)
        return 2
    if w_self:
        print(f"自选 {len(w_self)} 个词；系统将补入 {TOTAL_BITS - 11 * len(w_self)} 个随机比特。自选词不计入这项随机量。", file=sys.stderr)
        try:
            if input("确认生成并在当前终端显示？[y/N] ").strip().lower() != "y":
                return 1
        except (EOFError, KeyboardInterrupt):
            return 1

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

    print("\n24 词助记词（自选词不显示）" if w_self else "\n完整 24 词助记词")
    for idx, word in enumerate(words24, 1):
        shown = "[自选词已隐藏]" if idx <= len(w_self) else word
        print(f"{idx:2d}. {shown}")
    print("\n地址核对（passphrase 留空，账户 0，首个收款地址）")
    for name, kind, path, address in derive_addresses(mnemonic_24):
        print(f"  {name:<12} {kind:<8} {path:<18} {address}")
    print("导入钱包后对照对应标准那一行的地址；钱包默认路径不同的，用路径列比对。")
    print("请按顺序离线备份并核对全部 24 词。")
    if sys.platform == "darwin":
        print("若用的是 macOS 自带的「终端」：核对后按 ⌘K 清除滚动记录，再按 ⌘W 关闭当前标签页。")
    else:
        print("核对后，使用终端的「清除滚动记录」功能，再关闭当前标签页。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
