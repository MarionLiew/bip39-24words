# bip39-24words

生成 24 个 BIP-39 英文助记词。可输入 0–23 个词作为前缀，留空则全部随机。

## 安装与运行

```bash
python3 -m venv .venv
./.venv/bin/python -m pip install --require-hashes --only-binary=:all: -r requirements.txt
./.venv/bin/python generate24.py
```

输入不回显；自选词用空格或逗号分隔，确认后会在终端按顺序显示补出的词及其原始序号，自选词位置只显示占位符。留空时显示全部 24 词。也可用 `--random` 跳过输入。

生成结束后会给出常用钱包在标准路径下的首个收款地址，便于导入后逐行核对（passphrase 留空、账户 0、地址索引 0）：

```
地址核对（passphrase 留空，账户 0，首个收款地址）
  BTC Legacy   P2PKH    m/44'/0'/0'/0/0   1KBdbBJRVYffWHWWZ1moECfdVBSEnDpLHi
  BTC Nested   P2SH     m/49'/0'/0'/0/0   3D9piUVfmbS7UzNsFYad9YRmGjuEshvrWH
  BTC SegWit   Bech32   m/84'/0'/0'/0/0   bc1qzmtrqsfuaf6l6kkcsseumq26ukaphfj9skkug6
  BTC Taproot  Bech32m  m/86'/0'/0'/0/0   bc1p68a8a3vuv2cxzs7e2gjc5v3qy3zdnfaxwftyqe9k9nquvm6r4w2ssldtzp
  ETH          ERC-20   m/44'/60'/0'/0/0  0xF278cF59F82eDcf871d630F28EcC8056f25C1cdb
```

不同钱包默认使用的路径和地址标准不同，导入后按标准找对应那一行比对；你的钱包如果账户/索引不是 0，用路径列对照它的设置。

留空时，全部 256 个熵位由系统随机源生成。自选词越多，系统补入的随机位越少；自选词本身不计入程序提供的随机量。校验和正确不代表输入有足够随机性。这个工具生成的是新助记词，不是旧钱包的恢复工具。

不接受命令行传词、管道或输出重定向，不提供明文文件导出。终端记录、截图和录屏仍可能泄露显示内容，`clear` 不保证擦除记录。按顺序离线备份全部 24 词，入金前核对目标钱包恢复出的地址。

## 依赖与校验

`requirements.txt` 是带 SHA-256 哈希的完整锁定（`mnemonic`、`bip-utils` 及其传递依赖），`pip install -r requirements.txt` 会自动校验每个安装包的哈希。

地址派生用 [bip-utils](https://github.com/ebellocchia/bip_utils) 的 BIP-44/49/84/86 实现；`selftest.py` 用 BIP-84/BIP-86 规范里的公开测试向量和已知的 12 词 BIP-44/49/ETH 向量交叉验证。

## 测试

```bash
./.venv/bin/python selftest.py
./.venv/bin/python ptytest.py
```

## License


[MIT + NO CLAUDE（MITNC-1.0）](LICENSE)，SPDX：`LicenseRef-MITNC-1.0`。这是源码可用许可，不是标准 MIT。
