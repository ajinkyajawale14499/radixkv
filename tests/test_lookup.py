from radixkv.cache import RadixCache


def test_empty_cache_returns_no_match():
    cache = RadixCache()
    matched, ptr = cache.lookup((1, 2, 3))
    assert matched == 0 and ptr is None


def test_exact_lookup_returns_full_length_and_ptr():
    cache = RadixCache()
    cache.insert((1, 2, 3), block_ptr=10)
    matched, ptr = cache.lookup((1, 2, 3))
    assert matched == 3 and ptr == 10


def test_longer_query_matches_up_to_leaf():
    cache = RadixCache()
    cache.insert((1, 2, 3), block_ptr=10)
    matched, ptr = cache.lookup((1, 2, 3, 4, 5))
    assert matched == 3 and ptr == 10


def test_shorter_query_matches_prefix_of_edge_without_ptr():
    cache = RadixCache()
    cache.insert((1, 2, 3), block_ptr=10)
    matched, ptr = cache.lookup((1, 2))
    assert matched == 2 and ptr is None


def test_disjoint_query_returns_zero():
    cache = RadixCache()
    cache.insert((1, 2, 3), block_ptr=10)
    matched, ptr = cache.lookup((9, 9, 9))
    assert matched == 0 and ptr is None


def test_descends_through_internal_node():
    cache = RadixCache()
    cache.insert((1, 2, 3), block_ptr=10)
    cache.insert((1, 2, 7, 8), block_ptr=20)  # forces split at (1,2)
    matched, ptr = cache.lookup((1, 2, 7, 8))
    assert matched == 4 and ptr == 20


def test_ancestor_block_ptr_fallback():
    # Query goes past a node with a block_ptr but has no full sub-match beyond it.
    cache = RadixCache()
    cache.insert((1, 2, 3), block_ptr=10)
    cache.insert((1, 2, 7, 8), block_ptr=20)
    matched, ptr = cache.lookup((1, 2, 3, 99))
    assert matched == 3 and ptr == 10  # falls back to (1,2,3) block_ptr
