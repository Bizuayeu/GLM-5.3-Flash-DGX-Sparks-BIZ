import ast
import os
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from glm53_tf import config, mojibake

LINE = Path(__file__).resolve().parents[1]
# The TP sizes serve.sh takes, each with its release file config/tp*.env: config.py's.
SIZES = tuple(sorted(config.TP_CHECKPOINTS))
SETTING = re.compile(r"^(\w+)=(\S*)", re.MULTILINE)
WIRE = (
    "TF_TP_MASTER",
    "TF_TP_PORT",
    "TF_TP_PLAN_TIMEOUT",
    "TF_TP_KERNEL_IMAGE",
    "TF_TP_ROCE_FALLBACK",
)


def folder(name):
    """A checkpoint's folder in the container at its lock's revision, as tp*.env and the rank files name it."""
    model, revision, _ = config.checkpoint(name, Path("state"))
    return f"/hub/models--{model.replace('/', '--')}/snapshots/{revision}"


def defaults(tp):
    """A TP's defaults as tp2.env, tp3.env and tp4.env write them."""
    return dict(
        SETTING.findall((LINE / f"config/tp{tp}.env").read_text(encoding="utf-8"))
    )


SERVE_ARG = re.compile(r'--(name|host|port) "\$\{\w+:-([^}]*)\}"')


def serve_defaults():
    """The name, host and port serve.sh serves when the rank file sets none, and its reply cap."""
    script = (LINE / "scripts/serve.sh").read_text(encoding="utf-8")
    found = dict(SERVE_ARG.findall(script))
    found["max-tokens"] = int(re.search(r"--max-tokens (\d+)", script)[1])
    return found


def source_default(module, name):
    """The default of a module's ``NAME = os.environ.get("NAME", default)``, read from its
    source, so the runner's environment cannot move it."""
    tree = ast.parse((LINE / "glm53_tf" / f"{module}.py").read_text(encoding="utf-8"))
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(
            isinstance(t, ast.Name) and t.id == name for t in node.targets
        ):
            return ast.literal_eval(node.value.args[1])
    raise AssertionError(f"{module}.py sets no {name}")


class ReleaseDefaultsTests(unittest.TestCase):
    def test_every_tp_size_names_the_same_settings(self):
        for tp in SIZES[1:]:
            self.assertEqual(list(defaults(tp)), list(defaults(2)), tp)

    def test_every_setting_is_in_the_configuration_documents(self):
        for name in ("configuration.md", "configuration.ja.md"):
            text = (LINE / "docs" / name).read_text(encoding="utf-8")
            for key in defaults(2):
                self.assertIn(f"`{key}`", text, name)

    def test_the_kept_prompts_clear_the_engines_warning(self):
        # The engine warns below four kept states a stream (glm/cuda_share.zig).
        for tp in SIZES:
            values = defaults(tp)
            self.assertGreaterEqual(
                int(values["TF_KV_SHARE"]), 4 * int(values["PARALLEL"])
            )

    def test_every_tp_keeps_nan_index_scores_and_writes_the_copies_on(self):
        # From 3.17.0, every size: TF_GLM_INDEX_NAN on (upstream 1.4.2, off by default). From 3.20.0 (upstream
        # 1.4.7) the copies on at every size, where 3.17.0 to 3.19.0 wrote them off. The engine refuses
        # TF_GLM_COPY_SHARE=1 without TF_GLM_COPIES=1 (glm/cuda_copy_policy.zig), so both stay together.
        for tp in SIZES:
            values = defaults(tp)
            for name, value in (
                ("TF_GLM_INDEX_NAN", "1"),
                ("TF_GLM_COPIES", "1"),
                ("TF_GLM_COPY_SHARE", "1"),
            ):
                self.assertEqual(values[name], value, (tp, name))

    def test_the_files_are_lf_for_bash(self):
        for tp in SIZES:
            self.assertNotIn(b"\r", (LINE / f"config/tp{tp}.env").read_bytes())

    def test_the_image_puts_the_defaults_and_the_kernels_beside_serve_sh(self):
        image = (LINE / "docker/Dockerfile").read_text(encoding="utf-8")
        self.assertIn(
            "COPY v3/config/tp2.env v3/config/tp3.env v3/config/tp4.env /opt/glm53-tf3/\n",
            image,
        )
        self.assertIn(
            "COPY --from=build /out/tp_mailbox.fatbin /opt/glm53-tf3/\n", image
        )
        context = (LINE.parent / ".dockerignore").read_text(encoding="utf-8")
        for tp in SIZES:
            self.assertIn(f"!v3/config/tp{tp}.env\n", context)

    def test_cluster_sh_starts_the_serve_sh_the_image_copies(self):
        image = (LINE / "docker/Dockerfile").read_text(encoding="utf-8")
        dest = re.search(r"^COPY v3/scripts/serve\.sh (\S+)$", image, re.MULTILINE)[1]
        cluster = (LINE / "scripts/cluster.sh").read_text(encoding="utf-8")
        self.assertIn(f"bash {dest} $TP $1 /work/rank.env", cluster)

    def test_cluster_sh_refuses_a_missing_or_open_key_at_work_before_a_rank_starts(
        self,
    ):
        # WORK is the host's directory at /work (create_container.sh), so WORK/rank.key is serve.sh's default key.
        # ClusterTests run the refusals (POSIX); here they are read as text, before the first launch.
        create = (LINE / "scripts/create_container.sh").read_text(encoding="utf-8")
        self.assertIn('-v "$work:/work"', create)
        serve = (LINE / "scripts/serve.sh").read_text(encoding="utf-8")
        self.assertIn("${TF_RANK_SECRET_FILE:-/work/rank.key}", serve)
        cluster = (LINE / "scripts/cluster.sh").read_text(encoding="utf-8")
        launch = cluster.index('launch "$r"')
        for message in (
            "$WORK/rank.key $why; the ranks' key, SETUP.md step 4",
            "'is missing'",
            "'is open to other users (chmod 600 it)'",
        ):
            with self.subTest(message=message):
                self.assertLess(cluster.index(message), launch)

    def test_serve_sh_logs_the_engine_ref_where_the_image_records_it(self):
        image = (LINE / "docker/Dockerfile").read_text(encoding="utf-8")
        dest = re.search(r"^COPY --from=build /out/ENGINE (\S+)$", image, re.MULTILINE)[
            1
        ]
        self.assertIn('printf "engine %s\\nref %s\\n', image)
        serve = (LINE / "scripts/serve.sh").read_text(encoding="utf-8")
        self.assertIn(f"sed -n 's/^ref //p' {dest}", serve)


