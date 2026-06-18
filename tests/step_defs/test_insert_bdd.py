"""BDD step definitions for insert.feature."""

from __future__ import annotations

from pytest_bdd import given, parsers, scenarios, then, when

from radixkv.cache import RadixCache

scenarios("../features/insert.feature")


def _toks(seq: str) -> tuple[int, ...]:
    return tuple(int(x) for x in seq.split(","))


@given("an empty radix cache", target_fixture="cache")
def empty_cache() -> RadixCache:
    return RadixCache()


@when(parsers.parse('I insert sequence "{seq}" with block {block:d}'))
def insert_seq(cache: RadixCache, seq: str, block: int) -> None:
    cache.insert(_toks(seq), block_ptr=block)


@then(parsers.parse("the cache holds {n:d} blocks"))
def assert_blocks(cache: RadixCache, n: int) -> None:
    assert cache.num_blocks() == n


@then(parsers.parse("token {t:d} is a child of the root"))
def assert_root_child(cache: RadixCache, t: int) -> None:
    assert t in cache.root.children


@then(parsers.parse('a lookup of "{seq}" matches length {n:d} with block {b:d}'))
def assert_lookup(cache: RadixCache, seq: str, n: int, b: int) -> None:
    matched, ptr = cache.lookup(_toks(seq))
    assert matched == n and ptr == b


@then(parsers.parse('the root child for token {t:d} has edge "{seq}"'))
def assert_edge(cache: RadixCache, t: int, seq: str) -> None:
    assert cache.root.children[t].edge_tokens == _toks(seq)


@then(parsers.parse("the root child for token {t:d} holds no block"))
def assert_no_block(cache: RadixCache, t: int) -> None:
    assert cache.root.children[t].block_ptr is None


@then(parsers.parse('the root child for token {t:d} has child tokens "{seq}"'))
def assert_child_tokens(cache: RadixCache, t: int, seq: str) -> None:
    assert set(cache.root.children[t].children) == set(_toks(seq))
