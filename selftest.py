import unittest
from mnemonic import Mnemonic
from unittest.mock import patch
from addresses import derive_addresses
from generate24 import build, parse_words

class Tests(unittest.TestCase):
    def test_zero_entropy_vector(self):
        m = Mnemonic('english')
        expected = ' '.join(['abandon'] * 23 + ['art'])
        with patch('generate24.secrets.randbits', return_value=0) as rng:
            entropy, _, _ = build([], m.wordlist)
        rng.assert_called_once_with(256)
        self.assertEqual(m.to_mnemonic(entropy), expected)
        self.assertTrue(m.check(expected))

    def test_prefix_lengths(self):
        m = Mnemonic('english')
        for n in range(24):
            with self.subTest(n=n), patch('generate24.secrets.randbits', return_value=0) as rng:
                prefix = m.wordlist[:n]
                entropy, _, _ = build(prefix, m.wordlist)
                rng.assert_called_once_with(256 - 11*n)
                result = m.to_mnemonic(entropy)
                self.assertEqual(result.split()[:n], prefix)
                self.assertEqual(m.to_entropy(result), entropy)

    def test_published_vectors(self):
        # BIP-44 / BIP-49 / BIP-84 / BIP-86 官方 12 词测试向量与常见 ETH 向量
        m12 = " ".join(["abandon"] * 11 + ["about"])
        got = [row[3] for row in derive_addresses(m12)]
        self.assertEqual(got, [
            "1LqBGSKuX5yYUonjxT5qGfpUsXKYYWeabA",
            "37VucYSaXLCAsxYyAPfbSi9eh4iEcbShgf",
            "bc1qcr8te4kr609gcawutmrza0j4xv80jy8z306fyu",
            "bc1p5cyxnuxmeuwuvkwfem96lqzszd02n6xdcjrs20cac6yqjjwudpxqkedrcr",
            "0x9858EfFD232B4033E47d90003D41EC34EcaEda94",
        ])

    def test_zero_entropy_24_addresses(self):
        m24 = " ".join(["abandon"] * 23 + ["art"])
        self.assertEqual([row[3] for row in derive_addresses(m24)], [
            "1KBdbBJRVYffWHWWZ1moECfdVBSEnDpLHi",
            "3D9piUVfmbS7UzNsFYad9YRmGjuEshvrWH",
            "bc1qzmtrqsfuaf6l6kkcsseumq26ukaphfj9skkug6",
            "bc1p68a8a3vuv2cxzs7e2gjc5v3qy3zdnfaxwftyqe9k9nquvm6r4w2ssldtzp",
            "0xF278cF59F82eDcf871d630F28EcC8056f25C1cdb",
        ])

    def test_parse(self):
        self.assertEqual(parse_words('legal，winner, thank'), ['legal', 'winner', 'thank'])

if __name__ == '__main__':
    unittest.main()
