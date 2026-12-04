"""The RFC 9842-style dictionary baseline (jsonrpc-dict)."""

import asyncio
import hashlib

import pytest

pytest.importorskip("zstandard")

from sayonce.agents import WorkerAgent, sample_context  # noqa: E402
from sayonce.bench.http import DCZ_MAGIC, DictState, dcz_compress, dcz_decompress  # noqa: E402
from sayonce.bench.systems import make_system  # noqa: E402
from sayonce.messages import DeltaOp, Intent  # noqa: E402


def test_dcz_round_trip_and_header():
    prev = b'{"tools":[' + b'{"name":"read_file","description":"Read a file"},' * 200 + b"]}"
    new = prev.replace(b"]}", b',{"name":"write_file"}]}')
    out = dcz_compress(new, prev)
    assert out[:8] == DCZ_MAGIC
    assert out[8:40] == hashlib.sha256(prev).digest()
    assert dcz_decompress(out, prev) == new
    assert len(out) < 100  # almost everything is a match in the dictionary


def test_dcz_refuses_wrong_dictionary():
    out = dcz_compress(b"hello hello hello", b"hello")
    with pytest.raises(ValueError):
        dcz_decompress(out, b"other")
    with pytest.raises(ValueError):
        dcz_decompress(out, None)


def test_dict_state_first_message_is_plain_zstd_then_dcz():
    tx, rx = DictState(), DictState()
    msgs = [b"a" * 500 + str(i).encode() for i in range(3)]
    encs = []
    for m in msgs:
        payload, enc = tx.encode(m)
        encs.append(enc)
        assert rx.decode(payload, enc) == m
    assert encs == ["zstd", "dcz", "dcz"]


def test_jsonrpc_dict_sends_far_fewer_bytes_than_zstd_but_more_than_sayonce():
    async def total(name):
        system = make_system(name)
        await system.start(WorkerAgent())
        ctx, d = sample_context(20)
        try:
            setup = await system.open("agent-a", ctx, d)
            n = setup.bytes_total
            for i in range(10):
                r = await system.request(Intent.REQUEST, f"step {i}", delta=[[DeltaOp.SET, ["vars", "i"], i]])
                n += r.bytes_total
            return n
        finally:
            await system.close()

    t = {s: asyncio.run(total(s)) for s in ("jsonrpc-zstd", "jsonrpc-dict", "sayonce")}
    assert t["jsonrpc-dict"] < t["jsonrpc-zstd"] / 3
    assert t["sayonce"] < t["jsonrpc-dict"]
