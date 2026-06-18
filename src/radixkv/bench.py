from __future__ import annotations

import argparse
import json
from pathlib import Path

from radixkv.cache import RadixCache
from radixkv.trace import make_trace


def run_bench(
    num_requests: int,
    zipf_s: float,
    capacity: int,
    seed: int,
    num_prefix_templates: int = 50,
    suffix_len_mean: int = 16,
) -> dict:
    """Replay a Zipf trace through the cache and measure prefix reuse.

    For each request we look up its tokens (counting a hit if any prefix
    matched), then insert it, then evict down to `capacity` cached blocks.
    Returns the config plus `hit_rate` (fraction of requests with a non-empty
    prefix match) and `match_ratio` (matched tokens / queried tokens).
    """
    cache = RadixCache()
    trace = make_trace(
        num_requests=num_requests,
        num_prefix_templates=num_prefix_templates,
        zipf_s=zipf_s,
        suffix_len_mean=suffix_len_mean,
        seed=seed,
    )
    hits = 0
    total_query = 0
    total_matched = 0
    for tokens, req_id in trace:
        matched_len, _ptr = cache.lookup(tokens)
        total_query += len(tokens)
        total_matched += matched_len
        if matched_len > 0:
            hits += 1
        cache.insert(tokens, req_id)
        while cache.num_blocks() > capacity:
            if not cache.evict_one():
                break
    return {
        "config": {
            "num_requests": num_requests,
            "zipf_s": zipf_s,
            "capacity": capacity,
            "num_prefix_templates": num_prefix_templates,
            "suffix_len_mean": suffix_len_mean,
            "seed": seed,
        },
        "hit_rate": hits / num_requests,
        "match_ratio": total_matched / max(1, total_query),
    }


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    """Parse and validate CLI arguments (the external interface)."""
    parser = argparse.ArgumentParser(description="RadixKV prefix-cache bench.")
    parser.add_argument("--num_requests", type=int, default=1000)
    parser.add_argument("--zipf_s", type=float, default=1.1)
    parser.add_argument("--capacity", type=int, default=16)
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args(argv)
    if args.num_requests <= 0:
        parser.error("--num_requests must be positive")
    if args.capacity <= 0:
        parser.error("--capacity must be positive")
    return args


def main(argv: list[str] | None = None) -> None:
    """Run a single bench configuration and write its JSON results file."""
    args = parse_args(argv)
    result = run_bench(
        num_requests=args.num_requests,
        zipf_s=args.zipf_s,
        capacity=args.capacity,
        seed=args.seed,
    )
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2))
    c = result["config"]
    print(
        f"[bench] zipf_s={c['zipf_s']} capacity={c['capacity']} seed={c['seed']} "
        f"hit_rate={result['hit_rate']:.4f} match_ratio={result['match_ratio']:.4f} "
        f"-> {args.output}"
    )


if __name__ == "__main__":
    main()
