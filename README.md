# bip39-24words

生成 24 个 BIP-39 英文助记词。可输入 0–23 个词作为前缀，留空则全部随机。

## 安装与运行

```bash
python3 -m venv .venv
./.venv/bin/python -m pip install --require-hashes --only-binary=:all: -r requirements.txt
./.venv/bin/python generate24.py
```

输入不回显；自选词用空格或逗号分隔，确认后会在终端按顺序显示补出的词及其原始序号，自选词位置只显示占位符。留空时显示全部 24 词。也可用 `--random` 跳过输入。

生成结束后会显示导入 OKX Wallet 时看到的 EVM 账户地址（缩写，便于导入后核对）：

```
OKX Wallet EVM 地址：0xF278...1cdb
```

地址按 `m/44'/60'/0'/0/0`（passphrase 留空、账户 0、首个地址）派生；只显示前 6 位与后 4 位。

留空时，全部 256 个熵位由系统随机源生成。自选词越多，系统补入的随机位越少；自选词本身不计入程序提供的随机量。校验和正确不代表输入有足够随机性。这个工具生成的是新助记词，不是旧钱包的恢复工具。

不接受命令行传词、管道或输出重定向，不提供明文文件导出。终端记录、截图和录屏仍可能泄露显示内容，`clear` 不保证擦除记录。按顺序离线备份全部 24 词，入金前核对目标钱包恢复出的地址。

## 依赖与校验

`requirements.txt` 是带 SHA-256 哈希的完整锁定（`mnemonic`、`bip-utils` 及其传递依赖），`pip install -r requirements.txt` 会自动校验每个安装包的哈希。

地址派生用 [bip-utils](https://github.com/ebellocchia/bip_utils) 的 BIP-44 实现；`selftest.py` 用已知的 12 词与 24 词 ETH 测试向量交叉验证。

## 测试

```bash
./.venv/bin/python selftest.py
./.venv/bin/python ptytest.py
```

## License


[MIT + NO CLAUDE（MITNC-1.0）](LICENSE)，SPDX：`LicenseRef-MITNC-1.0`。这是源码可用许可，不是标准 MIT。
