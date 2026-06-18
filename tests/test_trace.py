from radixkv.trace import make_trace


def _trace(**kw):
    defaults = dict(
        num_requests=100,
        num_prefix_templates=10,
        zipf_s=1.1,
        suffix_len_mean=8,
        seed=0,
    )
    defaults.update(kw)
    return make_trace(**defaults)


def test_trace_is_deterministic_for_a_seed():
    assert _trace(seed=0) == _trace(seed=0)


def test_different_seeds_give_different_traces():
    assert _trace(seed=0) != _trace(seed=1)


def test_trace_has_requested_length():
    assert len(_trace(num_requests=100)) == 100


def test_each_entry_is_tokens_and_int_req_id():
    trace = _trace()
    assert all(isinstance(t[0], tuple) and isinstance(t[1], int) for t in trace)


def test_req_ids_are_sequential():
    trace = _trace(num_requests=50)
    assert [req_id for _, req_id in trace] == list(range(50))


def test_zipf_skew_is_visible():
    # Group by the first 8 tokens (the prefix template) and confirm the most
    # popular template appears at least twice as often as the least popular.
    trace = _trace(num_requests=100, num_prefix_templates=10, zipf_s=1.1)
    prefix_count: dict[tuple[int, ...], int] = {}
    for tokens, _ in trace:
        key = tokens[:8]
        prefix_count[key] = prefix_count.get(key, 0) + 1
    counts = sorted(prefix_count.values(), reverse=True)
    assert counts[0] >= counts[-1] * 2, f"Zipf skew not visible: {counts}"


def test_higher_skew_concentrates_more():
    # The top template's share should grow as zipf_s increases.
    def top_share(zipf_s: float) -> float:
        trace = _trace(num_requests=400, num_prefix_templates=20, zipf_s=zipf_s)
        counts: dict[tuple[int, ...], int] = {}
        for tokens, _ in trace:
            counts[tokens[:8]] = counts.get(tokens[:8], 0) + 1
        return max(counts.values()) / len(trace)

    assert top_share(1.5) > top_share(0.8)
