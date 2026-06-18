"""Radix-tree prefix cache. Single-file implementation + inline asserts + bench."""
from __future__ import annotations

import time
from dataclasses import dataclass, field
from typing import Optional


@dataclass
class TreeNode:
    """A radix-tree node. The edge label INTO this node is stored on the node itself."""
    edge_tokens: tuple[int, ...] = ()
    children: dict[int, "TreeNode"] = field(default_factory=dict)
    block_ptr: Optional[int] = None
    last_touched: float = 0.0


class RadixCache:
    def __init__(self) -> None:
        self.root = TreeNode()  # root has empty edge

    def insert(self, tokens: tuple[int, ...], block_ptr: int) -> None:
        """Insert a token sequence, marking the terminal node with block_ptr."""
        now = time.monotonic()
        node = self.root
        pos = 0
        while pos < len(tokens):
            first = tokens[pos]
            if first not in node.children:
                new_node = TreeNode(
                    edge_tokens=tokens[pos:],
                    block_ptr=block_ptr,
                    last_touched=now,
                )
                node.children[first] = new_node
                return
            child = node.children[first]
            match_len = self._edge_match_len(child.edge_tokens, tokens, pos)
            if match_len == len(child.edge_tokens):
                pos += match_len
                child.last_touched = now
                if pos == len(tokens):
                    child.block_ptr = block_ptr  # overwrite
                    return
                node = child
            else:
                self._split_and_insert(node, child, first, match_len, tokens, pos, block_ptr, now)
                return

    @staticmethod
    def _edge_match_len(edge: tuple[int, ...], tokens: tuple[int, ...], pos: int) -> int:
        n = 0
        for i, t in enumerate(edge):
            if pos + i >= len(tokens) or tokens[pos + i] != t:
                break
            n += 1
        return n

    @staticmethod
    def _split_and_insert(
        parent: TreeNode,
        child: TreeNode,
        first: int,
        match_len: int,
        tokens: tuple[int, ...],
        pos: int,
        block_ptr: int,
        now: float,
    ) -> None:
        """Split `child` at `match_len`. Insert new internal node with the shared prefix."""
        shared = child.edge_tokens[:match_len]
        rest = child.edge_tokens[match_len:]
        new_internal = TreeNode(edge_tokens=shared, last_touched=now)
        # Old child becomes sub-child of new_internal
        child.edge_tokens = rest
        new_internal.children[rest[0]] = child
        parent.children[first] = new_internal
        pos_after = pos + match_len
        if pos_after == len(tokens):
            new_internal.block_ptr = block_ptr
            return
        # New leaf for the inserted-but-not-shared suffix
        new_leaf = TreeNode(
            edge_tokens=tokens[pos_after:],
            block_ptr=block_ptr,
            last_touched=now,
        )
        new_internal.children[tokens[pos_after]] = new_leaf

    def num_blocks(self) -> int:
        """Count nodes with a block_ptr set."""
        count = 0
        stack = [self.root]
        while stack:
            n = stack.pop()
            if n.block_ptr is not None:
                count += 1
            stack.extend(n.children.values())
        return count


if __name__ == "__main__":
    # Task 2 asserts — insert correctness
    cache = RadixCache()
    assert cache.num_blocks() == 0

    cache.insert((1, 2, 3), block_ptr=0)
    assert cache.num_blocks() == 1
    assert (1 in cache.root.children)

    # Distinct prefix → branch at root
    cache.insert((4, 5), block_ptr=1)
    assert cache.num_blocks() == 2
    assert 4 in cache.root.children

    # Full edge match → terminate at existing node (overwrite)
    cache.insert((1, 2, 3), block_ptr=99)
    assert cache.num_blocks() == 2  # no new node; block_ptr overwrites

    # Partial overlap → split node
    cache.insert((1, 2, 4), block_ptr=2)
    assert cache.num_blocks() == 3  # 1,2 internal + 1,2,3 leaf + 1,2,4 leaf

    # Extension → child added without split
    cache.insert((1, 2, 3, 7), block_ptr=3)
    assert cache.num_blocks() == 4

    print("Task 2: insert asserts passed")