class ToolDefaultsTests(unittest.TestCase):
    """The tools default to the address, name and reply cap serve.sh gives rank 0's engine."""

    def test_the_clients_default_to_serve_sh_s_address_and_name(self):
        serve = serve_defaults()
        for module in (
            "agent_turns",
            "bench",
            "decode_check",
            "long_input",
            "mojibake",
        ):
            self.assertEqual(
                source_default(module, "BASE"),
                f"http://{serve['host']}:{serve['port']}",
                module,
            )
            self.assertEqual(source_default(module, "MODEL"), serve["name"], module)

    def test_the_tool_gate_relays_to_serve_sh_s_address(self):
        serve = serve_defaults()
        proxy = (LINE / "glm53_tf/tool_gate/proxy.py").read_text(encoding="utf-8")
        self.assertIn(
            f'add_argument("--upstream", default="http://{serve["host"]}:{serve["port"]}")',
            proxy,
        )

    def test_mojibake_asks_for_serve_sh_s_reply_cap(self):
        self.assertEqual(mojibake.MAX_TOKENS, serve_defaults()["max-tokens"])


class ServeScriptTextTests(unittest.TestCase):
    """serve.sh read as text: what ServeTests runs, seen where bash does not run (nt) as well."""

    def test_each_tp_serves_its_checkpoint_at_its_locks_revision(self):
        # config/tp*.env names the TP's checkpoint, from 3.16.0 Jammed XSFP4 NZ5 at TP=2 and XSFP4 at TP=3 and TP=4,
        # and serve.sh none of its own; download and verify-download read the same table for --tp.
        serve = (LINE / "scripts/serve.sh").read_text(encoding="utf-8")
        self.assertNotIn("/hub/models--", serve)
        self.assertIn("CHECKPOINT=${CHECKPOINT:-$release_checkpoint}\n", serve)
        self.assertEqual(sorted(config.TP_CHECKPOINTS), [2, 3, 4])
        self.assertEqual(config.TP_CHECKPOINTS[2], "nz5")
        pattern = (
            r"^CHECKPOINT=/hub/models--([\w.-]+)--([\w.-]+)/snapshots/([0-9a-f]{40})$"
        )
        for tp, name in config.TP_CHECKPOINTS.items():
            with self.subTest(tp=tp):
                text = (LINE / f"config/tp{tp}.env").read_text(encoding="utf-8")
                match = re.search(pattern, text, re.MULTILINE)
                self.assertIsNotNone(match)
                model, revision, _ = config.checkpoint(name, Path("state"))
                self.assertEqual(f"{match[1]}/{match[2]}", model)
                self.assertEqual(match[3], revision)

    def test_serve_sh_reads_images_and_videos_unless_the_rank_file_says_otherwise(self):
        # Unset: --vision. 0: text alone. Every rank the same (the ranks agree on --vision at start); another value,
        # an empty one included, stops serve.sh (test_serve_defaults' ServeTests run it).
        serve = (LINE / "scripts/serve.sh").read_text(encoding="utf-8")
        self.assertIn("vision=${VISION-1}\n", serve)
        self.assertIn('[ "$vision" = 1 ] && args+=(--vision)', serve)
        self.assertEqual(serve.count("--vision"), 1)
        self.assertIn("vision $vision", serve)

    def test_serve_sh_leaves_the_streams_to_the_engine_when_they_are_empty(self):
        # tp*.env names them and the rank file may. Empty: no --parallel, the engine's auto (from the memory free at start).
        serve = (LINE / "scripts/serve.sh").read_text(encoding="utf-8")
        self.assertIn("parallel=${PARALLEL-}\n", serve)
        self.assertIn('[ -n "$parallel" ] && args+=(--parallel "$parallel")', serve)
        self.assertEqual(serve.count("--parallel"), 1)

    def test_serve_sh_sets_the_window_by_tp_unless_the_rank_file_says_otherwise(self):
        # tp*.env: 1,048,576, the model's limit, at every TP size. An empty CONTEXT keeps the file's.
        serve = (LINE / "scripts/serve.sh").read_text(encoding="utf-8")
        self.assertIn("release_context=$CONTEXT\n", serve)
        self.assertIn("context=${CONTEXT:-$release_context}\n", serve)
        self.assertEqual(serve.count("${CONTEXT:-"), 1)
        for tp in sorted(config.TP_CHECKPOINTS):
            text = (LINE / f"config/tp{tp}.env").read_text(encoding="utf-8")
            self.assertIn("CONTEXT=1048576 ", text)

    def test_serve_sh_names_rank_0s_address_once_for_every_tp_size(self):
        serve = (LINE / "scripts/serve.sh").read_text(encoding="utf-8")
        self.assertEqual(serve.count("export NCCL_COMM_ID="), 1)
        self.assertLess(
            serve.index('. "$rank_env"'),
            serve.index("nccl_port=${NCCL_PORT:-29583}\n"),
        )
        self.assertIn('export NCCL_COMM_ID="$MASTER:$nccl_port"\n', serve)
        self.assertIn('--master "$MASTER" --master-port "$nccl_port"', serve)

    def test_serve_sh_places_the_rank_by_flags_not_the_retired_aliases(self):
        # From upstream 1.4.0 the engine refuses TF_GLM_WORLD and TF_GLM_RANK (platform/environment.zig).
        serve = (LINE / "scripts/serve.sh").read_text(encoding="utf-8")
        self.assertIn('args=(--tp "$tp" --rank "$rank"', serve)
        self.assertNotIn("TF_GLM_RANK=", serve)
        self.assertNotIn("TF_GLM_WORLD=", serve)

    def test_serve_sh_refuses_a_missing_or_open_key_before_the_engine(self):
        # ServeTests run the refusals (POSIX); here they are read as text, before the engine starts.
        serve = (LINE / "scripts/serve.sh").read_text(encoding="utf-8")
        self.assertIn(
            "export TF_RANK_SECRET_FILE=${TF_RANK_SECRET_FILE:-/work/rank.key}\n", serve
        )
        engine = serve.index("exec tensorfold-native")
        for message in (
            "TF_RANK_SECRET_FILE: no file $key;",
            "and the engine takes no group or other permission; chmod 600 it",
        ):
            with self.subTest(message=message):
                self.assertLess(serve.index(message), engine)

    def test_serve_sh_reads_the_reasoning_effort_once(self):
        # Unset: high. Empty: no --reasoning-effort, the chat template's own.
        serve = (LINE / "scripts/serve.sh").read_text(encoding="utf-8")
        self.assertIn("effort=${REASONING_EFFORT-high}\n", serve)
        self.assertIn('[ -n "$effort" ] && args+=(--reasoning-effort "$effort")', serve)
        self.assertEqual(serve.count("REASONING_EFFORT-"), 1)

    def test_serve_sh_waits_for_heat_by_the_band_alone(self):
        # 92/88 unless the rank file says otherwise; no ceiling (3.3.0: the engine has no TF_HEAT_CEILING).
        serve = (LINE / "scripts/serve.sh").read_text(encoding="utf-8")
        self.assertIn(
            "TF_HEAT_HIGH=${TF_HEAT_HIGH-92} TF_HEAT_LOW=${TF_HEAT_LOW-88}\n", serve
        )
        self.assertNotIn("TF_HEAT_CEILING", serve)
        self.assertIn('"heat ${TF_HEAT_HIGH:-unset}/${TF_HEAT_LOW:-unset}"', serve)


