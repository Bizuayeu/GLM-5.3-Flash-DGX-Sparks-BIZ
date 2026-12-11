import contextlib
import io
import itertools
import json
import os
import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest.mock import patch

from host import nccl_probe


class NcclProbeCliTests(unittest.TestCase):
    def test_help_does_not_import_gpu_dependencies(self):
        with (
            contextlib.redirect_stdout(io.StringIO()),
            self.assertRaises(SystemExit) as result,
        ):
            nccl_probe.main(["--help"])
        self.assertEqual(result.exception.code, 0)

    def test_existing_evidence_is_not_overwritten(self):
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / "rank.json"
            output.write_text("previous evidence", encoding="utf-8")
            with (
                contextlib.redirect_stderr(io.StringIO()),
                self.assertRaises(SystemExit) as result,
            ):
                nccl_probe.main(
                    ["--rank", "0", "--head", "10.53.0.1", "--output", str(output)]
                )
            self.assertEqual(result.exception.code, 2)
            self.assertEqual(output.read_text(encoding="utf-8"), "previous evidence")


class NcclProbeMathTests(unittest.TestCase):
    """What every rank must hold, for two ranks and for the three-node ring."""

    def test_an_all_reduce_of_pattern_plus_rank_plus_one(self):
        for pattern in range(7):
            # Two ranks: the 1.21.0 expectation, pattern * 2 + 3.
            self.assertEqual(nccl_probe.reduced(pattern, 2), pattern * 2 + 3)
            # N ranks: N * pattern + N(N+1)/2.
            self.assertEqual(nccl_probe.reduced(pattern, 3), 3 * pattern + 6)
            self.assertEqual(
                sum(pattern + rank + 1 for rank in range(3)),
                nccl_probe.reduced(pattern, 3),
            )

    def test_ten_timed_all_reduces_multiply_by_n_nine_times(self):
        for pattern in range(7):
            self.assertEqual(
                nccl_probe.repeated(nccl_probe.reduced(pattern, 2), 2, 9),
                (pattern * 2 + 3) * 512,
            )
            self.assertEqual(
                nccl_probe.repeated(nccl_probe.reduced(pattern, 3), 3, 9),
                (3 * pattern + 6) * 3**9,
            )

    def test_gather_and_reduce_scatter_slices(self):
        n = 4
        pattern = [i % 7 for i in range(n)]
        gathered = [
            [nccl_probe.contribution(p, rank) for p in pattern] for rank in range(3)
        ]
        self.assertEqual(gathered[2], [p + 3 for p in pattern])
        whole = [i % 7 for i in range(3 * n)]
        for rank in range(3):
            inputs = [
                [nccl_probe.contribution(w, sender) for w in whole]
                for sender in range(3)
            ]
            expected = [sum(column) for column in zip(*inputs, strict=True)][
                rank * n : (rank + 1) * n
            ]
            self.assertEqual(
                [nccl_probe.reduced(w, 3) for w in nccl_probe.shard(whole, rank, n)],
                expected,
            )

    def test_world_size_bounds_the_rank_and_stops_at_three(self):
        for argv in (
            ["--rank", "2", "--world-size", "2"],
            ["--rank", "0", "--world-size", "4"],
            ["--rank", "0", "--world-size", "1"],
        ):
            with (
                self.subTest(argv=argv),
                tempfile.TemporaryDirectory() as tmp,
                contextlib.redirect_stderr(io.StringIO()),
                self.assertRaises(SystemExit) as result,
            ):
                nccl_probe.main(
                    [*argv, "--head", "10.41.12.1", "--output", f"{tmp}/r.json"]
                )
            self.assertEqual(result.exception.code, 2)


class FakeTensor:
    """A tensor of n elements that keeps no values: only its length and dtype."""

    def __init__(self, trace, n, dtype):
        self.trace, self.n, self.dtype = trace, n, dtype

    def _same(self, _other):
        return FakeTensor(self.trace, self.n, self.dtype)

    __add__ = __radd__ = __mul__ = __rmul__ = __mod__ = __floordiv__ = _same

    def __getitem__(self, part):
        return FakeTensor(self.trace, len(range(self.n)[part]), self.dtype)

    def to(self, dtype):
        return FakeTensor(self.trace, self.n, str(dtype))

    def float(self):
        return FakeTensor(self.trace, self.n, "torch.float32")

    def copy_(self, other):
        self.trace.append(("copy", self.n, other.n))
        return self

    def element_size(self):
        return {"torch.float32": 4, "torch.bfloat16": 2, "torch.int64": 8}[self.dtype]


