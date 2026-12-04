<p align="center">
  <img src="docs/assets/sayonce-banner.png" alt="SayOnce: say the context once, then send only changes" width="100%">
</p>

# SayOnce

[![tests](https://github.com/fatiheogan/sayonce-protocol/actions/workflows/tests.yml/badge.svg)](https://github.com/fatiheogan/sayonce-protocol/actions/workflows/tests.yml)

**A token- and bandwidth-efficient communication protocol for AI agents.**

CSE 476/575 Mobile Communication and Networks, Fall 2026, Gebze Technical University
Instructor: Prof. Dr. Hasari Çelebi

## Team

| Name | Student ID | GitHub |
|---|---|---|
| Ömer Faruk Gürsel | 210104004053 | [@omerfarukgursel](https://github.com/omerfarukgursel) |
| Fatih Emre Oğan | 230104004090 | [@fatiheogan](https://github.com/fatiheogan) |
| Enes Ersoy | 220104004083 | [@errsoyeness](https://github.com/errsoyeness) |

## Final report and presentation

- Report (IEEE journal format, 15 pages): [docs/SayOnce_Final_Report.pdf](docs/SayOnce_Final_Report.pdf)
- Conference paper (IEEE conference format, 6 pages): [docs/SayOnce_Conference_Paper.pdf](docs/SayOnce_Conference_Paper.pdf)
- LaTeX sources of both (Overleaf-ready): [docs/latex/](docs/latex)
- Slides: [PDF](docs/SayOnce_Final_Presentation.pdf) · [PowerPoint, with speaker notes](docs/SayOnce_Final_Presentation.pptx)
- Proposal: [docs/SayOnce_Project_Proposal.pdf](docs/SayOnce_Project_Proposal.pdf)

## Results at a glance

Real tool definitions of 12 public MCP servers as context; SayOnce compared
with JSON-RPC over HTTP (MCP/A2A style). Details and all tables are in the report.

| Question | Result |
|---|---|
| Bytes on the wire (50 rounds) | **27–147× fewer** than JSON-RPC and **10–29× fewer** than gzip-compressed JSON-RPC (1–100 KB context). At 100 KB: 5.67 MB → 38.5 KB. |
| Where the gain comes from | Sending the context once (delta) gives 9–35×; binary encoding alone about 15 %, but 1.5–3× on top of delta. |
| Against standard HTTP with shared state (RFC 9842 dictionary compression) | It recovers most of the gain (10–83× fewer bytes than JSON-RPC); SayOnce still sends **1.8–2.6× fewer bytes**, mostly HTTP headers. Same time on emulated links, 1.3–1.7× faster at the 5G cell edge. |
| Tokens | 21–43× fewer tokens cross the link. The receiving model still reads the same prompt; 97 % of it is a cacheable prefix. |
| Time, emulated links (20 rounds, 100 KB) | 2.1× faster on 4G, 3.8× on 3G, **12.3× on EDGE**. |
| Time, real 4G (phone hotspot) | **4.1× faster** at 100 KB; no gain at 10 KB, where round trips dominate. |
| 5G NR uplink simulated with NVIDIA Sionna | 1.2× near the tower, **5.7× for the median phone, 62× at the cell edge**. |
| Independent checks | Kernel `tc netem` agrees with the emulator; Wireshark counts 60 kB (JSON-RPC) vs 5,028 B (SayOnce) for 5 rounds at 10 KB. |
| Radio energy (LTE/3G model) | 40 % less on LTE with back-to-back rounds, 4–8 % with 5–15 s pauses; 49 % on EDGE with 5 s pauses. |
| Recovery | Every injected fault was detected and repaired; a resync costs about one compressed context, resuming a dropped connection under 1 KB. |

## Research question

Can a compact, intent-based protocol that shares the context once and then sends
only changes reduce the bytes and tokens needed for multi-round agent
communication, compared with the JSON-based approach used today (MCP, A2A)?

## Approach

- **Compact binary messages**: length-prefixed CBOR frames with small integer
  keys and a session dictionary, instead of verbose JSON; only large frames
  (in practice the one HELLO) are zstd-compressed.
- **Intent-based message types**: 8 message types and 4 intents
  (REQUEST, INFORM, DELEGATE, CANCEL).
- **Shared context with delta updates**: the context is agreed once at session
  start; later messages carry only what changed and a hash of the context.
  If the two copies ever differ, RESYNC and SNAPSHOT repair them; a dropped
  connection resumes without re-sending the context.

### Message flow

```
Agent A (client)                                        Agent B (server)
   | -- HELLO(dictionary, full context v0) -------------------> |  once, compressed
   | <------------------------ HELLO_ACK(session id, hash) ---- |
   | -- MSG(intent, content, delta, hash) --------------------> |  \  every round,
   | <---------------- REPLY(status, answer, delta, hash) ----- |  /  ~400 bytes
   | <- - - - - - - - RESYNC (version or hash mismatch) - - - - |  only on a fault
   | - - - - - - - - - - - SNAPSHOT(full context) - - - - - - > |
   | -- BYE --------------------------------------------------> |
```

## Experiments

| Baselines | Parameters | Metrics |
|---|---|---|
| JSON-RPC/HTTP (MCP/A2A style) | rounds: 1–50 | bytes on the wire |
| JSON + gzip/zstd; JSON + RFC 9842 dictionary | context: 1–100 KB | LLM tokens |
| Binary only (no delta) | loss: 0–5%, delay: 50–200 ms (`tc netem`) | latency, CPU |

Contexts come in two workloads: generated text (`travel`) and the real tool
definitions of 12 public MCP servers (`mcp`, see
[benchmarks/README.md](benchmarks/README.md#workloads)). Results are in
`results/final/` and `results/final_mcp/`; the stateful RFC 9842 baseline in
[`results/stateful_baseline/`](results/stateful_baseline/README.md). Real-network checks (kernel
`tc netem`, two computers over 4G) are described in
[docs/real-network.md](docs/real-network.md); radio energy on a phone
(LTE/3G RRC model) in [benchmarks/README.md](benchmarks/README.md); positioning
against MCP/A2A, related work, security and limitations in
[docs/discussion.md](docs/discussion.md).

### 5G NR links simulated with NVIDIA Sionna

[`sionna_nr/`](sionna_nr) derives the links from a physical-layer simulation
instead of hand-picked numbers: Sionna PHY simulates 5G NR PUSCH transport
blocks over a 3GPP TDL channel (TBLER vs SNR per MCS), Sionna SYS drops 2000
phones in a 3GPP UMa cell (path loss, uplink power control, link adaptation),
and the cell-edge, median and good phones become link profiles for the same
emulator. Method, assumptions and results:
[docs/sionna-5g.md](docs/sionna-5g.md); data and figures in
`results/sionna_nr/`. Needs `pip install -e ".[sionna]"` (Python 3.11+, PyTorch).

### Where SayOnce sits in the stack

[docs/protocol-stack.html](docs/protocol-stack.html) is an interactive page for
the presentation: an animation of one request going down the phone's network
stack, over the mobile uplink and up Agent B's stack, with SayOnce or JSON-RPC;
the layers, with what we built and what we used as is; and the same request on
emulated EDGE, real 4G and emulated 4G. SayOnce changes only the top layer.
Download it and open it in a browser.

## Repository layout

```
src/sayonce/         protocol library (codec, messages, context, transport, session, agents)
src/sayonce/bench/   benchmark harness, baselines, network emulator, faults, energy model
benchmarks/          how to run the benchmarks and what each one measures (README)
results/             CSVs, tables and figures of every experiment
sionna_nr/           5G NR uplink simulation with NVIDIA Sionna (PHY + SYS) feeding the emulator
scripts/, docker/    kernel tc netem, packet capture, MCP tool capture
examples/            runnable demos (demo.py, live.py)
tests/               unit tests
docs/                report, conference paper, LaTeX sources, slides, proposal, protocol spec, discussion, Sionna method
```

## Getting started

```bash
git clone https://github.com/fatiheogan/sayonce-protocol.git
cd sayonce-protocol
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
pytest
python examples/demo.py --rounds 10 --context-kb 20   # two agents talking
```

## Live demo: two terminals or two computers

```bash
python examples/live.py            # menu: start the server or the client
```

Or directly:

```bash
python examples/live.py server --port 7474                          # Agent B
python examples/live.py client --host <server IP> --port 7474       # Agent A
```

The client sends the shared context once, then the tasks you type. By default
the context holds real MCP tool definitions (filesystem, git, playwright, ...);
`--context travel` (or option 2 in the menu) uses the generated travel context. Every
round it also replays the same conversation over JSON-RPC/HTTP on the client
machine and prints both byte counts side by side. Client commands:

| command | what it does |
|---|---|
| any text | send it as a task |
| `/set KEY VALUE` | change a shared variable; only the delta is sent |
| `/auto N` | send N sample tasks, one per second |
| `/drop` | cut the connection and resume the session without re-sending the context |
| `/stats` | totals so far |
| `/quit` | close the session |

On two computers, put both on the same network (a phone hotspot is the safest;
university Wi-Fi often isolates devices) and allow Python through the
firewall on the server computer. In Wireshark, the filter `tcp.port == 7474`
shows one large HELLO followed by small messages. Restarting the server and
then typing `/drop` on the client shows recovery: the context is sent once
more as a SNAPSHOT and the session continues.

The protocol is specified in [docs/protocol.md](docs/protocol.md).

See [CONTRIBUTING.md](CONTRIBUTING.md) for the team workflow.
