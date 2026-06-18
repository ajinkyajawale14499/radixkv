import json

from radixkv.bench import main, run_bench


def test_result_has_required_shape():
    r = run_bench(num_requests=200, zipf_s=1.1, capacity=8, seed=0)
    assert set(r["config"]) >= {"num_requests", "zipf_s", "capacity", "seed"}
    assert "hit_rate" in r and "match_ratio" in r
    assert 0.0 <= r["hit_rate"] <= 1.0
    assert 0.0 <= r["match_ratio"] <= 1.0


def test_higher_skew_gives_higher_hit_rate():
    low = run_bench(num_requests=200, zipf_s=0.8, capacity=8, seed=0)
    high = run_bench(num_requests=200, zipf_s=1.5, capacity=8, seed=0)
    assert high["hit_rate"] > low["hit_rate"]


def test_larger_capacity_does_not_reduce_hit_rate():
    small = run_bench(num_requests=200, zipf_s=1.1, capacity=4, seed=0)
    large = run_bench(num_requests=200, zipf_s=1.1, capacity=64, seed=0)
    assert large["hit_rate"] >= small["hit_rate"]


def test_bench_is_deterministic():
    a = run_bench(num_requests=200, zipf_s=1.1, capacity=8, seed=0)
    b = run_bench(num_requests=200, zipf_s=1.1, capacity=8, seed=0)
    assert a == b


def test_cli_writes_json(tmp_path):
    out = tmp_path / "r.json"
    main(
        [
            "--num_requests", "200",
            "--zipf_s", "1.1",
            "--capacity", "8",
            "--seed", "0",
            "--output", str(out),
        ]
    )
    data = json.loads(out.read_text())
    assert data["config"]["capacity"] == 8
    assert 0.0 <= data["hit_rate"] <= 1.0
