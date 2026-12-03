"""SHA-256 hashing utilities."""

import hashlib
import json


def calculate_hash(data):
    payload = json.dumps(data, sort_keys=True, default=str)
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()