@unittest.skipIf(os.name == "nt", "runs bash")
class ServeTests(unittest.TestCase):
    def run_serve(
        self,
        tp,
        rank_file="",
        rank="0",
        release=None,
        extra=(),
        key_mode=0o600,
        prepare=None,
    ):
        """serve.sh beside the release's files with the engine stubbed: its exit code, output (the temporary
        folder as ROOT) and errors. Every checkpoint's folder is made under ROOT/hub, which the release's files
        and the rank file name for /hub; release, if given, rewrites tp{tp}.env's text, and extra follows the
        rank file on serve.sh's command line. The rank file names the ranks' key at ROOT/rank.key, made with
        key_mode, or none when key_mode is None (serve.sh's own /work/rank.key, which the runner lacks); prepare,
        if given, gets the temporary folder before serve.sh runs, and the rank file may name it ROOT."""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            shutil.copy(LINE / "scripts/serve.sh", root)
            for n in SIZES:
                text = (LINE / f"config/tp{n}.env").read_text(encoding="utf-8")
                if n == tp and release:
                    text = release(text)
                hub = text.replace("/hub/", f"{root}/hub/")
                (root / f"tp{n}.env").write_text(hub, encoding="utf-8")
            for name in config.CHECKPOINTS:
                (root / folder(name).lstrip("/")).mkdir(parents=True)
            rank_env = root / "rank.env"
            rank_file = rank_file.replace("/hub/", f"{root}/hub/").replace(
                "ROOT/", f"{root}/"
            )
            head = "MASTER=10.0.0.1\n"
            if key_mode is not None:
                key = root / "rank.key"
                key.write_text("k" * 44 + "\n", encoding="utf-8")
                key.chmod(key_mode)
                head += f"TF_RANK_SECRET_FILE={key}\n"
            rank_env.write_text(head + rank_file, encoding="utf-8")
            if prepare:
                prepare(root)
            engine = root / "tensorfold-native"
            engine.write_text(
                '#!/bin/bash\nprintf "arg %s\\n" "$@"\nprintenv\n', encoding="utf-8"
            )
            engine.chmod(0o755)
            run = subprocess.run(
                ["bash", str(root / "serve.sh"), str(tp), rank, str(rank_env), *extra],
                env={"PATH": f"{root}:{os.environ['PATH']}"},
                capture_output=True,
                text=True,
                check=False,
            )
            return (
                run.returncode,
                run.stdout.replace(str(root), "ROOT"),
                run.stderr.replace(str(root), "ROOT"),
            )

    def serve(self, tp, rank_file="", rank="0", extra=()):
        """serve.sh with the engine stubbed: its arguments, environment and start line."""
        code, out, err = self.run_serve(tp, rank_file, rank, extra=extra)
        self.assertEqual(code, 0, err)
        lines = out.splitlines()
        args = [x[4:] for x in lines if x.startswith("arg ")]
        env = dict(
            x.split("=", 1)
            for x in lines
            if "=" in x and not x.startswith(("arg ", "[serve.sh]"))
        )
        start = next(x for x in lines if x.startswith("[serve.sh]"))
        return args, env, start

    def flag(self, args, name):
        return args[args.index(name) + 1] if name in args else None

    def test_tp2_serves_one_person_on_the_share_at_the_whole_window(self):
        args, env, _ = self.serve(2)
        self.assertEqual(self.flag(args, "--context"), "1048576")
        self.assertEqual(self.flag(args, "--parallel"), "4")
        self.assertNotIn("--mtp-confidence", args)
        self.assertEqual(env["TF_KV_SHARE"], "16")
        self.assertEqual(env["TENSORFOLD_PREFILL_SHARE"], "0.7")
        # tp2.env's empty value: off
        self.assertEqual(env["TF_GLM_CHUNK_SOLO"], "")
        self.assertEqual(env["TF_GLM_ROCE_MULTI"], "0")
        self.assertNotIn("TF_TP_MASTER", env)
        self.assertEqual(env["TENSORFOLD_MEMORY_RESERVE_GIB"], "9")

    def test_tp3_serves_several_people_on_the_wire(self):
        args, env, _ = self.serve(3)
        self.assertEqual(self.flag(args, "--context"), "1048576")
        self.assertEqual(self.flag(args, "--parallel"), "8")
        self.assertEqual(self.flag(args, "--mtp-confidence"), "0.5")
        self.assertEqual(env["TF_KV_SHARE"], "32")
        self.assertEqual(env["TF_GLM_ROCE_MULTI"], "1")
        self.assertEqual(env["TF_TP_MASTER"], "10.0.0.1")
        self.assertEqual(env["TF_TP_KERNEL_IMAGE"], "ROOT/tp_mailbox.fatbin")
        self.assertEqual(env["TF_TP_ROCE_FALLBACK"], "error")
        self.assertEqual(env["TENSORFOLD_MEMORY_RESERVE_GIB"], "16")

    def test_tp4_serves_tp3s_values_with_the_wire_off_and_14_gib_reserved(self):
        args, env, _ = self.serve(4)
        self.assertEqual(self.flag(args, "--context"), "1048576")
        self.assertEqual(self.flag(args, "--parallel"), "8")
        self.assertEqual(self.flag(args, "--mtp-confidence"), "0.5")
        self.assertEqual(env["TF_KV_SHARE"], "32")
        self.assertEqual(env["TENSORFOLD_PREFILL_SHARE"], "0.7")
        self.assertEqual(env["TF_GLM_ROCE_MULTI"], "0")
        for key in WIRE:
            self.assertNotIn(key, env)
        self.assertEqual(env["TENSORFOLD_MEMORY_RESERVE_GIB"], "14")
        self.assertEqual(self.flag(args, "--tp"), "4")

    def test_each_rank_of_a_tp_starts_and_no_other(self):
        for tp in SIZES:
            for rank in range(tp):
                with self.subTest(tp=tp, rank=rank):
                    args = self.serve(tp, rank=str(rank))[0]
                    self.assertEqual(self.flag(args, "--rank"), str(rank))
        code, out, err = self.run_serve(3, rank="3")
        self.assertEqual(code, 2, err)
        self.assertIn("rank 3 is outside TP=3", err)
        self.assertNotIn("[serve.sh]", out)
        code, _, err = self.run_serve(4, rank="4")
        self.assertEqual(code, 2, err)
        self.assertIn("rank is 0, 1, 2 or 3, not '4'", err)
        for tp in (1, 5):
            with self.subTest(tp=tp):
                code, _, err = self.run_serve(tp)
                self.assertEqual(code, 2, err)
                self.assertIn(f"TP is 2, 3 or 4, not '{tp}'", err)

    def test_the_rank_file_wins(self):
        args, env, _ = self.serve(
            2, "PARALLEL=2\nTF_KV_SHARE=8\nCONTEXT=262144\nMTP_CONFIDENCE=0.6\n"
        )
        self.assertEqual(self.flag(args, "--parallel"), "2")
        self.assertEqual(self.flag(args, "--context"), "262144")
        self.assertEqual(self.flag(args, "--mtp-confidence"), "0.6")
        self.assertEqual(env["TF_KV_SHARE"], "8")

    def test_each_tp_serves_its_checkpoint_and_one_line_serves_another(self):
        # From 3.16.0 Jammed XSFP4 NZ5 at TP=2 and XSFP4 at TP=3 and TP=4 (tp*.env); the rank file's CHECKPOINT line
        # changes that and nothing else, and an empty one keeps the TP's.
        for tp in SIZES:
            own = config.TP_CHECKPOINTS[tp]
            other = "jammed"
            with self.subTest(tp=tp):
                base, _, start = self.serve(tp)
                self.assertEqual(base[:2], ["serve", "ROOT" + folder(own)])
                self.assertTrue(start.endswith(f" checkpoint ROOT{folder(own)}"), start)
                args = self.serve(tp, f"CHECKPOINT={folder(other)}\n")[0]
                self.assertEqual(args[:2], ["serve", "ROOT" + folder(other)])
                self.assertEqual(args[2:], base[2:])
                self.assertEqual(self.serve(tp, "CHECKPOINT=\n")[0], base)
        self.assertEqual(config.TP_CHECKPOINTS[2], "nz5")

    def test_the_tps_own_folder_missing_stops_the_start_and_names_its_download(self):
        def gone(text):
            return re.sub(r"(/snapshots/)[0-9a-f]{40}", r"\g<1>" + "0" * 40, text)

        code, out, err = self.run_serve(2, release=gone)
        self.assertEqual(code, 2, err)
        self.assertIn("CHECKPOINT: no folder", err)
        self.assertIn("download --tp 2", err)
        self.assertNotIn("[serve.sh]", out)

    def test_a_rank_files_folder_missing_stops_the_start_without_naming_the_tps_download(
        self,
    ):
        # --tp fetches the TP's own checkpoint, which is not the one the rank file names.
        code, out, err = self.run_serve(2, "CHECKPOINT=/hub/models--a--b/snapshots/0\n")
        self.assertEqual(code, 2, err)
        self.assertIn("CHECKPOINT: no folder", err)
        self.assertIn("the rank file names it", err)
        self.assertIn("download --checkpoint", err)
        self.assertNotIn("download --tp", err)
        self.assertNotIn("[serve.sh]", out)

    def test_the_engine_gets_none_of_serve_shs_own_variables(self):
        for tp in SIZES:
            with self.subTest(tp=tp):
                env = self.serve(tp)[1]
                self.assertNotIn("release_context", env)
                self.assertNotIn("release_checkpoint", env)

    def test_a_release_file_without_a_checkpoint_stops_the_start(self):
        code, out, err = self.run_serve(
            3, release=lambda text: re.sub(r"(?m)^CHECKPOINT=.*\n", "", text)
        )
        self.assertNotEqual(code, 0)
        self.assertIn("tp3.env names no CHECKPOINT", err)
        self.assertNotIn("[serve.sh]", out)

    def test_an_empty_value_turns_a_number_or_word_setting_off(self):
        args, env, _ = self.serve(
            3,
            "PARALLEL=\nTF_KV_SHARE=\nTENSORFOLD_PREFILL_SHARE=\nMTP_CONFIDENCE=\nTF_GLM_ROCE_MULTI=0\n"
            "TENSORFOLD_MEMORY_RESERVE_GIB=\n",
        )
        self.assertNotIn("--parallel", args)
        self.assertNotIn("--mtp-confidence", args)
        off = (
            "TF_KV_SHARE",
            "TENSORFOLD_PREFILL_SHARE",
            "TF_GLM_CHUNK_SOLO",
        )
        # From upstream 1.2.6 the engine reads an empty value as unset, so serve.sh passes it on as it is.
        for key in off + ("TENSORFOLD_MEMORY_RESERVE_GIB",):
            self.assertEqual(env[key], "", key)
        for key in WIRE:
            self.assertNotIn(key, env)

    def test_the_heat_bands_reach_the_engine_and_empty_ones_reach_it_empty(self):
        _, env, start = self.serve(3)
        self.assertEqual((env["TF_HEAT_HIGH"], env["TF_HEAT_LOW"]), ("92", "88"))
        self.assertIn("heat 92/88", start)
        _, env, start = self.serve(3, "TF_HEAT_HIGH=\nTF_HEAT_LOW=\n")
        self.assertEqual((env["TF_HEAT_HIGH"], env["TF_HEAT_LOW"]), ("", ""))
        self.assertIn("heat unset/unset", start)

    def test_an_empty_context_keeps_the_releases_window(self):
        args, _, _ = self.serve(2, "CONTEXT=\n")
        self.assertEqual(self.flag(args, "--context"), "1048576")

    def test_the_on_off_settings_take_one_or_zero(self):
        for name in (
            "VISION",
            "TF_GLM_ROCE_MULTI",
            "TF_GLM_PROMPT_PAIR",
            "TF_GLM_L2PF",
            "TF_GLM_INDEX_NAN",
            "TF_GLM_COPIES",
            "TF_GLM_COPY_SHARE",
        ):
            for value in ("0", "1"):
                with self.subTest(name=name, value=value):
                    _, env, _ = self.serve(3, f"{name}={value}\n")
                    if name != "VISION":
                        self.assertEqual(env[name], value)
            for value in ("", "yes", "true", "2", "off"):
                with self.subTest(name=name, value=value):
                    code, out, err = self.run_serve(3, f"{name}={value}\n")
                    self.assertEqual(code, 2, err)
                    self.assertIn(f"{name}: 0 or 1", err)
                    self.assertNotIn("[serve.sh]", out)

    def test_an_empty_on_off_value_says_to_write_a_zero(self):
        _, _, err = self.run_serve(2, "VISION=\n")
        self.assertIn("write VISION=0", err)

    def test_vision_is_on_unless_a_zero_turns_it_off(self):
        args, _, start = self.serve(2)
        self.assertIn("--vision", args)
        self.assertIn("vision 1", start)
        args, _, start = self.serve(2, "VISION=0\n")
        self.assertNotIn("--vision", args)
        self.assertIn("vision 0", start)

    def test_the_index_nan_and_the_copies_reach_every_rank_and_a_rank_file_flips_them(
        self,
    ):
        # serve.sh passes TF_GLM_COPY_SHARE=1 without TF_GLM_COPIES=1 on to the engine, which refuses it.
        names = ("TF_GLM_INDEX_NAN", "TF_GLM_COPIES", "TF_GLM_COPY_SHARE")
        for tp in SIZES:
            for rank in range(tp):
                with self.subTest(tp=tp, rank=rank):
                    env = self.serve(tp, rank=str(rank))[1]
                    self.assertEqual([env[n] for n in names], ["1", "1", "1"])
        env = self.serve(2, "TF_GLM_INDEX_NAN=0\n")[1]
        self.assertEqual([env[n] for n in names], ["0", "1", "1"])
        env = self.serve(2, "TF_GLM_COPIES=0\nTF_GLM_COPY_SHARE=0\n")[1]
        self.assertEqual([env[n] for n in names], ["1", "0", "0"])
        env = self.serve(2, "TF_GLM_COPIES=0\n")[1]
        self.assertEqual((env["TF_GLM_COPIES"], env["TF_GLM_COPY_SHARE"]), ("0", "1"))

    def test_the_wire_can_be_turned_off_with_a_zero(self):
        _, env, _ = self.serve(3, "TF_GLM_ROCE_MULTI=0\n")
        self.assertEqual(env["TF_GLM_ROCE_MULTI"], "0")
        for key in WIRE:
            self.assertNotIn(key, env)

    def test_the_wire_takes_its_port_and_plan_timeout_from_serve_sh(self):
        _, env, _ = self.serve(3)
        self.assertEqual(env["TF_TP_PORT"], "29640")
        self.assertEqual(env["TF_TP_PLAN_TIMEOUT"], "900")

    def test_the_reasoning_effort_is_high_unless_the_rank_file_says_otherwise(self):
        args, _, _ = self.serve(3)
        self.assertEqual(self.flag(args, "--reasoning-effort"), "high")
        args, _, _ = self.serve(3, "REASONING_EFFORT=low\n")
        self.assertEqual(self.flag(args, "--reasoning-effort"), "low")
        # Empty: no flag, so the chat template's own effort.
        args, _, _ = self.serve(3, "REASONING_EFFORT=\n")
        self.assertNotIn("--reasoning-effort", args)

    def test_the_wires_settings_can_be_named_in_the_rank_file(self):
        _, env, _ = self.serve(3, "TF_TP_PORT=29700\nTF_TP_ROCE_FALLBACK=nccl\n")
        self.assertEqual(env["TF_TP_PORT"], "29700")
        self.assertEqual(env["TF_TP_ROCE_FALLBACK"], "nccl")

    def test_the_start_line_shows_what_was_resolved(self):
        _, _, start = self.serve(2)
        for shown in (
            "context 1048576",
            "parallel 4",
            "kept 16",
            "prefill-share 0.7",
            "solo unset",
            "mtp-confidence unset",
            "wire 0",
            "reserve 9",
            "index-nan 1 copies 1 copy-share 1",
            "rank-key ROOT/rank.key",
        ):
            self.assertIn(shown, start)
        _, _, start = self.serve(3, "PARALLEL=\nTF_GLM_COPIES=0\nTF_GLM_COPY_SHARE=0\n")
        for shown in (
            "index-nan 1 copies 0 copy-share 0",
            "parallel auto",
            "mtp-confidence 0.5",
            "wire 1",
            "solo unset",
            "reserve 16",
        ):
            self.assertIn(shown, start)

    def test_the_engine_serves_glm_tf_on_the_loopback_unless_the_rank_file_says_otherwise(
        self,
    ):
        args, _, _ = self.serve(3)
        self.assertEqual(args[0], "serve")
        for name, value in (
            ("--name", "glm-tf"),
            ("--host", "127.0.0.1"),
            ("--port", "8095"),
            ("--max-tokens", "32768"),
        ):
            self.assertEqual(self.flag(args, name), value, name)
        self.assertIn("--no-update-check", args)
        self.assertNotIn("--api-key-file", args)
        args, _, _ = self.serve(
            3, "MODEL_NAME=m\nHOST=0.0.0.0\nPORT=9000\nAPI_KEY_FILE=/run/key\n"
        )
        for name, value in (
            ("--name", "m"),
            ("--host", "0.0.0.0"),
            ("--port", "9000"),
            ("--api-key-file", "/run/key"),
        ):
            self.assertEqual(self.flag(args, name), value, name)

    def test_the_engine_takes_its_place_from_the_flags_at_rank_0s_address(self):
        # From upstream 1.4.0 the engine refuses TF_GLM_WORLD and TF_GLM_RANK; --master with --master-port names the
        # NCCL_COMM_ID serve.sh exports, which the engine keeps as it is equal (cuda/rendezvous.zig), and the liveness
        # lines take the port after it.
        for tp in SIZES:
            for rank in range(tp):
                with self.subTest(tp=tp, rank=rank):
                    args, env, _ = self.serve(tp, rank=str(rank))
                    self.assertEqual(
                        args[2:10],
                        ["--tp", str(tp), "--rank", str(rank), "--master", "10.0.0.1"]
                        + ["--master-port", "29583"],
                    )
                    self.assertEqual(env["NCCL_COMM_ID"], "10.0.0.1:29583")
                    self.assertNotIn("TF_GLM_WORLD", env)
                    self.assertNotIn("TF_GLM_RANK", env)
        args, env, _ = self.serve(2, "NCCL_PORT=29600\n")
        self.assertEqual(self.flag(args, "--master-port"), "29600")
        self.assertEqual(env["NCCL_COMM_ID"], "10.0.0.1:29600")

    def test_the_engine_gets_the_ranks_key_the_rank_file_names(self):
        _, env, start = self.serve(3)
        self.assertEqual(env["TF_RANK_SECRET_FILE"], "ROOT/rank.key")
        self.assertIn("rank-key ROOT/rank.key", start)

    def test_without_a_line_the_ranks_key_is_work_rank_key(self):
        # An empty line keeps it too: every group here spans hosts, so a rank never goes without a key.
        for rank_file in ("", "TF_RANK_SECRET_FILE=\n"):
            with self.subTest(rank_file=rank_file):
                code, out, err = self.run_serve(2, rank_file, key_mode=None)
                self.assertEqual(code, 2, err)
                self.assertIn("TF_RANK_SECRET_FILE: no file /work/rank.key;", err)
                self.assertNotIn("[serve.sh]", out)

    def test_a_missing_key_stops_the_start_and_says_how_to_make_one(self):
        code, out, err = self.run_serve(2, "TF_RANK_SECRET_FILE=ROOT/none.key\n")
        self.assertEqual(code, 2, err)
        self.assertIn("TF_RANK_SECRET_FILE: no file ROOT/none.key;", err)
        self.assertIn("umask 077; head -c 32 /dev/urandom | base64 > rank.key", err)
        self.assertEqual(len(err.splitlines()), 1, err)
        self.assertNotIn("[serve.sh]", out)

    def test_a_key_with_any_group_or_other_bit_stops_the_start(self):
        # As rank_key.zig: the mode masked with 077 must be 0, so 0400 and 0700 pass and a group's x does not.
        for mode in (0o600, 0o400, 0o700):
            with self.subTest(mode=oct(mode)):
                code, _, err = self.run_serve(2, key_mode=mode)
                self.assertEqual(code, 0, err)
        for mode in (0o644, 0o640, 0o604, 0o610, 0o601, 0o660):
            with self.subTest(mode=oct(mode)):
                code, out, err = self.run_serve(2, key_mode=mode)
                self.assertEqual(code, 2, err)
                self.assertIn(
                    f"TF_RANK_SECRET_FILE: ROOT/rank.key is mode {mode:o},", err
                )
                self.assertIn("chmod 600", err)
                self.assertNotIn("[serve.sh]", out)

    def test_a_link_to_a_private_key_serves_and_a_folder_does_not(self):
        # The engine opens the key through links (secret mounts are links) and reads the file's own mode.
        def link(root):
            (root / "link.key").symlink_to(root / "rank.key")
            (root / "folder.key").mkdir(mode=0o700)

        code, out, err = self.run_serve(
            2, "TF_RANK_SECRET_FILE=ROOT/link.key\n", prepare=link
        )
        self.assertEqual(code, 0, err)
        self.assertIn("rank-key ROOT/link.key", out)
        code, out, err = self.run_serve(
            2, "TF_RANK_SECRET_FILE=ROOT/folder.key\n", prepare=link
        )
        self.assertEqual(code, 2, err)
        self.assertIn("TF_RANK_SECRET_FILE: no file ROOT/folder.key;", err)

    def test_more_arguments_go_to_the_engine_last(self):
        args, _, _ = self.serve(2, extra=("--alias", "x"))
        self.assertEqual(args[-2:], ["--alias", "x"])
        self.assertEqual(args.count("--alias"), 1)


