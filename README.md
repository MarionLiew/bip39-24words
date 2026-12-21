# bip39-24words

生成 24 个 BIP-39 英文助记词。可输入 0–23 个词作为前缀，留空则全部随机。

## 安装与运行

```bash
python3 -m venv .venv
./.venv/bin/python -m pip install --require-hashes --only-binary=:all: -r requirements.txt
./.venv/bin/python generate24.py
```

输入不回显；自选词用空格或逗号分隔，确认后会显示补出的词及其原始序号，自选词位置只显示占位符。留空时显示全部 24 词。也可用 `--random` 跳过输入。

留空时，全部 256 个熵位由系统随机源生成。自选词越多，系统补入的随机位越少；自选词本身不计入程序提供的随机量。校验和正确不代表输入有足够随机性。这个工具生成的是新助记词，不是旧钱包的恢复工具。

不接受命令行传词、管道或输出重定向，不提供明文文件导出。终端记录、截图和录屏仍可能泄露显示内容，`clear` 不保证擦除记录。按顺序离线备份全部 24 词，入金前核对目标钱包恢复出的地址。

## 测试

```bash
./.venv/bin/python selftest.py
./.venv/bin/python ptytest.py
```

## License


[MIT + NO CLAUDE（MITNC-1.0）](LICENSE)，SPDX：`LicenseRef-MITNC-1.0`。这是源码可用许可，不是标准 MIT。
