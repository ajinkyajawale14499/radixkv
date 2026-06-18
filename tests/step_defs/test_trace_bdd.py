"""BDD step definitions for trace.feature."""

from __future__ import annotations

from pytest_bdd import given, parsers, scenarios, then

from radixkv.trace import make_trace

scenarios("../features/trace.feature")

_SPEC = "{n:d} requests over {t:d} templates with skew {s:f} and seed {seed:d}"


@given(parsers.parse("a trace of " + _SPEC))
def first_trace(ctx: dict, n: int, t: int, s: float, seed: int) -> None:
    ctx["trace"] = make_trace(
        num_requests=n,
        num_prefix_templates=t,
        zipf_s=s,
        suffix_len_mean=8,
        seed=seed,
    )


@given(parsers.parse("another trace of " + _SPEC))
def second_trace(ctx: dict, n: int, t: int, s: float, seed: int) -> None:
    ctx["trace2"] = make_trace(
        num_requests=n,
        num_prefix_templates=t,
        zipf_s=s,
        suffix_len_mean=8,
        seed=seed,
    )


@then(parsers.parse("the trace has {n:d} requests"))
def assert_len(ctx: dict, n: int) -> None:
    assert len(ctx["trace"]) == n


@then("the two traces are identical")
def assert_identical(ctx: dict) -> None:
    assert ctx["trace"] == ctx["trace2"]


@then("the two traces differ")
def assert_differ(ctx: dict) -> None:
    assert ctx["trace"] != ctx["trace2"]


@then("every request pairs a token tuple with an integer id")
def assert_shape(ctx: dict) -> None:
    assert all(
        isinstance(tokens, tuple) and isinstance(req_id, int)
        for tokens, req_id in ctx["trace"]
    )


@then("the request ids count up from zero")
def assert_ids(ctx: dict) -> None:
    ids = [req_id for _, req_id in ctx["trace"]]
    assert ids == list(range(len(ctx["trace"])))


@then("the most popular prefix appears at least twice as often as the rarest")
def assert_skew(ctx: dict) -> None:
    counts: dict[tuple[int, ...], int] = {}
    for tokens, _ in ctx["trace"]:
        counts[tokens[:8]] = counts.get(tokens[:8], 0) + 1
    ordered = sorted(counts.values(), reverse=True)
    assert ordered[0] >= ordered[-1] * 2
