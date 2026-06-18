"""BDD step definitions for eviction.feature."""

from __future__ import annotations

import time

from pytest_bdd import given, parsers, scenarios, then, when

from radixkv.cache import RadixCache

scenarios("../features/eviction.feature")


def _toks(seq: str) -> tuple[int, ...]:
    return tuple(int(x) for x in seq.split(","))


@given("an empty radix cache", target_fixture="cache")
def empty_cache() -> RadixCache:
    return RadixCache()


@when(parsers.parse('I insert sequence "{seq}" with block {block:d}'))
def insert_seq(cache: RadixCache, seq: str, block: int) -> None:
    cache.insert(_toks(seq), block_ptr=block)


@when("I wait a tick")
def wait_a_tick() -> None:
    time.sleep(0.001)


@when("I evict one")
def evict_one(cache: RadixCache, ctx: dict) -> None:
    ctx["evicted"] = cache.evict_one()


@when(parsers.parse('I look up sequence "{seq}"'))
def look_up(cache: RadixCache, seq: str) -> None:
    cache.lookup(_toks(seq))


@then(parsers.parse("the cache holds {n:d} blocks"))
def assert_blocks(cache: RadixCache, n: int) -> None:
    assert cache.num_blocks() == n


@then("the eviction succeeded")
def assert_evicted(ctx: dict) -> None:
    assert ctx["evicted"] is True


@then("evicting one returns false")
def assert_evict_false(cache: RadixCache) -> None:
    assert cache.evict_one() is False


@then(parsers.parse("token {t:d} is a child of the root"))
def assert_root_child(cache: RadixCache, t: int) -> None:
    assert t in cache.root.children


@then(parsers.parse("token {t:d} is not a child of the root"))
def assert_not_root_child(cache: RadixCache, t: int) -> None:
    assert t not in cache.root.children
