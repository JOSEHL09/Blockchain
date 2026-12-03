"""Experimental blockchain block model."""

from dataclasses import dataclass, asdict
from blockchain.cryptography.hashing import calculate_hash


@dataclass
class Block:
    index: int
    timestamp: str
    transactions: list
    previous_hash: str
    nonce: int = 0

    @property
    def hash(self):
        return calculate_hash(asdict(self))
