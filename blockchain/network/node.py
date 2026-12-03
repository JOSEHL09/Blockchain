"""Experimental peer registry."""


class Node:
    def __init__(self, node_id):
        self.node_id = node_id
        self.peers = set()

    def register_peer(self, address):
        if address:
            self.peers.add(address)
