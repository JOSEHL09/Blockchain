"""Peer metadata model."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Peer:
    node_id: str
    address: str
