import csv, sys, collections
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
src, out = sys.argv[1], sys.argv[2]
rows = [r for r in csv.DictReader(open(src)) if r["context_kb"] == "100" and r["repeat"] == "0"]
series = collections.defaultdict(dict)
for r in rows:
    series[r["system"]][int(r["round"])] = int(r["cum_bytes"])
style = {  # grey baselines, purple stateful baseline, blue SayOnce
    "jsonrpc": ("JSON-RPC", "#b9b8ae", 1.6),
    "jsonrpc-gzip": ("JSON-RPC+gzip", "#cfcec6", 1.6),
    "json-delta": ("JSON + delta", "#d9d8d1", 1.6),
    "jsonrpc-dict": ("JSON-RPC+dict (RFC 9842)", "#8a3ffc", 2.0),
    "sayonce": ("SayOnce", "#2a78d6", 2.6),
}
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9})
fig, ax = plt.subplots(figsize=(3.5, 2.9), dpi=300)
for s, (lab, col, lw) in style.items():
    d = series[s]; xs = sorted(k for k in d if k >= 1); ys = [d[k] / 1e6 for k in xs]
    ax.plot(xs, ys, color=col, lw=lw, label=f"{lab}: {d[50]/1e6:.2f} MB" if d[50] > 1e6 else f"{lab}: {d[50]/1e3:.3g} KB")
ax.set_xlabel("round"); ax.set_ylabel("cumulative bytes (MB)")
ax.set_xlim(1, 50); ax.set_ylim(0, None)
for sp in ("top", "right"): ax.spines[sp].set_visible(False)
ax.grid(axis="y", color="#e6e6e6", lw=0.6)
ax.legend(fontsize=6.5, frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.2), ncol=2)
# inset: the three stateful systems, where the main axes cannot separate them
ins = ax.inset_axes([0.12, 0.56, 0.36, 0.36])
for s in ("json-delta", "jsonrpc-dict", "sayonce"):
    lab, col, lw = style[s]; d = series[s]; xs = sorted(k for k in d if k >= 1)
    ins.plot(xs, [d[k] / 1e3 for k in xs], color=col, lw=lw * 0.8)
ins.set_ylim(0, 175); ins.set_xlim(1, 50); ins.tick_params(labelsize=5.5)
ins.set_ylabel("KB", fontsize=5.5); ins.set_title("stateful systems", fontsize=6)
fig.tight_layout(pad=0.3); fig.savefig(out)
