"""BDD step definitions for bench.feature."""

from __future__ import annotations

from pytest_bdd import given, parsers, scenarios, then

from radixkv.bench import run_bench

scenarios("../features/bench.feature")

_SPEC = "{n:d} requests skew {s:f} capacity {cap:d} seed {seed:d}"


@given(parsers.parse("a bench run with " + _SPEC))
def first_run(ctx: dict, n: int, s: float, cap: int, seed: int) -> None:
    ctx["r1"] = run_bench(num_requests=n, zipf_s=s, capacity=cap, seed=seed)


@given(parsers.parse("another bench run with " + _SPEC))
def second_run(ctx: dict, n: int, s: float, cap: int, seed: int) -> None:
    ctx["r2"] = run_bench(num_requests=n, zipf_s=s, capacity=cap, seed=seed)


@then("the hit rate is between 0 and 1")
def assert_hit_rate_range(ctx: dict) -> None:
    assert 0.0 <= ctx["r1"]["hit_rate"] <= 1.0


@then("the match ratio is between 0 and 1")
def assert_match_ratio_range(ctx: dict) -> None:
    assert 0.0 <= ctx["r1"]["match_ratio"] <= 1.0


@then("the second run has a higher hit rate than the first")
def assert_second_higher(ctx: dict) -> None:
    assert ctx["r2"]["hit_rate"] > ctx["r1"]["hit_rate"]


@then("the second hit rate is at least the first")
def assert_second_at_least(ctx: dict) -> None:
    assert ctx["r2"]["hit_rate"] >= ctx["r1"]["hit_rate"]
