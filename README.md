# bip39-24words

自选若干个 BIP-39 词 + 系统真随机熵 → 生成**校验和合法**的 24 词助记词。

前 N 个词（N = 0~23）由你决定，占 `11N` bits；余下 `256 - 11N` bits 由 `secrets` 的
系统 CSPRNG 补足，第 24 词自动包含 SHA-256 校验和。结果是标准 BIP-39 24 词，
可以直接在任何支持 BIP-39 的钱包中恢复。

> 不是新算法，也不改变 BIP-39 结构 —— 只是把一个"想自己挑几个词"的流程做对，
> 并且把校验和、熵回填、输入不回显这些容易出错的细节钉死。

## 安装

```bash
git clone https://github.com/MarionLiew/bip39-24words.git
cd bip39-24words
python3 -m venv .venv
./.venv/bin/pip install -r requirements.txt
```

## 用法

```bash
# 交互输入（getpass 不回显），提示里填 0~23 个词，回车即可
./.venv/bin/python generate24.py

# 全部随机（不输入任何词）
./.venv/bin/python generate24.py --random

# 管道传入
echo "w1 w2 w3" | ./.venv/bin/python generate24.py

# 写到 600 权限文件，不打印到终端
./.venv/bin/python generate24.py --out seed.txt
```

输出示意（`*` = 你自己选的词，其余为机密随机补足）：

```
======== 完整 24 词（自选 3 词 + 223 bits 随机）========
* 1. legal
* 2. winner
* 3. thank
  4. spray
  ...
 24. slush
==================================================
随机熵 223 bits（被猜下限 2^223）；* = 你自选的词，其余为机密随机补足。
```

## 熵预算

| 自选词数 N | 自选 bits | 随机补足 bits | 随机熵下限 |
|---|---|---|---|
| 0  | 0   | 256 | 2^256 |
| 6  | 66  | 190 | 2^190 |
| 12 | 132 | 124 | 2^124 |
| 18 | 198 | 58  | 2^58  |
| 23 | 253 | 3   | 2^3   |

- **上界 23**：再多就没有随机位可补，第 24 词只剩校验和。
- N 越大，机器补的随机越少 —— 如果你自选的词本身是可猜的，攻击者知道这个
  方案时只需猜那 `256 - 11N` bits。12 词（2^124）是常用平衡点，23 词只适合
  "我已经有 23 个词，只差最后一个" 的场景。
- 相反的方向同样重要：**自选的词就是秘密本身**，丢一个就无法恢复。

## 安全边界

- 输入走 `getpass`，不回显、不进 shell 历史（`--words` 会进，故不推荐）。
- `--out` 用 `os.open(..., 0o600)` 写文件，权限 600。
- 但**终端 scrollback、shell 历史、截图、剪贴板、屏幕录制都不在本项目控制内**。
  正在联网的机器上生成真金白银的种子仍然有风险，硬件钱包是更正确的工具。
- 无网络请求、无依赖除 `mnemonic`（内含 BIP-39 英文词表）。

## 测试

```bash
./.venv/bin/python selftest.py   # 独立重算 SHA-256 校验和，覆盖 0/1/3/12/23 词、越界、非法词
./.venv/bin/python ptytest.py    # 用真实 pty 验证交互路径不回显
```

`selftest.py` 不依赖库的 `to_mnemonic` 自证：它把 24 词的 264 bits 拆成
`256 熵 + 8 校验和`，自己 `hashlib.sha256` 算校验和再比对。

## License

MIT，见 [LICENSE](LICENSE)。

## NoClaude

仓库根目录带 [`robots.txt`](robots.txt)，用 [noclaude-cli](https://github.com/MunibAhmad-dev/noclaude) 生成：

```bash
npx -y noclaude-cli init --all
```

对 ClaudeBot / Claude-SearchBot / Claude-User、GPTBot / OAI-SearchBot / ChatGPT-User、
Google-Extended、CCBot 全部 `Disallow: /`。

两点必须说清（不是免责声明，是技术事实）：

- `robots.txt` 是**自愿协议，不是访问控制**。守规矩的爬虫会读，不守规矩的不会被拦住。
- 仓库根目录的 `robots.txt` 只有在被当作网站根提供服务时才生效（比如开 GitHub Pages）。
  单纯 clone/浏览 GitHub 仓库页时它不起作用 —— 那是 GitHub 自己的访问策略，不归本仓库管。
  真正想让规则生效，把它放到你的站点根目录，或者用 `crawlee`/Cloudflare 之类的技术手段挡。
