import unittest

from blockchain.core.chain import Blockchain


class BlockchainTests(unittest.TestCase):

    def test_genesis_block(self):
        chain = Blockchain(difficulty=1)
        self.assertEqual(len(chain.blocks), 1)

    def test_add_block(self):
        chain = Blockchain(difficulty=1)
        chain.add_block([{"amount": 100}])
        self.assertEqual(len(chain.blocks), 2)
        self.assertTrue(chain.is_valid())

    def test_invalid_previous_hash(self):
        chain = Blockchain(difficulty=1)
        chain.add_block([])
        chain.blocks[1].previous_hash = "invalid"
        self.assertFalse(chain.is_valid())


if __name__ == "__main__":
    unittest.main()
