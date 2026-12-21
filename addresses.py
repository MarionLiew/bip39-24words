"""从助记词派生 OKX Wallet 导入时看到的 EVM 账户地址（m/44'/60'/0'/0/0，passphrase 留空）。"""
from bip_utils import Bip39SeedGenerator, Bip44, Bip44Coins

EVM_PATH = "m/44'/60'/0'/0/0"


def derive_evm_address(mnemonic: str) -> str:
    seed = Bip39SeedGenerator(mnemonic).Generate()
    return Bip44.FromSeed(seed, Bip44Coins.ETHEREUM).DeriveDefaultPath().PublicKey().ToAddress()


def short_address(address: str, head: int = 6, tail: int = 4) -> str:
    return f"{address[:head]}...{address[-tail:]}"
