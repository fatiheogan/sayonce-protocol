# Stateful baseline: RFC 9842 dictionary compression (`jsonrpc-dict`)

Added in December 2026 to answer the obvious question: can standard HTTP
recover SayOnce's gain without a new protocol? `jsonrpc-dict` sends the full
context in every JSON-RPC request, like `jsonrpc`, but compresses each message
with zstd (level 3) using the previous message of the same direction as a
raw-content dictionary, in the RFC 9842 `dcz` format (8-byte magic, SHA-256 of
the dictionary, zstd stream). Requests carry `Available-Dictionary` for the
previous response. Both ends must keep the previous message, so this baseline
is as stateful as SayOnce. Code: `src/sayonce/bench/http.py` (`DictState`),
tests: `tests/test_dictionary_baseline.py`.

## Results

Bytes in both directions after 50 rounds (`sweep.csv`, 3 repeats, identical):

| System | 1 KB | 10 KB | 50 KB | 100 KB |
|---|---|---|---|---|
| JSON-RPC | 507 KB | 946 KB | 3.17 MB | 5.67 MB |
| JSON-RPC+gzip | 182 KB | 291 KB | 778 KB | 1.11 MB |
| JSON-RPC+dict | 48.3 KB | 50.6 KB | 61.2 KB | 68.0 KB |
| JSON + delta | 57.8 KB | 66.6 KB | 111 KB | 161 KB |
| SayOnce | 18.6 KB | 21.0 KB | 31.8 KB | 38.5 KB |

- Shared state recovers most of the gain: `jsonrpc-dict` sends 10.5-83x fewer
  bytes than JSON-RPC.
- SayOnce still sends 1.8-2.6x fewer bytes. After the setup `jsonrpc-dict`
  costs about 955 B per round at every context size, 567 B of it HTTP/1.1
  headers; SayOnce costs 353 B.
- CPU per round at 100 KB (median): 5.0 ms for `jsonrpc-dict`, 3.0 ms for
  SayOnce, because the compressor indexes the whole previous request.

Total time of a 20-round conversation, mean of 5 runs (`net.csv`):

| System | 4G 10 KB | 3G 10 KB | EDGE 10 KB | 4G 100 KB | 3G 100 KB | EDGE 100 KB |
|---|---|---|---|---|---|---|
| JSON-RPC | 1.82 s | 5.14 s | 18.8 s | 3.11 s | 13.4 s | 96.1 s |
| JSON-RPC+gzip | 1.61 s | 4.08 s | 10.9 s | 2.28 s | 6.50 s | 25.3 s |
| JSON-RPC+dict | 1.35 s | 3.24 s | 7.11 s | 1.45 s | 3.42 s | 7.91 s |
| JSON + delta | 1.41 s | 3.43 s | 7.84 s | 1.64 s | 4.28 s | 12.4 s |
| SayOnce | 1.40 s | 3.33 s | 6.90 s | 1.47 s | 3.53 s | 7.80 s |

On these links `jsonrpc-dict` is as fast as SayOnce (within 3%). On the
Sionna-derived cell-edge uplink (0.058 Mbit/s, `sionna_nr.csv`, mean of 3) it
falls behind: 6.46 s against 4.82 s at 100 KB, 4.00 s against 2.37 s at 10 KB.
The other systems reproduce the earlier runs (`results/final_mcp/`,
`results/sionna_nr/`) within 2%.

Conclusion: the gain comes from shared state, which RFC 9842 also provides.
SayOnce makes that state explicit (versioned, hash-checked on every message,
recoverable) and drops the HTTP/JSON framing around small messages. With
HTTP/2 or HTTP/3 header compression the per-round byte gap would shrink.

## Commands

```bash
python -m sayonce.bench.harness --workload mcp \
    --systems jsonrpc jsonrpc-gzip jsonrpc-zstd jsonrpc-dict json-delta sayonce \
    --context-kb 1 10 50 100 --rounds 50 --repeats 3 \
    --out results/stateful_baseline/sweep.csv
python -m sayonce.bench.harness --workload mcp \
    --systems jsonrpc jsonrpc-gzip jsonrpc-dict json-delta sayonce \
    --context-kb 10 100 --rounds 20 --repeats 5 --network 4g 3g edge \
    --out results/stateful_baseline/net.csv
python sionna_nr/run_sayonce.py --systems jsonrpc-gzip jsonrpc-dict sayonce \
    --repeats 3 --no-energy --out results/stateful_baseline/sionna_nr.csv
python -m sayonce.bench.analyze results/stateful_baseline/sweep.csv \
    --out results/stateful_baseline/analysis
python scripts/plot_stateful_bytes.py results/stateful_baseline/sweep.csv bytes_100kb.png
```