def fake_torch(trace):
    """torch and torch.distributed as the probe calls them, writing every call down."""
    torch = types.ModuleType("torch")
    dist = types.ModuleType("torch.distributed")
    torch.distributed = dist
    torch.__version__ = "fake"
    torch.version = types.SimpleNamespace(cuda="13.0")
    names = {
        "float32": "torch.float32",
        "bfloat16": "torch.bfloat16",
        "int64": "torch.int64",
    }
    for attribute, name in names.items():
        setattr(torch, attribute, name)
    torch.device = lambda kind, index: (kind, index)
    torch.cuda = types.SimpleNamespace(
        set_device=lambda index: trace.append(("set_device", index)),
        synchronize=lambda: trace.append(("synchronize",)),
        get_device_name=lambda index: "fake",
        nccl=types.SimpleNamespace(version=lambda: (2, 0, 0)),
    )
    torch.arange = lambda n, device, dtype: FakeTensor(trace, n, str(dtype))
    torch.empty = lambda shape, dtype="torch.float32", device=None: FakeTensor(
        trace, shape if isinstance(shape, int) else 1, str(dtype)
    )

    def equal(a, b):
        trace.append(("equal", a.n, b.n))
        return True

    torch.equal = equal
    dist.init_process_group = lambda backend, **kwargs: trace.append(
        ("init", backend, kwargs["init_method"], kwargs["rank"], kwargs["world_size"])
    )
    dist.all_reduce = lambda t: trace.append(("all_reduce", t.n, t.dtype))
    dist.barrier = lambda: trace.append(("barrier",))
    dist.all_gather_into_tensor = lambda out, src: trace.append(
        ("all_gather", out.n, src.n)
    )
    dist.reduce_scatter_tensor = lambda out, inp: trace.append(
        ("reduce_scatter", out.n, inp.n)
    )
    dist.broadcast = lambda t, src: trace.append(("broadcast", t.n, src))
    dist.destroy_process_group = lambda: trace.append(("destroy",))
    return torch, dist


def collapse(trace):
    """Consecutive equal calls as (call, count)."""
    runs = []
    for call in trace:
        if runs and runs[-1][0] == call:
            runs[-1][1] += 1
        else:
            runs.append([call, 1])
    return [(call, count) for call, count in runs]


@unittest.skipUnless(os.path.exists("/proc/self/maps"), "reads /proc/self/maps")
class NcclProbeTraceTests(unittest.TestCase):
    """The probe's collectives in order and its report, with a stand-in torch that keeps no values."""

    def probe(self, rank, world):
        trace = []
        torch, dist = fake_torch(trace)
        clock = itertools.count()
        with (
            tempfile.TemporaryDirectory() as tmp,
            patch.dict(sys.modules, {"torch": torch, "torch.distributed": dist}),
            patch.object(nccl_probe.time, "perf_counter", lambda: next(clock)),
            contextlib.redirect_stdout(io.StringIO()),
        ):
            output = Path(tmp) / "rank.json"
            nccl_probe.main(
                [
                    "--rank",
                    str(rank),
                    "--world-size",
                    str(world),
                    "--head",
                    "10.53.0.1",
                    "--output",
                    str(output),
                ]
            )
            report = json.loads(output.read_text(encoding="utf-8"))
        for key in ("started_at", "finished_at", "loaded_nccl_libraries"):
            report.pop(key)
        return collapse(trace), report

    def test_the_probe_runs_its_collectives_in_order_and_reports_each(self):
        # Every dtype and size: one checked all-reduce, three warm-ups, ten timed;
        # then the all-gather, the reduce-scatter and the broadcast, each checked.
        sizes = (1024, 1024**2, 16 * 1024**2, 256 * 1024**2)
        width = {"torch.float32": 4, "torch.bfloat16": 2}
        for rank, world in ((0, 2), (1, 2), (2, 3)):
            with self.subTest(rank=rank, world=world):
                trace, report = self.probe(rank, world)
                head = "tcp://10.53.0.1:29653"
                expected = [
                    (("set_device", 0), 1),
                    (("init", "nccl", head, rank, world), 1),
                ]
                for dtype, size in itertools.product(width, sizes):
                    n = size // width[dtype]
                    expected += [
                        (("all_reduce", n, dtype), 1),
                        (("equal", n, n), 1),
                        (("all_reduce", n, dtype), 3),
                        (("copy", n, n), 1),
                        (("barrier",), 1),
                        (("synchronize",), 1),
                        (("all_reduce", n, dtype), 10),
                        (("synchronize",), 1),
                        (("equal", n, n), 1),
                    ]
                n = 1024 * 1024
                expected += [
                    (("all_gather", world * n, n), 1),
                    (("equal", n, n), world),
                    (("reduce_scatter", n, world * n), 1),
                    (("equal", n, n), 1),
                    (("copy", n, n), 1),
                    (("broadcast", n, 0), 1),
                    (("equal", n, n), 1),
                    (("barrier",), 1),
                    (("destroy",), 1),
                ]
                self.assertEqual(trace, expected)
                self.assertEqual(
                    [
                        (t["operation"], t.get("dtype"), t.get("bytes_per_rank"))
                        for t in report["tests"]
                    ],
                    [("all_reduce", d, s) for d, s in itertools.product(width, sizes)]
                    + [
                        ("all_gather", None, n * 4),
                        ("reduce_scatter", None, None),
                        ("broadcast", None, None),
                    ],
                )
                self.assertEqual(
                    report["tests"][9]["input_bytes_per_rank"], world * n * 4
                )
                self.assertEqual(report["tests"][10]["bytes"], n * 4)
                self.assertEqual(
                    {
                        k: report[k]
                        for k in (
                            "rank",
                            "world_size",
                            "passed",
                            "full_model_inference_validated",
                        )
                    },
                    {
                        "rank": rank,
                        "world_size": world,
                        "passed": True,
                        "full_model_inference_validated": False,
                    },
                )
                timed = report["tests"][0]
                self.assertEqual(
                    (timed["iterations"], timed["seconds_per_operation"]), (10, 0.1)
                )
