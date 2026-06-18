# radixkv

A radix-tree prefix cache in pure Python — the structure behind SGLang's
RadixAttention. **Question:** how much does prefix sharing cut redundant prefill
work as prefix popularity gets more skewed?

![prefix hit rate vs cache capacity](figs/hit_rate.png)

The more skewed prefix popularity is, the sooner the hit rate saturates. At
Zipf s=1.5, ~80% of requests reuse a cached prefix from just **32** cached
blocks; at s=0.8 the same hit rate needs **~128** (4× the budget). This is the
dynamic that justifies prefix-cache budgeting in production engines (Mooncake,
LMCache, NVIDIA Dynamo).

## Core idea

A radix tree with **multi-token edge labels**:

- **insert** splits an edge when a new sequence diverges partway along it.
- **lookup** walks the longest matching prefix and returns the deepest cached
  block pointer (falling back to an ancestor's).
- **eviction** is LRU on leaves only, so an internal node is never dropped while
  a child is still live.

`block_ptr` is just a request id here — real KV memory is
[pagedkv](https://github.com/ajinkyajawale14499/pagedkv)'s job. This follows
SGLang's RadixAttention; vLLM V1 instead uses hash-keyed blocks with refcount
LRU.

## Reproduce

```bash
uv sync
uv run pytest                  # 57 unit + BDD tests
bash scripts/run_sweep.sh      # 150 runs -> results/ (~30s)
uv run jupyter nbconvert --to notebook --execute notebooks/01_hit_rate.ipynb --inplace
```

MIT.