class ReadmeDefaultsTests(unittest.TestCase):
    """The READMEs' serving defaults say what tp2.env and tp3.env set."""

    def table(self, name):
        text = (LINE / name).read_text(encoding="utf-8")
        start = text.index("| TP=2", text.index("/tp2.env)"))
        return text[start : text.index("\n\n", start)]

    def test_both_tables_give_each_tp_sizes_values(self):
        two, three = defaults(2), defaults(3)
        for name in ("README.md", "README.ja.md"):
            table = self.table(name)
            for tp in (two, three):
                self.assertIn(f"{int(tp['CONTEXT']):,}", table, name)
                self.assertIn(f"TF_KV_SHARE={tp['TF_KV_SHARE']}", table, name)
                self.assertIn(
                    f"TENSORFOLD_PREFILL_SHARE={tp['TENSORFOLD_PREFILL_SHARE']}",
                    table,
                    name,
                )
            self.assertIn(
                f"TF_GLM_ROCE_MULTI={three['TF_GLM_ROCE_MULTI']}", table, name
            )
            self.assertIn(
                f"| {two['TENSORFOLD_MEMORY_RESERVE_GIB']} GiB | {three['TENSORFOLD_MEMORY_RESERVE_GIB']} GiB |",
                table,
                name,
            )
            self.assertIn(
                three["MTP_CONFIDENCE"],
                table.split("MTP_CONFIDENCE")[0].rsplit("|", 1)[1],
                name,
            )
            row = next(x for x in table.splitlines() if "`--parallel`" in x).split("|")
            self.assertRegex(row[2], rf"^ {two['PARALLEL']}\b", name)
            self.assertRegex(row[3], rf"^ {three['PARALLEL']}\b", name)

    def test_both_tables_give_the_switches_every_size_sets(self):
        # From 3.17.0 the same value at every size (ReleaseDefaultsTests), so one mention a table.
        for name in ("README.md", "README.ja.md"):
            table = self.table(name)
            for key in ("TF_GLM_INDEX_NAN", "TF_GLM_COPIES", "TF_GLM_COPY_SHARE"):
                self.assertIn(f"{key}={defaults(2)[key]}", table, name)


if __name__ == "__main__":
    unittest.main()
