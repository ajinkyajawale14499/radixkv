from __future__ import annotations

import time
from dataclasses import dataclass, field


@dataclass
class TreeNode:
    """A radix-tree node. The edge label INTO this node is stored on the node itself.

    Edges carry multi-token labels (SGLang RadixAttention style), not one token per
    edge. `children` is keyed by the first token of each child's edge label so the
    matching child can be found in O(1).
    """

    edge_tokens: tuple[int, ...] = ()
    children: dict[int, TreeNode] = field(default_factory=dict)
    block_ptr: int | None = None
    last_touched: float = 0.0


class RadixCache:
    """Radix-tree prefix cache with node-splitting insert, longest-prefix lookup,
    and LRU leaf-only eviction."""

    def __init__(self) -> None:
        self.root = TreeNode()  # root has an empty edge

    def insert(self, tokens: tuple[int, ...], block_ptr: int) -> None:
        """Insert a token sequence, marking the terminal node with block_ptr."""
        now = time.monotonic()
        node = self.root
        pos = 0
        while pos < len(tokens):
            first = tokens[pos]
            if first not in node.children:
                node.children[first] = TreeNode(
                    edge_tokens=tokens[pos:],
                    block_ptr=block_ptr,
                    last_touched=now,
                )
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
                self._split_and_insert(
                    node, child, first, match_len, tokens, pos, block_ptr, now
                )
                return

    def lookup(self, tokens: tuple[int, ...]) -> tuple[int, int | None]:
        """Return (matched_prefix_length, block_ptr_of_furthest_matched_terminal)."""
        now = time.monotonic()
        node = self.root
        pos = 0
        last_block_ptr: int | None = None
        while pos < len(tokens):
            first = tokens[pos]
            if first not in node.children:
                break
            child = node.children[first]
            match_len = self._edge_match_len(child.edge_tokens, tokens, pos)
            if match_len == 0:
                break
            if match_len < len(child.edge_tokens):
                pos += match_len  # partial edge match — count it but stop
                break
            pos += match_len
            child.last_touched = now
            if child.block_ptr is not None:
                last_block_ptr = child.block_ptr
            node = child
        return pos, last_block_ptr

    def evict_one(self) -> bool:
        """Evict the LRU leaf. Nodes with children are never evicted directly."""
        leaves: list[tuple[float, TreeNode, int]] = []  # (last_touched, parent, key)

        def collect(node: TreeNode, parent: TreeNode, key: int) -> None:
            if node.children:
                for k, c in node.children.items():
                    collect(c, node, k)
            else:
                leaves.append((node.last_touched, parent, key))

        for k, c in self.root.children.items():
            collect(c, self.root, k)

        if not leaves:
            return False
        leaves.sort(key=lambda x: x[0])
        _, parent, key = leaves[0]
        del parent.children[key]
        return True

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

    @staticmethod
    def _edge_match_len(
        edge: tuple[int, ...], tokens: tuple[int, ...], pos: int
    ) -> int:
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
        """Split `child` at `match_len`, adding an internal node for the prefix."""
        shared = child.edge_tokens[:match_len]
        rest = child.edge_tokens[match_len:]
        new_internal = TreeNode(edge_tokens=shared, last_touched=now)
        # Old child keeps its subtree but now hangs off the new internal node.
        child.edge_tokens = rest
        new_internal.children[rest[0]] = child
        parent.children[first] = new_internal
        pos_after = pos + match_len
        if pos_after == len(tokens):
            new_internal.block_ptr = block_ptr
            return
        # New leaf for the inserted-but-not-shared suffix.
        new_internal.children[tokens[pos_after]] = TreeNode(
            edge_tokens=tokens[pos_after:],
            block_ptr=block_ptr,
            last_touched=now,
        )
