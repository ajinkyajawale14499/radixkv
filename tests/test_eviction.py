import time

from radixkv.cache import RadixCache


def test_empty_cache_evicts_nothing():
    cache = RadixCache()
    assert cache.evict_one() is False


def test_eviction_removes_lru_leaf_first():
    cache = RadixCache()
    cache.insert((1, 1), block_ptr=1)
    time.sleep(0.001)
    cache.insert((2, 2), block_ptr=2)
    time.sleep(0.001)
    cache.insert((3, 3), block_ptr=3)
    assert cache.num_blocks() == 3

    assert cache.evict_one() is True
    assert cache.num_blocks() == 2
    assert 1 not in cache.root.children  # (1,1) was the oldest


def test_lookup_touches_leaf_changing_lru_order():
    cache = RadixCache()
    cache.insert((1, 1), block_ptr=1)
    time.sleep(0.001)
    cache.insert((2, 2), block_ptr=2)
    time.sleep(0.001)
    cache.insert((3, 3), block_ptr=3)
    cache.evict_one()  # removes (1,1)

    time.sleep(0.001)
    cache.lookup((2, 2))  # touch (2,2) -> (3,3) becomes oldest
    time.sleep(0.001)
    assert cache.evict_one() is True
    assert 3 not in cache.root.children


def test_internal_node_with_children_is_not_evicted():
    cache = RadixCache()
    cache.insert((1, 2, 3), block_ptr=10)
    cache.insert((1, 2, 4), block_ptr=11)  # split at (1,2)
    # root -> (1,2) internal -> {(3) leaf, (4) leaf}
    assert cache.num_blocks() == 2
    cache.evict_one()
    # one leaf gone; the (1,2) internal node and the other leaf remain
    assert cache.num_blocks() == 1
    assert 1 in cache.root.children
    assert cache.root.children[1].edge_tokens == (1, 2)


def test_evict_until_empty():
    cache = RadixCache()
    cache.insert((1, 1), block_ptr=1)
    cache.insert((2, 2), block_ptr=2)
    assert cache.evict_one() is True
    assert cache.evict_one() is True
    assert cache.evict_one() is False
    assert cache.num_blocks() == 0
