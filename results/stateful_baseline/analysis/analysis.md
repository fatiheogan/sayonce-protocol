# SayOnce benchmark analysis

Source: `results/stateful_baseline/sweep.csv` (3672 rows), tokenizer `o200k_base`, up to 50 rounds.

## 1. Cumulative bytes on the wire

![](fig1_cumulative_bytes.png)

**1 KB context**

| system | round 1 | round 5 | round 10 | round 20 | round 50 |
|---|---|---|---|---|---|
| JSON-RPC | 2.78 KB | 17 KB | 41.5 KB | 113 KB | 507 KB |
| JSON-RPC+gzip | 1.6 KB | 9.17 KB | 21 KB | 50.9 KB | 182 KB |
| JSON-RPC+zstd | 1.63 KB | 9.36 KB | 21.5 KB | 52.3 KB | 188 KB |
| JSON-RPC+dict (RFC 9842) | 1.64 KB | 5.59 KB | 10.5 KB | 20.1 KB | 48.3 KB |
| JSON + delta | 3.52 KB | 7.86 KB | 13.4 KB | 24.5 KB | 57.8 KB |
| SayOnce | 1.25 KB | 2.59 KB | 4.33 KB | 7.84 KB | 18.6 KB |

After 50 rounds SayOnce sends 27.3x fewer bytes than JSON-RPC and 9.8x fewer than JSON-RPC+gzip.

**10 KB context**

| system | round 1 | round 5 | round 10 | round 20 | round 50 |
|---|---|---|---|---|---|
| JSON-RPC | 11.6 KB | 60.9 KB | 129 KB | 288 KB | 946 KB |
| JSON-RPC+gzip | 3.79 KB | 20.1 KB | 42.9 KB | 94.6 KB | 291 KB |
| JSON-RPC+zstd | 3.96 KB | 21 KB | 44.8 KB | 98.7 KB | 303 KB |
| JSON-RPC+dict (RFC 9842) | 3.97 KB | 7.92 KB | 12.8 KB | 22.4 KB | 50.6 KB |
| JSON + delta | 12.3 KB | 16.6 KB | 22.2 KB | 33.3 KB | 66.6 KB |
| SayOnce | 3.69 KB | 5.02 KB | 6.76 KB | 10.3 KB | 21 KB |

After 50 rounds SayOnce sends 45.1x fewer bytes than JSON-RPC and 13.9x fewer than JSON-RPC+gzip.

**50 KB context**

| system | round 1 | round 5 | round 10 | round 20 | round 50 |
|---|---|---|---|---|---|
| JSON-RPC | 56 KB | 283 KB | 574 KB | 1.18 MB | 3.17 MB |
| JSON-RPC+gzip | 13.6 KB | 68.9 KB | 141 KB | 290 KB | 778 KB |
| JSON-RPC+zstd | 14.4 KB | 73.3 KB | 149 KB | 307 KB | 824 KB |
| JSON-RPC+dict (RFC 9842) | 14.4 KB | 18.4 KB | 23.3 KB | 32.8 KB | 61.2 KB |
| JSON + delta | 56.8 KB | 61.1 KB | 66.6 KB | 77.7 KB | 111 KB |
| SayOnce | 14.5 KB | 15.9 KB | 17.6 KB | 21.1 KB | 31.8 KB |

After 50 rounds SayOnce sends 99.6x fewer bytes than JSON-RPC and 24.5x fewer than JSON-RPC+gzip; it stays below gzip from round 2 on (the uncompressed HELLO costs more at first).

**100 KB context**

| system | round 1 | round 5 | round 10 | round 20 | round 50 |
|---|---|---|---|---|---|
| JSON-RPC | 106 KB | 533 KB | 1.07 MB | 2.18 MB | 5.67 MB |
| JSON-RPC+gzip | 20 KB | 101 KB | 205 KB | 420 KB | 1.11 MB |
| JSON-RPC+zstd | 21 KB | 106 KB | 215 KB | 440 KB | 1.16 MB |
| JSON-RPC+dict (RFC 9842) | 21 KB | 25 KB | 29.9 KB | 39.5 KB | 68 KB |
| JSON + delta | 107 KB | 111 KB | 117 KB | 128 KB | 161 KB |
| SayOnce | 21.2 KB | 22.5 KB | 24.3 KB | 27.8 KB | 38.5 KB |

After 50 rounds SayOnce sends 147.1x fewer bytes than JSON-RPC and 28.7x fewer than JSON-RPC+gzip; it stays below gzip from round 2 on (the uncompressed HELLO costs more at first).

HTTP header share of all bytes:

| context | JSON-RPC | JSON + delta |
|---|---|---|
| 1 | 3.7 % | 35.1 % |
| 10 | 2.0 % | 30.4 % |
| 50 | 0.6 % | 18.3 % |
| 100 | 0.3 % | 12.6 % |

