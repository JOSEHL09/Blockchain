"""Experimental in-memory blockchain."""

from datetime import datetime, timezone
from blockchain.core.block import Block
from blockchain.consensus.proof_of_work import mine_block


class Blockchain:
    def __init__(self, difficulty=3):
        self.difficulty = difficulty
        self.blocks = []
        self.add_block([])

    def add_block(self, transactions):
        previous_hash = (
            self.blocks[-1].hash if self.blocks else "0" * 64
        )

        block = Block(
            index=len(self.blocks),
            timestamp=datetime.now(timezone.utc).isoformat(),
            transactions=transactions,
            previous_hash=previous_hash
        )

        self.blocks.append(mine_block(block, self.difficulty))
        return block

    def is_valid(self):
        for index, block in enumerate(self.blocks):
            expected = (
                self.blocks[index - 1].hash
                if index > 0 else "0" * 64
            )

            if block.index != index:
                return False

            if block.previous_hash != expected:
                return False

            if not block.hash.startswith("0" * self.difficulty):
                return False

        return True
