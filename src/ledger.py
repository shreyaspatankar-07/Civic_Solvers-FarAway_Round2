"""
Cryptographic SHA-256 immutable audit ledger for Civic Solvers issue lifecycle tracking.
"""

import os
import json
import hashlib
from datetime import datetime, timezone
from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field


def calculate_hash(
    block_index: int,
    timestamp: str,
    ticket_id: str,
    event: str,
    actor: str,
    payload: Dict[str, Any],
    previous_hash: str
) -> str:
    """
    Computes a deterministic SHA-256 hash across all block attributes.
    """
    serialized_payload = json.dumps(payload, sort_keys=True)
    concatenated = f"{block_index}|{timestamp}|{ticket_id}|{event}|{actor}|{serialized_payload}|{previous_hash}"
    return hashlib.sha256(concatenated.encode('utf-8')).hexdigest()


class Block(BaseModel):
    """
    Cryptographic ledger block representing an immutable lifecycle event.
    """
    block_index: int = Field(..., description="Zero-indexed block sequence number")
    timestamp: str = Field(..., description="ISO 8601 UTC timestamp of block creation")
    ticket_id: str = Field(..., description="Civic complaint ticket identifier")
    event: str = Field(..., description="Event name (e.g. COMPLAINT_SUBMITTED, RISK_EVALUATED, WORKER_ASSIGNED)")
    actor: str = Field(..., description="System agent or user identity executing action")
    payload: Dict[str, Any] = Field(default_factory=dict, description="Event data payload")
    previous_hash: str = Field(..., description="SHA-256 hash of preceding block")
    current_hash: str = Field(..., description="SHA-256 hash of current block")

    def calculate_hash(self) -> str:
        """Helper method to calculate the current block's hash."""
        return calculate_hash(
            block_index=self.block_index,
            timestamp=self.timestamp,
            ticket_id=self.ticket_id,
            event=self.event,
            actor=self.actor,
            payload=self.payload,
            previous_hash=self.previous_hash
        )


class BlockchainLedger:
    """
    Manages the append-only cryptographic audit chain for civic issue state transitions.
    """

    GENESIS_PREVIOUS_HASH = "0" * 64

    def __init__(self, storage_path: str = "data/blockchain_ledger.json"):
        self.storage_path = storage_path
        self.chain: List[Block] = []
        self.load_ledger()

    def append_block(self, ticket_id: str, event: str, actor: str, payload: Dict[str, Any]) -> Block:
        """
        Appends a new block to the chain with calculated SHA-256 hash and saves ledger to disk.
        """
        block_index = len(self.chain)
        timestamp = datetime.now(timezone.utc).isoformat()
        
        if block_index == 0:
            previous_hash = self.GENESIS_PREVIOUS_HASH
        else:
            previous_hash = self.chain[-1].current_hash

        curr_hash = calculate_hash(
            block_index=block_index,
            timestamp=timestamp,
            ticket_id=ticket_id,
            event=event,
            actor=actor,
            payload=payload,
            previous_hash=previous_hash
        )

        block = Block(
            block_index=block_index,
            timestamp=timestamp,
            ticket_id=ticket_id,
            event=event,
            actor=actor,
            payload=payload,
            previous_hash=previous_hash,
            current_hash=curr_hash
        )

        self.chain.append(block)
        self.save_ledger()
        return block

    def verify_integrity(self) -> bool:
        """
        Verifies cryptographic integrity of every block and backward hash linkage across the chain.
        """
        if not self.chain:
            return True

        for i, block in enumerate(self.chain):
            # 1. Verify self-hash matches calculated hash
            expected_hash = block.calculate_hash()
            if block.current_hash != expected_hash:
                return False

            # 2. Verify previous hash linkage
            if i == 0:
                if block.previous_hash != self.GENESIS_PREVIOUS_HASH:
                    return False
            else:
                prev_block = self.chain[i - 1]
                if block.previous_hash != prev_block.current_hash:
                    return False

        return True

    def get_chain_for_ticket(self, ticket_id: str) -> List[Block]:
        """
        Filters and returns all blocks recorded for a specific complaint ticket ID.
        """
        return [block for block in self.chain if block.ticket_id == ticket_id]

    def load_ledger(self) -> List[Block]:
        """
        Loads the blockchain ledger from JSON file on disk.
        """
        if not os.path.exists(self.storage_path):
            self.chain = []
            return self.chain

        try:
            with open(self.storage_path, "r", encoding="utf-8") as f:
                data = json.load(f)
                self.chain = [Block(**raw_block) for raw_block in data]
        except (json.JSONDecodeError, Exception):
            self.chain = []

        return self.chain

    def save_ledger(self) -> None:
        """
        Persists the current blockchain chain to JSON disk storage.
        """
        os.makedirs(os.path.dirname(self.storage_path) or ".", exist_ok=True)
        serialized_chain = [
            block.model_dump() if hasattr(block, "model_dump") else block.dict()
            for block in self.chain
        ]
        with open(self.storage_path, "w", encoding="utf-8") as f:
            json.dump(serialized_chain, f, indent=2, ensure_ascii=False)