## 2. Tokens exchanged between the agents

![](fig2_cumulative_wire_tokens.png)

Tokens measure information, not encoding: compression does not change them (gzip/zstd are left out), and the CBOR full-context line lies on top of JSON-RPC because both carry the same information.

**1 KB context**

| system | round 1 | round 5 | round 10 | round 20 | round 50 |
|---|---|---|---|---|---|
| JSON-RPC | 546 | 3.53k | 9.03k | 25.8k | 123k |
| JSON + delta | 631 | 1.35k | 2.31k | 4.18k | 9.86k |
| SayOnce | 557 | 976 | 1.53k | 2.62k | 5.92k |

**10 KB context**

| system | round 1 | round 5 | round 10 | round 20 | round 50 |
|---|---|---|---|---|---|
| JSON-RPC | 2.39k | 12.8k | 27.5k | 62.8k | 216k |
| JSON + delta | 2.48k | 3.21k | 4.18k | 6.06k | 11.8k |
| SayOnce | 2.47k | 2.9k | 3.46k | 4.56k | 7.88k |

**50 KB context**

| system | round 1 | round 5 | round 10 | round 20 | round 50 |
|---|---|---|---|---|---|
| JSON-RPC | 12.2k | 61.8k | 126k | 259k | 706k |
| JSON + delta | 12.3k | 13k | 14k | 15.9k | 21.6k |
| SayOnce | 12.6k | 13k | 13.6k | 14.7k | 18k |

**100 KB context**

| system | round 1 | round 5 | round 10 | round 20 | round 50 |
|---|---|---|---|---|---|
| JSON-RPC | 23.7k | 119k | 241k | 489k | 1.28M |
| JSON + delta | 23.8k | 24.5k | 25.5k | 27.4k | 33.1k |
| SayOnce | 24.3k | 24.7k | 25.3k | 26.4k | 29.7k |

## 4. What the worker's LLM reads (100 KB context)

![](fig4_llm_tokens.png)

The worker renders the whole shared context as its prompt every round, in every system, so LLM input tokens are identical across protocols. What changes is how much of that prompt is a repeated prefix that a provider prefix cache can serve.

|  | after 50 rounds |
|---|---|
| LLM input tokens | 1.19M |
| of which not a repeated prefix | 33k |
| cacheable share | 97.2 % |

## 5. Cost per 1,000 conversations of 50 rounds

Example prices (set with --price-*): input $3.0/M tokens, cached input $0.3/M, output $15.0/M, data $2.0/GB. **These are assumptions, not quotes.**

**1 KB context**

| system | data transfer cost |
|---|---|
| JSON-RPC | $1.01 |
| JSON-RPC+gzip | $0.36 |
| JSON-RPC+zstd | $0.38 |
| JSON-RPC+dict (RFC 9842) | $0.10 |
| JSON + delta | $0.12 |
| SayOnce | $0.04 |

| LLM cost (same for every system) | per 1k conversations |
|---|---|
| prompt re-read every round, no cache | $342.20 |
| with prefix caching | $74.32 |

**10 KB context**

| system | data transfer cost |
|---|---|
| JSON-RPC | $1.89 |
| JSON-RPC+gzip | $0.58 |
| JSON-RPC+zstd | $0.61 |
| JSON-RPC+dict (RFC 9842) | $0.10 |
| JSON + delta | $0.13 |
| SayOnce | $0.04 |

| LLM cost (same for every system) | per 1k conversations |
|---|---|
| prompt re-read every round, no cache | $601.92 |
| with prefix caching | $106.75 |

**50 KB context**

| system | data transfer cost |
|---|---|
| JSON-RPC | $6.34 |
| JSON-RPC+gzip | $1.56 |
| JSON-RPC+zstd | $1.65 |
| JSON-RPC+dict (RFC 9842) | $0.12 |
| JSON + delta | $0.22 |
| SayOnce | $0.06 |

| LLM cost (same for every system) | per 1k conversations |
|---|---|
| prompt re-read every round, no cache | $1,953.01 |
| with prefix caching | $271.96 |

**100 KB context**

| system | data transfer cost |
|---|---|
| JSON-RPC | $11.33 |
| JSON-RPC+gzip | $2.21 |
| JSON-RPC+zstd | $2.31 |
| JSON-RPC+dict (RFC 9842) | $0.14 |
| JSON + delta | $0.32 |
| SayOnce | $0.08 |

| LLM cost (same for every system) | per 1k conversations |
|---|---|
| prompt re-read every round, no cache | $3,596.51 |
| with prefix caching | $473.16 |

LLM cost dominates data cost by orders of magnitude. The protocol's direct saving is in transfer (bytes, time on slow links). Its LLM-side contribution is indirect: a stable, versioned context makes prefix caching reliable.
