from radixkv.cache import RadixCache


def test_empty_cache_has_no_blocks():
    cache = RadixCache()
    assert cache.num_blocks() == 0


def test_single_insert_creates_one_block():
    cache = RadixCache()
    cache.insert((1, 2, 3), block_ptr=0)
    assert cache.num_blocks() == 1
    assert 1 in cache.root.children


def test_distinct_prefix_branches_at_root():
    cache = RadixCache()
    cache.insert((1, 2, 3), block_ptr=0)
    cache.insert((4, 5), block_ptr=1)
    assert cache.num_blocks() == 2
    assert 4 in cache.root.children


def test_full_edge_match_overwrites_without_new_node():
    cache = RadixCache()
    cache.insert((1, 2, 3), block_ptr=0)
    cache.insert((1, 2, 3), block_ptr=99)
    assert cache.num_blocks() == 1
    matched, ptr = cache.lookup((1, 2, 3))
    assert matched == 3 and ptr == 99


def test_partial_overlap_splits_node():
    cache = RadixCache()
    cache.insert((1, 2, 3), block_ptr=0)
    # (1,2,4) shares (1,2) with (1,2,3) -> split into (1,2) internal + two leaves
    cache.insert((1, 2, 4), block_ptr=2)
    assert cache.num_blocks() == 2  # two leaves; the (1,2) internal node holds no block
    assert 1 in cache.root.children
    internal = cache.root.children[1]
    assert internal.edge_tokens == (1, 2)
    assert internal.block_ptr is None
    assert set(internal.children) == {3, 4}


def test_extension_adds_child_without_split():
    cache = RadixCache()
    cache.insert((1, 2, 3), block_ptr=0)
    cache.insert((1, 2, 3, 7), block_ptr=3)
    assert cache.num_blocks() == 2
    matched, ptr = cache.lookup((1, 2, 3, 7))
    assert matched == 4 and ptr == 3


def test_split_at_internal_then_terminal_block_on_internal():
    # Insert a longer sequence, then a prefix of it -> the prefix terminates on
    # the new internal node, which must carry a block_ptr.
    cache = RadixCache()
    cache.insert((1, 2, 3, 4), block_ptr=0)
    cache.insert((1, 2), block_ptr=5)
    assert cache.num_blocks() == 2
    matched, ptr = cache.lookup((1, 2))
    assert matched == 2 and ptr == 5
