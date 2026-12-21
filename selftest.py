import unittest
from mnemonic import Mnemonic
from unittest.mock import patch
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

    def test_parse(self):
        self.assertEqual(parse_words('legal，winner, thank'), ['legal', 'winner', 'thank'])

if __name__ == '__main__':
    unittest.main()
