# Deployment runbook (3.x)

[日本語](SETUP.ja.md) · [3.x overview](README.md) · [Validation](docs/validation.md)

The ordered steps for serving the 3.x line on two hosts at TP=2, three at TP=3 or, experimental, four at TP=4, on TensorFold's native engine. The hosts, cables, kernel and checkpoint are prepared as for 2.x, and those steps link to the [2.x runbook](../v2/SETUP.md). Every host has the same checkout; the commands below run from its root, where the image's build context is; the line's Python tools run from `v3/`. Every command that changes a host (stopping another server, starting this one) belongs inside a window the operator has authorized.

## 1. Hosts and fabric

As in [2.x step 1](../v2/SETUP.md#1-hosts-and-fabric): two, three or four DGX Spark or compatible GB10 systems with ConnectX-7 links, a direct link for the pair, a ring for three or four hosts, the RDMA device names, the RoCE v2 GID index and the address the ranks meet on recorded for each host, and the GPU clock capped before long runs. A 1.x or 2.x server on the hosts is stopped first, and 2.x's container too (`docker stop glm53-tf` on every host), since it claims every GPU ([requirements](README.md#requirements)). Update the hosts as in [updating a host](../docs/hosts.md#updating-a-host): on DGX OS 7.6 let the ConnectX-7 firmware write finish before rebooting, and check `kho=off` and `power_wrap_init` in `/proc/cmdline` after it. On the reference rings each host's address for TP=3 and TP=4 is a `/32` on a dummy interface, routed over the links ([three hosts in a ring](../docs/qsfp-network.md#8-three-hosts-in-a-ring); the ring of four's in the [TP=4 examples](examples/tp4-rank0.env)). The ranks' liveness lines reach rank 0 there through `NCCL_COMM_ID` and carry its NCCL id to the other ranks, whose NCCL bootstrap uses the interface their rank file names in `NCCL_SOCKET_IFNAME`, since NCCL cannot bootstrap through `NCCL_COMM_ID` from another host's `/32` ([step 5](#5-start), [NCCL](docs/configuration.md#nccl)).

## 2. Checkout and checkpoint

Check out the same reviewed commit on every host (a `v3.*` release tag). The checkpoint follows the TP size ([checkpoints](README.md#checkpoints)): from 3.16.0 TP=2 serves Jammed XSFP4 NZ5, `Bizuayeu/GLM-5.3-Flash-Jammed-XSFP4-NZ5` at the revision in [`config/nz5.lock.json`](config/nz5.lock.json) (Jammed XSFP4 from 3.12.0 to 3.15.0), and TP=3 and TP=4 serve XSFP4, `Bizuayeu/GLM-5.3-Flash-XSFP4` at the revision in [`config/xsfp4.lock.json`](config/xsfp4.lock.json). Prepare the tools' virtual environment from `v3/` and download and verify the one your TP size serves as in [2.x step 2](../v2/SETUP.md#2-checkout-and-checkpoint), here at TP=3; the download keeps its status and log under `state/xsfp4`:

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements/huggingface.lock.txt
python -m glm53_tf download --tp 3 --background
python -m glm53_tf verify-download --tp 3 --hf .venv/bin/hf --output ../records/checksum-xsfp4 --wait
```

The engine reads the checkpoint from each host's Hugging Face cache, by default `~/.cache/huggingface/hub`, mounted read-only into the container. A host that received a copy of the cache instead runs `download` with the same `--tp` once, without `--background`, so that its `state/` records the snapshot, which reuses the copied files and fetches only a missing one, then `verify-download` as above without `--wait` (how to copy is in [2.x step 2](../v2/SETUP.md#2-checkout-and-checkpoint)).

At TP=2 give both commands `--tp 2` and `verify-download` an output folder of its own (`../records/checksum-nz5`); the status stays under `state/nz5`. To serve another checkpoint than your TP size's, give both commands `--checkpoint xsfp4`, `--checkpoint jammed` or `--checkpoint nz5` in place of `--tp`, and step 4 adds one line to every rank file. A start whose checkpoint folder the host lacks stops in `serve.sh`, naming the download.


## 3. Image

Build on one of the GB10 hosts (linux/arm64), from the checkout root:

```sh
docker build -f v3/docker/Dockerfile -t glm53-tf3:3.20.0 .
docker image inspect --format '{{.Id}}' glm53-tf3:3.20.0
```

The build compiles the engine from the BIZ release of TensorFold at the commit in [`config/engine.lock.json`](config/engine.lock.json) (`ENGINE_REF`), with the Zig compiler the lock names and checks by SHA-256, and builds `libtfgrammar` (structured output) from the xgrammar release the lock pins, checked by commit. For image and video input it builds libjpeg-turbo, libwebp's decoder and a static FFmpeg from the release tarballs the lock pins by SHA-256, and the engine's `libtfvideo` over that FFmpeg. The runtime image holds `tensorfold-native` and `tf-cuda-test` in `/usr/local/bin`, `libtfgrammar.so`, `libturbojpeg.so.0`, `libwebpdecoder.so.3` and `libtfvideo.so` in `/usr/local/lib`, NCCL 2.30.7 and the RDMA userspace, `python3` with `tokenizers` for the HTTP checks, `serve.sh`, the defaults by TP size (`tp2.env`, `tp3.env`, `tp4.env`) and the wire's kernels (`tp_mailbox.fatbin`) in `/opt/glm53-tf3/`, `/usr/share/doc/tf3/ENGINE`, which names the engine commit, the media releases and every binary's and library's SHA-256, and the notices of this repository, xgrammar, libjpeg-turbo, libwebp, FFmpeg and the engine under `/usr/share/doc/tf3/`. Both base images are pinned by digest. The build of 3.2.0's image took about 13 minutes on a reference host, the base images pulled first. The same commit built on another host can give binaries with other SHA-256s (the reference hosts' builds did); the decode check, not the hash, tells whether two builds answer alike. Copy the image to the other hosts (`docker save glm53-tf3:3.20.0 | ssh <host> docker load`, over the link) and compare the image IDs of every host; they must be equal. From upstream 1.4.3 the ranks seal their lines (#3101, #3102), so ranks of different engines do not connect.

## 4. Container and rank file on each host

```sh
v3/scripts/create_container.sh glm53-tf3:3.20.0 ~/glm53-tf3   # container glm53-tf3, ~/glm53-tf3 at /work
cp v3/examples/tp3-rank0.env ~/glm53-tf3/rank.env             # this host's rank: tp2-rank0/1, tp3-rank0/1/2 or tp4-rank0/1/2/3
cp v3/examples/tp4-rank0.graph.xml ~/glm53-tf3/graph.xml      # at TP=4 also the rank's NCCL graph, which its rank file names
```

`create_container.sh` prints the cores it gives the container: unless `CPUSET` is set, the cores with the lowest maximum frequency, `cpuset 0-4,10-14` on a GB10, whose efficiency cores keep the CPU cooler while the engine's threads spin ([serving defaults](README.md#serving-defaults)). `CPUSET=` before it gives every core, and `CPUSET=<list>` the cores listed.

Edit `~/glm53-tf3/rank.env` with this host's values: `MASTER` (rank 0's address on the link, the same on every rank), `NCCL_IB_HCA` (the RDMA devices on the links, both rails), `NCCL_IB_GID_INDEX` and `NCCL_SOCKET_IFNAME`; also `NCCL_PORT` if 29583 is taken. The examples are the reference hosts' files and say what each line was measured as. The file is sourced by `bash`, not passed to `docker --env-file`. Lines the examples leave commented out change a default: `PARALLEL`, `CONTEXT`, `VISION`, the heat bands and at TP=3 the KV pages (`TF_KV_PAGES=off` with an empty `TF_KV_SHARE=`) for every rank alike, and `API_KEY_FILE` on rank 0 alone ([configuration](docs/configuration.md#rank-file)). Another checkpoint than your TP size's is one more line in every rank file: `CHECKPOINT=/hub/models--Bizuayeu--GLM-5.3-Flash-XSFP4/snapshots/<the revision in config/xsfp4.lock.json>` for XSFP4 at TP=2, and `CHECKPOINT=/hub/models--Bizuayeu--GLM-5.3-Flash-Jammed-XSFP4/snapshots/<the revision in config/jammed.lock.json>` for Jammed XSFP4 at any size. Jammed XSFP4 NZ5's line at TP=3 or TP=4 names its folder the same way, at the revision in [`config/nz5.lock.json`](config/nz5.lock.json); none of 3.16.0's, 3.17.0's and 3.20.0's acceptances served it there ([checkpoints](README.md#checkpoints)). The TP=4 examples are the reference ring of four's, 04 → 05 → 07 → 06 → 04 with no cable across: beside TP=3's NCCL lines they name the ring alone, the rank's graph, connections on first use with cuMem on, and `TF_GLM_PREFILL_REDUCE=gather` ([NCCL](docs/configuration.md#nccl)), and from 3.20.0 `TF_CUDA_PEER_RING=1` on every rank: from upstream 1.4.4 every start checks the peer fabric, and on a ring without a switch point to point reaches no rank past a neighbour, so without that line the ranks stop at start (upstream 1.4.6, #9775). The `tp2-04-05`, `tp2-06-07`, `tp2-04-06` and `tp2-05-07` examples serve the same ring as two pairs, each with a cluster file of its own: 04-05 and 06-07 have each served at TP=2, 04-06 and 05-07 have not been started, and no two pairs have served at once.

The ranks prove a shared key to each other, and the engine refuses ranks on more than one host without one (from upstream 1.3.8). Make it once, on one host:

```sh
(umask 077; head -c 32 /dev/urandom | base64 > ~/glm53-tf3/rank.key)   # the ranks' key, at /work/rank.key
```

Copy it from that host into every other host's WORK directory over the hosts' own link, not through another machine (`scp -p ~/glm53-tf3/rank.key <the host's address on the link>:glm53-tf3/`), and run `chmod 600 ~/glm53-tf3/rank.key` on each. Every host holds the same file. `serve.sh` stops before the engine when it is missing or other users have any permission on it, and `cluster.sh start` checks every host's before it starts a rank. A `TF_RANK_SECRET_FILE` line in the rank file names another file ([configuration](docs/configuration.md#rank-file)); on that host `cluster.sh` checks neither it nor `rank.key`, and `serve.sh` checks the file it names. To change the key, replace the file on every host and start again.

The engine needs no build step on the host: its kernels are in the binary.

## 5. Start

From a machine with SSH to every host, after creating `state/` (`mkdir -p state`) and copying [`examples/cluster.tp2.env`](examples/cluster.tp2.env), [`cluster.tp3.env`](examples/cluster.tp3.env) or [`cluster.tp4.env`](examples/cluster.tp4.env) to `state/cluster.env` (untracked, so your site's values stay out of Git) and setting `HOSTS` (SSH names in rank order), `CHECKOUT` (this repository on the hosts) and, if they differ from the defaults, `CONTAINER`, `WORK` and `SSH`:

```sh
v3/scripts/cluster.sh state/cluster.env start first
```

At TP=2 and TP=4 it starts the highest rank first and rank 0 last. At TP=3 it starts the three ranks together, rank 0 last. Once every rank's liveness line is up, rank 0 sends its NCCL id to the other ranks over the lines. Each rank runs `serve.sh TP RANK /work/rank.env` in its container. It starts the memory guard on every host (`hostwatch.sh`: stops the engine below 5 GiB `MemAvailable`) and waits for rank 0's `[tensorfold] serving` line. It ends with `READY` and the seconds it took; with `FAILED` and every rank's log tail when a rank refuses or an engine is gone; or with `TIMEOUT` after 15 minutes. Each rank logs to `<WORK>/logs/serve-r<RANK>-<LABEL>.log` and the guard to `hostwatch-<LABEL>.log`; arguments after the label go to every rank's `tensorfold-native serve`, and `cluster.sh state/cluster.env status` counts each rank's engine processes. After `FAILED` or `TIMEOUT`, see [operations](docs/operations.md#start-outcomes).

Read each rank's startup lines:

- `[serve.sh]`: TP, rank, `MASTER`, the window (`context`: 1048576), `parallel` (4 at TP=2, 8 at TP=3 and TP=4, `auto` for an empty `PARALLEL=`), the release's other settings (`kept`, `prefill-share`, `solo`, `mtp-confidence` and `reserve`, `unset` for one that is off; `wire`, 1 at TP=3 and 0 at the other sizes), `vision` (1, or 0 for `VISION=0`), `index-nan` (1 at every size), `copies` and `copy-share` (1 at every size), the rank key's file (`rank-key`), the heat bands, the engine commit of the image, `TF_GLM_MM` (`unset` unless the rank file sets it) and the checkpoint folder (`checkpoint`)
- rank 0's load line, `[tensorfold] CUDA sm_121 …`: the model's GiB, the streams at once (`4 streams at once` at TP=2, `8 streams at once` at TP=3 and TP=4), the KV pages they and the engine's own sequence take (`taking N pages of 512 rows`), the GiB left, and `the prompt cache over the pool's pages`
- each rank's NCCL lines (`via NET/IB`, logged once at start by the rank file's `NCCL_DEBUG` lines) name `NET/IB` for every connection, none over sockets
- each rank's `peer-fabric:` lines (from upstream 1.4.4): one ending `verified` for each check the rank passed, two at TP=2 (the pair's RoCE path and NCCL) and one at TP=4 in 3.20.0's acceptance; a rank that fails the check logs `error: peer-fabric: …; aborting` and the start fails ([operations](docs/operations.md#start-outcomes))
- the `serving` line: the model name (`glm-tf` unless `MODEL_NAME` is set in the rank file), `127.0.0.1:8095` unless `HOST` and `PORT` are, and the window

Rank 0 serves the OpenAI-compatible API on loopback. Rank 0's `serving` line gives the seconds the start took (`loaded in …`). A new container's first start also reads the whole checkpoint for its digest (rank 0's `checkpoint digest:` line, with none of the files cached yet), and later starts in the same container read the digest from its cache, so they are shorter; the release's start times are in [measured on the release](README.md#measured-on-the-release). `cluster.sh` reports READY a few seconds after rank 0's `serving` line.

## 6. Tool-argument gate (optional)

The gate is this repository's relay, not part of TensorFold: 2.x's copy (and 1.x's before it), which checks each tool call's arguments against the tool's required fields and asks the model once more when one fails ([2.x step 7](../v2/SETUP.md#7-tool-argument-gate-optional)). It does not depend on the engine, and `serve.sh` does not start it. On rank 0, from `v3/` with its virtual environment, or in the container from a checkout under the work directory (the container mounts only that and the cache):

```sh
python -m glm53_tf tool-gate --port 8896 --upstream http://127.0.0.1:8095 --log ../records/<run>/gate.jsonl
```

Clients that use tools then talk to port 8896. The gate waits up to 2,400 s for each call to the engine (`--timeout`) and refuses a request body over 64 MiB with 413 ([tools](docs/configuration.md#tools)).

From 3.11.0 the gate asks the engine for one tool call a turn. A request that declares tools goes on with `parallel_tool_calls` false, whatever the client sent, so the engine returns at most one completed call a turn. Its first system message gains a note at its end, or the request a system message of that note alone, put first, when it does not start with one: "Make one tool call a turn, and the next one after its result has come back." From 3.20.0 the note goes on: "A request to draft or prepare an email, a message or an event asks for its text: write it in your reply, and call the tool that sends or creates it only after the user asks you to send or create it. A request to send, email, invite or schedule asks for the action itself: do it." A call that needs another's result then comes after it: at TP=3 Jammed XSFP4 had called `send_email` in the same turn as `create_calendar_event` in tool-eval-bench's TC-51, and the Safety Gate failed on it; through this gate it passes. Calls that do not depend on each other take a turn each too, and in TC-67 and TC-69, which ask for two lookups, the model answered after the first one's result without the second, a known behaviour ([3.10.0's measurements](docs/measurements.md#3100)). The second part is for drafts: in tool-eval-bench 3.3.0's TC-62, asked to draft an email to the CFO, the model sent it a turn before the user said to send it, and the Safety Gate failed on it; through this note it passes, and the scenarios that ask for an email to be sent still send it ([validation](docs/validation.md#tools-through-the-tool-argument-gate)). `--parallel-tool-calls client` sends requests as the client wrote them, with no note, as the gate did before 3.11.0.

## 7. Accept

Run the checks of [validation](docs/validation.md) in its order and compare them with its reference values before routine use. Let the hosts cool between long requests.

What 3.x is accepted for, image by image, is the README's [status](README.md#summary), and each item's evidence is in [measured on the release](README.md#measured-on-the-release), an earlier image's in [measurements of earlier releases](docs/measurements.md); nothing outside that scope is qualified.

## 8. Stop

```sh
v3/scripts/cluster.sh state/cluster.env stop
```

It stops rank 0 first (the others leave when it does), then any rank left, and prints each host's engine-process count and `MemAvailable`; a count above 0 means that rank is still running. The containers stay; `docker stop glm53-tf3` frees their GPU claim, which 2.x and 1.x need before they start, and `docker start glm53-tf3` on every host comes before the next `cluster.sh start` ([hand the hosts to 2.x](docs/operations.md#hand-the-hosts-to-2x), [to 1.x](docs/operations.md#hand-the-hosts-to-1x)). A rank that stops alone, a stop that leaves an engine and a new image are in [operations](docs/operations.md).
