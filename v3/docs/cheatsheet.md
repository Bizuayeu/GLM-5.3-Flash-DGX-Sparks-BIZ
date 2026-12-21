# Cheatsheet (3.x)

[日本語](cheatsheet.ja.md) · [3.x overview](../README.md) · [Configuration](configuration.md) · [Operations](operations.md)

What this line's setup does beyond [upstream TensorFold's own recipe](https://github.com/ashhart/TensorFold/blob/main/docs/recipes/glm-5.3-flash-cuda.md), as lines to copy: a rank file line, an argument after `cluster.sh`'s label or a command. Each item says what it costs and links where it was measured, and an item outside 3.x's acceptance says so. A rank file line goes into every rank's `/work/rank.env` unless the item says rank 0, and takes effect at the next start; commands run from the checkout root with the cluster file at `state/cluster.env` ([setup §5](../SETUP.md#5-start)), and like every command that changes a host, inside a window the operator has authorized. Every setting and its default are in [configuration](configuration.md).

## XSFP4 and FP4-Local's formats as stored

The engine loads NVIDIA's GLM-5.3-Flash-FP4-Local and XSFP4, its derivative, as stored, with the code of pull request #1050, upstream's own from 1.1.5 (upstream's releases before it took NVIDIA's NVFP4 recipe, `modelopt-nvfp4`, alone for GLM). From 3.16.0 the release files serve Jammed XSFP4 NZ5 at TP=2 and XSFP4 at TP=3 and TP=4, so nothing is set; another one is one `CHECKPOINT` line in every rank file ([setup §2](../SETUP.md#2-checkout-and-checkpoint)). Jammed XSFP4's `csf0_v1` form needs an engine with the `csf0_v1` kernels, this line's from 3.10.0 and upstream's releases from 1.2.3, and Jammed XSFP4 NZ5's `NVFP4_NZ5` form needs upstream 1.2.10, this line's engine from 3.16.0. FP4-Local itself, which the tools do not download, or another folder is `CHECKPOINT` in every rank file, outside the acceptance ([checkpoints](../README.md#checkpoints)):

```sh
CHECKPOINT=/hub/models--nvidia--GLM-5.3-Flash-FP4-Local/snapshots/<revision>
```

## TP=3 on a ring without a switch

Three hosts cabled in a ring, each with a `/32` address routed over the links ([three hosts in a ring](../../docs/qsfp-network.md#8-three-hosts-in-a-ring)). `cluster.sh` starts the ranks together, and rank 0's NCCL id reaches the others over the ranks' lines, upstream's bootstrap since this line's pull request #1178 ([setup §5](../SETUP.md#5-start)):

```sh
mkdir -p state && cp v3/examples/cluster.tp3.env state/cluster.env   # HOSTS in rank order, CHECKOUT
v3/scripts/cluster.sh state/cluster.env start ring
```

## TP=4 on a ring of four without a switch

Experimental from 3.12.0: four hosts cabled in a ring with no cable across, each with a `/32` address routed over the links, on TP=3's serving values with the wire off, none tuned at four hosts ([serving defaults](../README.md#serving-defaults)). Each rank file names the ring's NCCL lines, its graph and `TF_GLM_PREFILL_REDUCE=gather` ([NCCL](configuration.md#nccl)), and from 3.20.0 `TF_CUDA_PEER_RING=1`, which the engine's start-up peer-fabric check needs on a ring without a switch (upstream 1.4.6):

```sh
cp v3/examples/tp4-rank0.graph.xml ~/glm53-tf3/graph.xml   # on each host, its rank's graph beside its rank file
mkdir -p state && cp v3/examples/cluster.tp4.env state/cluster.env   # HOSTS in rank order round the ring, CHECKOUT
v3/scripts/cluster.sh state/cluster.env start ring4
```

The same four hosts serve as two pairs, each at TP=2 on one cable with a cluster file of its own: `tp2-04-05` and `tp2-06-07`, or `tp2-04-06` and `tp2-05-07`. 04-05 and 06-07 have each served alone, 04-06 and 05-07 have not been started, and two pairs at once are outside the acceptance ([setup §4](../SETUP.md#4-container-and-rank-file-on-each-host)):

```sh
v3/scripts/cluster.sh state/cluster.tp2-04-05.env start pair-a   # copies of examples/cluster.tp2-*.env
v3/scripts/cluster.sh state/cluster.tp2-06-07.env start pair-b
```

## The FP8 latent cache at TP=2

The engine's opt-in FP8 latent cache holds about twice the window per GiB. Outside the acceptance's defaults; upstream calls its qualification pending ([limits](../README.md#limits)). From upstream 1.4.2 it takes the pool's pages with `TF_KV_PAGES=on` in both rank files, beside the release's streams and kept states: in 3.20.0's acceptance on Jammed XSFP4 NZ5 the pool held enough pages for two 1,048,576-token windows, the 199,307-token prompt took 8.8% longer (8.6% in 3.17.0's), and the decode check's tokens differ from BF16's ([measured on the release](../README.md#measured-on-the-release)). Without that line (`TF_KV_PAGES` unset or `auto`) it keeps a window per stream and takes one stream and no share, `PARALLEL=1` and an empty `TF_KV_SHARE=` in both rank files: so tried once at TP=2 with XSFP4, one stream fit the 1,048,576-token window and the prefill took about 5% longer. On pages, in both rank files:

```sh
TF_KV_PAGES=on
```

then:

```sh
v3/scripts/cluster.sh state/cluster.env start fp8 --kv-cache fp8
```

## Fewer or more requests at once

The release serves four requests at once at TP=2 and eight at TP=3 and TP=4. An empty `PARALLEL=` lets the engine take what fits, which the acceptance ran (28 streams at TP=2 in 3.17.0's and 3.20.0's, with room left for no kept state in 3.17.0's and for one in 3.20.0's); another number is outside it, and `TF_KV_SHARE` should stay at four states a stream or more ([configuration](configuration.md#rank-file)):

```sh
PARALLEL=2
TF_KV_SHARE=8
```

## Text alone

`VISION=0` leaves the vision tower out, and its memory on rank 0 goes to the KV pool as far as the other ranks' room allows, whole windows first and then the prompt cache ([why 16 GiB at TP=3](../README.md#serving-defaults)); a value other than `1` and `0`, an empty `VISION=` included, stops the start ([configuration](configuration.md#rank-file)). With the tower out, a request with an image or a video part is refused with 400:

```sh
VISION=0
```

## Serving beyond loopback with a key

Rank 0 only. From upstream 1.4.5 the engine refuses a listener beyond loopback without a key and stops at start (exit 2). The engine refuses a key file that other users may read or write, and rereads it after it changes ([API keys](configuration.md#api-keys)); the engine speaks plain HTTP, so a network that is not trusted still wants a proxy with TLS in front. This line's tools send `TENSORFOLD_API_KEY` from where they run:

```sh
umask 077; printf 'ops: %s\n' "$(openssl rand -hex 32)" > ~/glm53-tf3/api-key   # on rank 0's host
# rank 0's rank file:
HOST=0.0.0.0
API_KEY_FILE=/work/api-key
```

## Every core, or other cores

The containers run on the efficiency cores by default. On every core long runs of replies came within 1 °C of the thermal watch's stop with 3.1.0's engine and reached it with 3.0.0's ([why the efficiency cores](../README.md#serving-defaults)); run the [thermal watch](../../host/README.md#during-long-runs). `docker update` moves a container's cores before the next start ([recreate the container](operations.md#recreate-the-container)):

```sh
docker update --cpuset-cpus 0-19 glm53-tf3        # every core of a GB10
docker update --cpuset-cpus 0-4,10-14 glm53-tf3   # back to the efficiency cores
```

## Other heat bands, or none

The prefill heat wait's band, the same on every rank. Lower bands made the prompts that waited 26 to 89% slower without lowering a 1M-token prompt's peak, and without a band such a prompt held one host at 94 to 97.7 °C ([decisions](decisions.md#heat)). Empty both for no wait; the engine refuses one without the other:

```sh
TF_HEAT_HIGH=90
TF_HEAT_LOW=86
```

## The tool-argument gate

This repository's relay, not part of TensorFold: it checks each tool call's arguments against the tool's required fields and asks the model once more when one fails; from 3.11.0 it also asks the engine for one tool call a turn, and from 3.20.0 its note says that a request to draft or prepare asks for the text and a request to send asks for the action, unless `--parallel-tool-calls client` ([setup §6](../SETUP.md#6-tool-argument-gate-optional)). Clients that use tools talk to its port; what it changed in tool-eval-bench's scores is in [validation](validation.md#tools-through-the-tool-argument-gate). Run it from `v3/`:

```sh
python -m glm53_tf tool-gate --port 8896 --upstream http://127.0.0.1:8095 --log ../records/<run>/gate.jsonl
```

## Checking a launch

This line's acceptance tools, run from `v3/` against rank 0's loopback, each with its reference values in [validation](validation.md): the decode check's hashes, the NLL set, long inputs, speed and multibyte output.

```sh
PROMPT_KIND=count python -m glm53_tf decode-check
python3 -m glm53_tf score-nll --url http://127.0.0.1:8095 --tokenizer /hub/<snapshot>/tokenizer.json --out ../records/<run>/nll.json   # in the container, which has tokenizers
python -m glm53_tf long-input --passphrases 3 --tokens 499622
python -m glm53_tf bench --kinds prefill,decode,edit --out ../records/<run>/bench.jsonl
python -m glm53_tf mojibake --out ../records/<run>/mojibake.json
python -m glm53_tf agent-turns --out ../records/<run>/agent.jsonl
```

## A new image

Keep the image in use under a second tag on every host, so going back is a container away, move every host together (from upstream 1.4.3 ranks of different engines do not connect), and accept the new one from the decode check on ([move to a new image](operations.md#move-to-a-new-image)):

```sh
docker tag glm53-tf3:<in use> glm53-tf3:previous      # on every host, before the new build
docker image inspect --format '{{.Id}}' glm53-tf3:<new>   # equal on every host
```

## Clients and harnesses

Three things a harness client meets that a single request does not:

- **Images count across the history.** A request may hold 4 images, counting every image of the messages it sends, so a client that resends earlier turns with their images is refused with 400 once the history holds a fifth. `--vision-max-images` after the label raises it, up to 64 and the same on every rank; the images still share 4,096 image tokens unless `--vision-image-tokens` raises those too, which takes them from the window ([engine flags](configuration.md#engine-flags)). Outside the acceptance.
- **A long prompt's first token is slow.** A prompt of about a million tokens gives its first token after about 12 minutes at TP=2 and about 10 at TP=3 and TP=4 ([measured on the release](../README.md#measured-on-the-release)). A client whose stream timeout counts until the first event gives up first: 1.x's harness notes set ZCode's to 700 s, which such a prompt passes at TP=2 ([model limits](../../v1/docs/harnesses.md#zcode-permission-modes-model-limits-and-the-existing-file-guard)). Set it above the longest prefill served; whether this engine's stream keepalives reach the client before the first token was not checked.
- **The model name is only a label.** The engine does not refuse a request for its `model`: another name gets the served name's answer, so a client keeps working with an old model id. `MODEL_NAME` changes only the name in replies and in `/v1/models`.

```sh
v3/scripts/cluster.sh state/cluster.env start harness --vision-max-images 16
```
