"""从 24 词助记词派生常用钱包在标准路径下的首个收款地址（无 passphrase）。"""
from bip_utils import (
    Bip39SeedGenerator,
    Bip44, Bip49, Bip84, Bip86,
    Bip44Coins, Bip49Coins, Bip84Coins, Bip86Coins,
)

DERIVATIONS = (
    ("BTC Legacy",   "P2PKH",   "m/44'/0'/0'/0/0",  lambda seed: Bip44.FromSeed(seed, Bip44Coins.BITCOIN)),
    ("BTC Nested",   "P2SH",    "m/49'/0'/0'/0/0",  lambda seed: Bip49.FromSeed(seed, Bip49Coins.BITCOIN)),
    ("BTC SegWit",   "Bech32",  "m/84'/0'/0'/0/0",  lambda seed: Bip84.FromSeed(seed, Bip84Coins.BITCOIN)),
    ("BTC Taproot",  "Bech32m", "m/86'/0'/0'/0/0",  lambda seed: Bip86.FromSeed(seed, Bip86Coins.BITCOIN)),
    ("ETH",          "ERC-20",  "m/44'/60'/0'/0/0", lambda seed: Bip44.FromSeed(seed, Bip44Coins.ETHEREUM)),
)


def derive_addresses(mnemonic: str):
    seed = Bip39SeedGenerator(mnemonic).Generate()
    return [
        (name, kind, path, wallet(seed).DeriveDefaultPath().PublicKey().ToAddress())
        for name, kind, path, wallet in DERIVATIONS
    ]
