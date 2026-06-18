from __future__ import annotations

import numpy as np


def make_trace(
    num_requests: int,
    num_prefix_templates: int,
    zipf_s: float,
    suffix_len_mean: int,
    seed: int,
    prefix_len_range: tuple[int, int] = (8, 32),
    vocab_size: int = 10000,
) -> list[tuple[tuple[int, ...], int]]:
    """Generate (tokens, req_id) requests.

    Each request is a Zipf-popular prefix template plus a unique-ish random
    suffix. Template popularity follows a Zipf(s) distribution over the rank,
    so larger `zipf_s` concentrates requests on a few hot prefixes.
    """
    rng = np.random.default_rng(seed)
    prefix_lens = rng.integers(
        low=prefix_len_range[0], high=prefix_len_range[1], size=num_prefix_templates
    )
    templates = [
        tuple(int(x) for x in rng.integers(low=0, high=vocab_size, size=int(plen)))
        for plen in prefix_lens
    ]
    ranks = np.arange(1, num_prefix_templates + 1)
    weights = 1.0 / (ranks**zipf_s)
    weights /= weights.sum()
    requests: list[tuple[tuple[int, ...], int]] = []
    for req_id in range(num_requests):
        tmpl_idx = int(rng.choice(num_prefix_templates, p=weights))
        prefix = templates[tmpl_idx]
        suffix_len = max(1, int(rng.exponential(suffix_len_mean)))
        # Draw suffix tokens from a disjoint vocab range to keep suffixes unique.
        suffix_ids = rng.integers(low=vocab_size, high=vocab_size * 2, size=suffix_len)
        suffix = tuple(int(x) for x in suffix_ids)
        requests.append((prefix + suffix, req_id))
    return requests
