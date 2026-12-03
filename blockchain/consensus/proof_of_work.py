"""Educational Proof of Work implementation."""


def mine_block(block, difficulty=3):
    if not 1 <= difficulty <= 5:
        raise ValueError("Unsupported lab difficulty")

    target = "0" * difficulty

    while not block.hash.startswith(target):
        block.nonce += 1

    return block
