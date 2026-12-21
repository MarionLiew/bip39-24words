import unittest
from mnemonic import Mnemonic
from unittest.mock import patch
from addresses import derive_evm_address, short_address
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

    def test_evm_vector_12(self):
        m12 = " ".join(["abandon"] * 11 + ["about"])
        self.assertEqual(derive_evm_address(m12), "0x9858EfFD232B4033E47d90003D41EC34EcaEda94")

    def test_evm_vector_24(self):
        m24 = " ".join(["abandon"] * 23 + ["art"])
        self.assertEqual(derive_evm_address(m24), "0xF278cF59F82eDcf871d630F28EcC8056f25C1cdb")
        self.assertEqual(short_address(derive_evm_address(m24)), "0xF278...1cdb")

    def test_short_address(self):
        self.assertEqual(short_address("0xb674000000000000000000000000000000000e2d"), "0xb674...0e2d")

    def test_parse(self):
        self.assertEqual(parse_words('legal，winner, thank'), ['legal', 'winner', 'thank'])

if __name__ == '__main__':
    unittest.main()
