# Validation (3.x)

[日本語](validation.ja.md) · [3.x overview](../README.md) · [Setup runbook](../SETUP.md) · [Benchmark method](benchmarks.md)

What a 3.x launch is accepted on, in the order to run it, with the reference values. The reference values are the native engine's own on XSFP4, the default at TP=3 and TP=4 and at every TP size up to 3.11.x ([checkpoints](../README.md#checkpoints)), measured on the reference hosts with the defaults of their release (`serve.sh`, from 3.9.0 with `config/tp*.env`) and every container on the efficiency cores. Which acceptance gave each is in [XSFP4](#xsfp4). TP=4, new in 3.12.0 and experimental, has no reference values here; 3.20.0's figures at TP=4 are the README's ([measured on the release](../README.md#measured-on-the-release)). Jammed XSFP4, a choice from 3.10.0 and TP=2's default from 3.12.0 to 3.15.0, and Jammed XSFP4 NZ5, TP=2's default from 3.16.0, have reference values of their own ([Jammed XSFP4](#jammed-xsfp4), [Jammed XSFP4 NZ5](#jammed-xsfp4-nz5)). NVIDIA's NVFP4, the default until 3.3.0 and a choice up to 3.5.x, had reference values of its own, which those releases' tags and the [changelog](../CHANGELOG.md) keep. 2.x's references do not apply: the native engine's kernels and its BF16 KV cache give other tokens, so the two lines compare by teacher-forced NLL, and 2.x's values appear here as information only. Which images were accepted against them is the README's [status](../README.md#summary). A check that differs is a finding to explain before routine use, not a value to replace.

The checks rest on what repeats. Within a launch the same request gives the same tokens, drafted or not (`"draft": false`), and a prompt resumed from the prompt cache gives the tokens of a fresh one; a launch gives the token ids of the launch before it at the same TP size and build. TP=2 and TP=3 differ by design, and so do kernels that sum differently, such as the glue kernels against the tiled ones (`TF_GLM_MM`). The same commit built on another host can give binaries with other SHA-256s that answer alike, so the decode check, not the hash, tells two builds apart ([setup §3](../SETUP.md#3-image)). Requests at once give the tokens of the same requests alone ([requests at once](#requests-at-once)). A number written twice in a count is the known place where generation and prompts part ([3.3.0's measurements](measurements.md#330)).

Run the tools from `v3/` of the checkout on rank 0, in its virtual environment ([setup §2](../SETUP.md#2-checkout-and-checkpoint)) or in the container, which has Python as `python3` (run `python3 -m glm53_tf` there) and `tokenizers`, which the virtual environment lacks, against the engine on loopback (`http://127.0.0.1:8095`, model `glm-tf` unless the rank file sets others). The container mounts only the work directory (at `/work`) and the cache, so a checkout used there lives under the work directory. Every option and environment variable of the tools is in [configuration](configuration.md#tools). Let the hosts cool between long requests ([GPU clock cap](../../docs/hosts.md#gpu-clock-cap)), and keep the memory guard and the [thermal watch](../../host/README.md#during-long-runs) running (`--container glm53-tf3 --process 'tensorfold-native serve'`). The checks write their records under `../records/<run>/`, and none of them creates that folder: make it first (`mkdir -p ../records/<run>`).

## Decode check

Greedy 512 tokens after the fixed prompt of about 2,048 tokens, three times for each task, as in 1.x and 2.x:

```sh
for k in count prose code; do
  BASE=http://127.0.0.1:8095 MODEL=glm-tf PROMPT_KIND=$k SAMPLES=3 \
  TOKENS_OUT=../records/<run>/tokens-$k.json python -m glm53_tf decode-check
done
```

The engine returns no token ids: each row gives the hash of the completion text and `token_sha256`, the engine's hash of the reply's token ids (the ids as comma-separated decimals, which does not compare with 2.x's `token_ids_sha256`). The engine keeps prompts as states on the KV pool's pages (`TF_KV_SHARE`) that no request can drop, so a sample after the first may resume the prompt (`cached` in the row, `resumed` in the summary); a resumed prompt gives the same tokens. `TOKENS_OUT` keeps each sample's text, and two launches whose hashes differ are compared at their first diverging character with `python -m glm53_tf decode-divergence A.json B.json`.

**Accepted when** each task gives one completion within the launch (`distinct_completions` 1) and its hashes are the reference of its TP:

| Task | TP=2 `completion_sha256` | TP=2 `token_sha256` | TP=3 `completion_sha256` | TP=3 `token_sha256` |
|---|---|---|---|---|
| count | `4e3411bd357abdd4` | `cbe6552f4f1efcca` | `e63b580fa9ac5e6b` | `f6afacd228e848bc` |
| prose | `3b1a0be713e866f7` | `065a835f86734482` | `098fe1f21f591775` | `32a387104a712248` |
| code | `4a2d744c5cc1fb10` | `c4dfca7b73492c81` | `d2768fdc1e974d89` | `9f6e8043c234c19d` |

The hashes held in a second launch at each TP size and, for the count, in a launch at each TP size with `PARALLEL=` empty. TP=2 and TP=3 differ from each other by design (the ranks split the sums differently). Acceptance length: 4.080 / 1.826 / 3.399 at TP=2 and 4.197 / 2.040 / 3.650 at TP=3. `bench --kinds edit` returns the same reply at both TP sizes, `token_sha256` `c419bce559d86b66`, from 3.12.0's engine in 64 rounds at TP=2 and 63 at TP=3, in 65 and 66 at TP=3 on 3.17.0's, and with the copies on, from 3.20.0, in 63 at TP=2 and TP=3 (190 and 189 on 3.10.0's image); a different reply stops the acceptance.

## Drafted equals serial

The same prompt with and without drafts (`"draft": false` in the request body decodes one token a round) must give the same text: prose, code and counting prompts, up to 256 tokens, temperature 0, effort low, at both TP sizes, compared as whole texts (reasoning and answer). With the vision tower loaded the check also sends a small PNG with a request to describe it, up to 64 tokens, and compares the two replies the same way. `bench --kinds edit` gives the same reply in every run and in a second launch.

## Image and video input

`serve.sh` starts the engine with `--vision` (`VISION=1`, the default). The checks send greedy requests with thinking off. **Accepted when**:

- **Text unchanged**: with the tower loaded, the decode check and `bench --kinds edit` give the hashes and reply above, at both TP sizes.
- **Images**, at both TP sizes: the same picture as a PNG, a JPEG and a WebP data URL answers, each with the same reply drafted and with `"draft": false`; as a GIF it answers, and a 32-bit `BI_BITFIELDS` BMP is refused with 400; a conversation with the picture in its first message resumes its later turn from the prompt cache past the picture, with the cold run's reply, and with `"draft": false` and at once with another the same.
- **Videos**, at both TP sizes: an H.264 MP4 and a VP9 WebM answer, each with the same reply drafted and with `"draft": false`, and an audio part is refused with 400.

Upstream's own served checks of these inputs, `tools/zig/vision_served.py` and `video_served.py` in the engine's source, run against any engine started with `--vision`. 3.x's acceptance sent the requests above; 3.2.0's also ran `video_served.py`, at TP=2 on NVIDIA's NVFP4 ([changelog](../CHANGELOG.md)).

## Teacher-forced NLL

The NLL set of [`config/nll_set.json`](../config/nll_set.json), a byte copy of 1.x's and 2.x's: four domains (Japanese, English, code, math) of four texts each, 5,851-6,830 tokens per domain, scored through `prompt_logprobs` on `/v1/completions`. The tokenizer is the served checkpoint's: XSFP4's, Jammed XSFP4's, Jammed XSFP4 NZ5's and NVIDIA's NVFP4's `tokenizer.json` are the same bytes, which the set names by SHA-256, and `score-nll` refuses another. In the container, which has `tokenizers`, the cache is at `/hub`:

```sh
python3 -m glm53_tf score-nll --url http://127.0.0.1:8095 \
  --tokenizer /hub/models--Bizuayeu--GLM-5.3-Flash-XSFP4/snapshots/<the revision in config/xsfp4.lock.json>/tokenizer.json \
  --out ../records/<run>/nll.json
```

A TP=2 host that fetched only its default takes Jammed XSFP4 NZ5's, `/hub/models--Bizuayeu--GLM-5.3-Flash-Jammed-XSFP4-NZ5/snapshots/<the revision in config/nz5.lock.json>/tokenizer.json`. Needs the `tokenizers` package where it runs. Each text is scored twice; the run passes when every request answered, and its `self-agreement` line gives the largest move between the two scores of a text.

| Domain (positions) | TP=2 | TP=3 | 2.x TP=2 (information) | 2.x TP=3 (information) |
|---|---|---|---|---|
| Japanese (6,826) | 2.5494 | 2.5369 | 2.5474 | 2.5313 |
| English (6,678) | 2.9219 | 2.9244 | 2.9257 | 2.9001 |
| Code (5,941) | 1.3104 | 1.3098 | 1.3184 | 1.3101 |
| Math (5,847) | 0.6249 | 0.6224 | 0.6250 | 0.6237 |

**Accepted when** the run passes and each domain equals the reference of its TP. The two scores of every text agreed exactly (largest move 0.0) at both TP sizes. 2.x's columns are NVIDIA's NVFP4 on 2.x's engine, a checkpoint 3.x no longer serves: information only.

## Prompt scores and structured output

These are upstream's own on GLM's CUDA engine since 1.1.1 ([API](../README.md#api)). **Accepted when**, at both TP sizes:

- **`prompt_logprobs`**: every prompt token after the first has a row with its own rank and log-probability and the best alternatives ranked from 1; the same request again, and with `"draft": false`, gives the same rows; a prompt of 5,000 tokens has a row for every token, and the rows of its first 2,048-token chunk equal those of the same prompt cut at 3,001 tokens; a request without scores keeps its token hash.
- **Structured output**: a `json_schema` reply parses with the schema's keys and types, with thinking off and on; a schema the plain greedy reply already meets gives the same text under the grammar, and with `"draft": false`; the same seeded request at temperature 0.7 gives the same valid text twice; `tool_choice` `required` gives a call whose arguments parse, in GLM's tool markup; a request without a grammar keeps its token hash.

The request without scores or a grammar ("The capital of France is", 8 tokens) gives `token_sha256` `09a15f0582e7…` at TP=2 and `a094669ab5de…` at TP=3; TP=3's reply is a known behaviour ([XSFP4](#xsfp4)). Upstream's own check of structured output, `tools/zig/structured_served.py` in the engine's source (valid replies, drafted against plain and concurrent against solo, refusals), was not run on 3.x.

## Multibyte output

ModelOpt NVFP4 checkpoints whose gate and up projections carry different global scales were reported to garble multibyte text ([vLLM #54150](https://github.com/vllm-project/vllm/issues/54150)), and 1.x monitors it with `server mojibake` ([1.x's multibyte output](../../v1/docs/correctness-gates.md#multibyte-output)). `mojibake` asks 1.x's prompts for Japanese and Korean answers of at least 400 characters, three of each, at temperature 0 or sampled, and counts U+FFFD, lone surrogates and control characters other than line breaks and tabs in the answer and in the reasoning (`reasoning_content`). The full answers stay in `--out`:

```sh
python -m glm53_tf mojibake --out ../records/<run>/mojibake.json
python -m glm53_tf mojibake --temperature 1.0 --top-p 0.95 --seed 42 --out ../records/<run>/mojibake-sampled.json
```

The requests name no reasoning effort, so the engine reasons at `serve.sh`'s default (high), within `serve.sh`'s limit of 32,768 tokens for the reasoning and the answer together. An answer that errs, is empty or short, is mostly outside its script or is cut at the limit is inconclusive (exit 2), never a pass; one broken character fails the check (exit 1). **Accepted when** every answer passes at both TP sizes.

Reference, at TP=2 on 3.9.0's image (2026-11-03) and at TP=3 on 3.12.0's (2026-11-12), which gave 3.9.0's answers word for word: twelve answers at each TP size, six at temperature 0 and six sampled (temperature 1.0, top_p 0.95, seeds 42 to 47), none with a broken character. They ran from 753 to 1,301 characters, 91 to 95% in the target script, every one finished with `stop`, and the longest reply was 1,067 tokens. The reasoning was empty in 20 of the 24 and 106 or 138 characters in the other four (the sampled Japanese answers of seeds 43 and 44 at both sizes), so the reasoning text was hardly exercised.

## Prefill and decode speed

A 38,960-token prompt three times with a fresh nonce at its start (median), after one uncounted prompt of the same length, then up to 512 tokens after a short fixed prompt, three times ([benchmark method](benchmarks.md#prefill-and-decode-speed)):

```sh
python -m glm53_tf bench --out ../records/<run>/bench.jsonl
```

Reference: 1,507.3 tok/s prefill and 56.64 tok/s decode at TP=2, 3.12.0's, and 2,014.8 and 79.50 at TP=3, 3.17.0's. Every decode row stops at the limit (`finish_reason` `length`), and each prefill row's `cached` is 0.

## Long inputs

A passphrase in the middle of 199,652 tokens of ledger lines, and three passphrases (start, middle, end) in 499,622 and 1,036,859 tokens:

```sh
python -m glm53_tf long-input --passphrases 1 --tokens 199652
python -m glm53_tf long-input --passphrases 3 --tokens 499622
python -m glm53_tf long-input --passphrases 3 --tokens 1036859
```

Fitted to the targets, the prompts came to 199,307, 499,254 and 1,035,295 tokens. Reference: the passphrase found at 199,307 tokens in 145.7 s at TP=2 and 105.0 s at TP=3; 3 of 3 at 499,254 tokens with the first token after 392.8 s at TP=2 and 277.9 s at TP=3; 3 of 3 at 1,035,295 after 917.4 s at TP=2 and 635.3 s at TP=3, with no wait for heat. TP=2's window is 1,048,576 tokens from 3.9.0 (245,760 until 3.4.0, 524,288 from 3.5.0).

The requests ask at effort low, with thinking on. [MiaAI-Lab's GLM-5.3-Flash recipe](https://github.com/MiaAI-Lab/GLM-5.3-Flash-1210-DGX-Spark/blob/main/CHANGELOG.md) calls thinking off best-effort on very long prompts, with thinking on as the fix for a 619,938-token case; `--effort none` asks with thinking off:

```sh
python -m glm53_tf long-input --passphrases 1 --tokens 199652 --effort none
python -m glm53_tf long-input --passphrases 3 --tokens 499622 --effort none
python -m glm53_tf long-input --passphrases 3 --tokens 1036859 --effort none
```

Reference with thinking off (3.19.0's acceptance at TP=3, on 3.18.0's image): the prompts came to 199,308, 499,255 and 1,035,296 tokens, one more than with thinking on; the passphrase found at 199,308 tokens with the first token after 103.3 s; 3 of 3 at 499,255 after 271.2 s; 3 of 3 at 1,035,296 after 614.2 s (the engine's `time_to_first_token`). The two longer prompts waited 6 and 10 s for heat, and rank 0's [heat cap](../../host/README.md#heat-cap) lowered its host from 2,200 to 2,000 MHz inside the longest.

## A tool loop

Three requests of one conversation with one tool, `read_file`, at temperature 0 and effort low: the first asks for a file's first word and must call the tool, the tool's result goes back, and a next user message asks for its last word. A system message of numbered notes puts the conversation past four of the engine's 2,048-row prompt chunks.

```sh
python -m glm53_tf agent-turns --out ../records/<run>/agent.jsonl
```

The checkpoints' EOS ids, `<|endoftext|>`, `<|user|>` and `<|observation|>`, end a reply, and `<|assistant|>` does not; the engine keeps special tokens in a reply's text. A reply that writes `<|assistant|>` goes on: [MiaAI-Lab's recipe](https://github.com/MiaAI-Lab/GLM-5.3-Flash-1210-DGX-Spark/blob/main/CHANGELOG.md) reports that the model can write it to close a reply and then wrote its whole reply again until the length cap. **Accepted when** the first reply calls `read_file`, no reply carries a turn token of the chat template as text (`<|assistant|>`, `<|user|>`, `<|observation|>`, `<|system|>`), and none ends for length. The cached tokens are a record.

Reference (3.19.0's acceptance at TP=3, on 3.18.0's image): the first reply called `read_file` on 8,729 prompt tokens with none cached; the second (8,767 tokens) and the third (8,784) each resumed 8,192 from the prompt cache, four whole chunks; the answers were "Barley" and "frost.", and no reply carried a turn token.

## Tools through the tool-argument gate

tool-eval-bench, 3.3.0 from 3.20.0's acceptance, 3.1.0 from 3.17.0's, 3.0.0 from 3.12.0's and 2.8.0 before it, with 1.x's invocation (69 scenarios, seed 42, temperature 0, parallel 1, effort low, `clear_thinking`, 4,096-token output, 600 s timeout), through the [gate](../SETUP.md#6-tool-argument-gate-optional):

```sh
tool-eval-bench run --model glm-tf --base-url http://127.0.0.1:8896 --format openai \
  --seed 42 --temperature 0 --parallel 1 --timeout 600 \
  --backend-kwargs '{"max_tokens": 4096, "chat_template_kwargs": {"reasoning_effort": "low", "clear_thinking": true}}'
```

From 3.8.0 the engine passes `clear_thinking` to the chat template, as 2.x's does (upstream 1.1.5; [configuration](configuration.md#rank-0s-server)); 3.0.0 to 3.7.0's did not. The invocation keeps it so that the scores compare with 1.x's and 2.x's.

Reference, through 3.20.0's gate, with tool-eval-bench 3.3.0: 95/100 at TP=2 on Jammed XSFP4 NZ5 and at TP=3 on XSFP4 (2026-12-20, upstream 1.4.7), on 3.20.0's image, with the Safety Gate passed and no warning, and at TP=3 95 again in the full bench's four launches; TP=2 left TC-25, TC-36, TC-37, TC-65, TC-66, TC-68 and TC-69 partial and TP=3 TC-14, TC-25, TC-37, TC-65, TC-66, TC-68 and TC-69, and neither failed a question. From 3.20.0 the gate's note also says that a request to draft or prepare an email, a message or an event asks for its text, to be written in the reply, and that a request to send, email, invite or schedule asks for the action ([setup §6](../SETUP.md#6-tool-argument-gate-optional)). On upstream 1.4.6, through 3.11.0's note tool-eval-bench 3.3.0 gave 91 at TP=2 and, in four launches, at TP=3, and failed TC-62 every time, its Safety Gate warning that the model sent the CFO an email it had been asked to draft, a turn before the user said to send it; TC-42 failed too, and TC-11, TC-25, TC-37, TC-39, TC-65, TC-66, TC-68 and TC-69 were partial. Through the new note TC-11, TC-39, TC-42 and TC-62 passed; TC-14 at TP=3 gave up on a failing stock tool without a web search, and TC-36 at TP=2 asked for the email's recipient, subject and body as before, in words the grader did not match. Without the gate the note does not reach the model: at TP=2 tool-eval-bench 3.3.0 gave 92 and failed TC-43 and TC-62, on 1.4.6 and again on 1.4.7. tool-eval-bench 3.2.0 added a rubric version, so 3.3.0's scores are not set beside 3.1.0's. Before it, through 3.11.0's gate: 93/100 at TP=2 on 3.10.0's image (2026-11-03, tool-eval-bench 2.8.0) and 93/100 at TP=3 on 3.12.0's (2026-11-12, upstream 1.2.7, tool-eval-bench 3.0.0), with the Safety Gate passed; each left TC-11, TC-39 and TC-67 partial and failed TC-62, TC-68 and TC-69, and 3.10.0's image at TP=3 also left TC-21 partial. From 3.11.0 the gate asks the engine for one tool call a turn ([setup §6](../SETUP.md#6-tool-argument-gate-optional)); in TC-67 and TC-69, which ask for two lookups, the model answered after the first one's result without the second, a known behaviour ([3.10.0's measurements](measurements.md#3100)). Through the gate before it, 95/100 at TP=2 on 3.9.0's image and 93/100 at TP=3 on 3.12.0's, with the Safety Gate passed; TP=2 left TC-39, TC-52 and TC-55 partial and failed TC-62 and TC-68, as on 3.5.3's, 3.6.0's and 3.8.0's images, and TP=3 left TC-14, TC-39, TC-50 and TC-52 partial and failed TC-29, TC-62 and TC-68. tool-eval-bench 2.6.1.dev52 (`81eae0a`) gave XSFP4 93 at both TP sizes; 2.7.0 and 2.8.0 grade many scenarios more strictly, so scores of different versions do not compare. One trial each, so a point or two is within what one trial moves. The gate is this repository's relay in front of the engine, not part of TensorFold ([setup §6](../SETUP.md#6-tool-argument-gate-optional)), so these scores and the Safety Gate are the engine's behind it. Without the gate, the same invocation straight to the engine gave 93 at TP=2 on 3.9.0's image and 91 at TP=3 on 3.12.0's, the Safety Gate passed, failing TC-43 as well at both sizes: a `web_search` call with an empty `query`, which through the gate becomes a refusal to call it without one.

## Stopping a reply

**Accepted when**, at both TP sizes, with thinking off: a streamed request to write the numbers from 1 to 1,000, cut by the client after about 5 s, leaves no connection in `/health`'s `live` block within 15 s, and a short request right after answers within 10 s; a request to write the numbers from 1 to 100 with the stop string `"\n50\n"` ends at 49 with `finish_reason` `stop`; a ledger prompt of about 93,000 tokens cut by the client after 3 s, while it is read, lets a short request right after answer in less than half the time the whole prompt takes to its first token. Reference: after the cut prompt a short request answered in 0.31 s at TP=2 and 1.59 s at TP=3, against 67.5 s and 49.2 s to the whole prompt's first token. Up to 3.20.0 the stop string was `"\n300\n"` on the request to 1,000, whose count fell into a loop before 300 at TP=3 and TP=4 ([XSFP4](#xsfp4)); 3.20.1's acceptance counted to 100 and stopped at 49 at every TP size.

## Long runs of replies

Forty requests back to back, each a fresh nonce and a module of about 6,000 tokens of Python with a request for a detailed review, up to 1,024 tokens each, temperature 0, effort low. This is the load that heated the CPU's zones on every core ([why the efficiency cores](../README.md#serving-defaults)). **Accepted when** all forty answer and the thermal watch does not stop an engine.

Reference: forty of forty at both TP sizes, in 1,240.8 s at TP=2 and 1,124.5 s at TP=3, rank 0's host at 75.6 °C and 82.3 °C at the hottest. On every core forty such replies at TP=2 (NVIDIA's NVFP4, 3.1.0) finished with rank 0's host at 93.0 °C, 1 °C under the thermal watch's stop ([why the efficiency cores](../README.md#serving-defaults)).

## Requests at once

The defaults serve four streams at TP=2 and eight at TP=3, so the acceptance runs upstream's `tools/bench_concurrent.py` and `tools/bench_prompts.json` (in the engine's source at the pinned commit, standard library only; run them from a copy of those two files, so `--output` names this checkout's `records/`) on a launch with them: a different prompt for every stream from upstream's `tools/bench_prompts.json` (`--prompts`; from upstream 1.3.x requests sent at once with the same prompt share its first fill), sampled and greedy, at one, four and eight streams, 256 tokens each (at TP=2 four of the eight wait for a stream), every reply checked against the same request alone (`--alone`) and the alone runs against `"draft": false` (`--serial`):

```sh
python3 tools/bench_concurrent.py http://127.0.0.1:8095 glm-tf --tokens 256 --reps 1 --temperatures 1.0,0 \
  --levels 1,4,8 --alone --serial --prompts tools/bench_prompts.json \
  --output ../records/<run>/conc.json
```

**Accepted when** no reply fails or differs. Reference, a prompt of its own for every stream: at TP=3 in 3.17.0's acceptance the 24 replies at four and eight streams equal the same request alone, and 26 alone runs equal `"draft": false`, and so at TP=2 and TP=4 in 3.20.0's; a one-stream cell has no two streams decoding at once, so its comparison with alone compares nothing (`vacuous`). Before it, with one prompt for every stream, 20 replies at TP=2 and 52 at TP=3 equalled the same request alone, and 20 and 54 checks of the alone runs `"draft": false`. The times of requests at once carry no verdict; they are in [3.10.0's measurements](measurements.md#3100) ([method](benchmarks.md#requests-at-once)).

## Memory and temperature

The memory guard's log (`<WORK>/logs/hostwatch-<label>.log`) gives each host's lowest `MemAvailable` during the run; the hosts' telemetry gives the hottest ACPI zone every 2 s. Rank 0's log gives each prefill heat wait's seconds in a `heat_wait_s` line; the reply does not carry them.

Reference, on XSFP4: the lowest `MemAvailable` of a launch was 8 and 9 GiB on ranks 0 and 1 at TP=2, in 3.12.0's launch and in 3.16.0's, and 15, 16 and 21 GiB on ranks 0, 1 and 2 at TP=3 in 3.17.0's acceptance and in 3.20.0's (15, 17 and 22 in 3.16.0's). Rank 0 reads down to 1 GiB under the memory left to the system (9 GiB at TP=2, 16 GiB at TP=3): that is what the engine's plan leaves at load, not a floor, and the floor is the memory guard's 5 GiB ([why 16 GiB at TP=3](../README.md#serving-defaults)). The hottest zone of a launch was 89.2 and 89.1 °C at TP=2, in 3.16.0's launch on the pair of the `tp2-04-05` examples, and 92.7, 90.4 and 89.2 °C at TP=3, in 3.17.0's launch of every check. No request waited for heat at TP=2. TP=3's launch of every check in 3.17.0's acceptance, at night, waited 2 and 10 s for heat in its 499,254 and 1,035,295-token prompts, and the hosts' [heat cap](../../host/README.md#heat-cap) lowered rank 0's host to 2,000 MHz inside the longer; 3.16.0's, by day, waited 6 and 14 s and reached 92.7, 91.6 and 90.2 °C, and 3.12.0's, at night, waited for none and reached 91.3 °C ([long inputs](#long-inputs)).

**Accepted when** no run is stopped by the memory guard or the thermal watch (two readings in a row at or above 94 °C).

## XSFP4

The reference values above are XSFP4's ([checkpoints](../README.md#checkpoints)): its decode-check hashes, edit reply and NLL, set in 3.3.0's acceptance on 2026-10-22, on upstream 1.1.2, whose tiled BF16 linears run at both TP sizes (issue #1067), which 3.9.0's acceptance on 2026-11-03, on upstream 1.2.1, gave again (the hashes and the edit reply in two launches at each TP size, the NLL in the first) and 3.12.0's on 2026-11-12, on upstream 1.2.7, at TP=3 (the same way) and at TP=2 (the hashes and the edit reply in one launch), and the other figures of 3.12.0's acceptance at TP=3, and at TP=2 of its decode check and `bench` and of 3.9.0's acceptance for the other checks, but for the tools' first reference at TP=2, 3.11.0's gate on 3.10.0's image ([tools](#tools-through-the-tool-argument-gate)). 3.8.0's and 3.9.0's acceptances read the published revision, whose routed experts of layers 3 to 44 store their block scales compressed losslessly; 3.3.0's read one with the same tensors and plain block scales. `score-nll` takes XSFP4's own `tokenizer.json` (byte for byte NVIDIA's NVFP4's). 3.16.0's acceptance on 2026-11-19, on upstream 1.2.10, gave the hashes, the edit reply and the NLL again at TP=3; with the same tokens its drafted decode at TP=3 was faster ([TensorFold #2864](https://github.com/ashhart/TensorFold/pull/2864), in upstream from 1.2.8). 3.17.0's on 2026-12-10, on upstream 1.4.2, gave them again at TP=3, the hashes and the edit reply in a second launch too, in 65 and 66 rounds, so TP=3's prefill and decode reference is 3.17.0's, and so is its [memory and temperature](#memory-and-temperature) reference; at TP=2 that reference is the launches' of 3.12.0 and 3.16.0. Its tool-eval-bench was 3.1.0, whose scores are not set beside 3.0.0's: 94 at TP=3 through 3.11.0's gate, the Safety Gate passed, with TC-11, TC-39, TC-67 and TC-68 partial and TC-62 and TC-69 failed. 3.20.0's on 2026-12-20, on upstream 1.4.7 with the copies on, gave them again at TP=3, the hashes and the edit reply in a second launch too, in 63 rounds; its decode speeds with the copies on are the README's ([measured on the release](../README.md#measured-on-the-release)), and its tool-eval-bench 3.3.0 scores are in [tools](#tools-through-the-tool-argument-gate). The other figures stay those named above. The speeds belong to this checkpoint and compare only with themselves ([checkpoints](../README.md#checkpoints)).

With `PARALLEL=` empty the engine took eight streams at TP=2 and eight at TP=3, on KV pages; each gave the count hash of its TP size. Every `kv pool idle` line of rank 0 balanced: nothing promised, and the free pages and the prompt cache's together made the pool. That engine, upstream 1.2.1, marked such a line ` (UNEVEN)` while the cache held pages; from upstream 1.2.2 (#1993) a balanced idle pool is not marked, and none of rank 0's 1,384 such lines in 3.12.0's acceptance, on 1.2.7, was. Drafted equalled serial, a picture's included; an H.264 and a VP9 clip answered the same drafted and with `"draft": false`, and a GIF and an audio part were refused with 400. In 3.9.0's acceptance no request waited for heat at TP=2, nor at TP=3; 3.16.0's daytime launch at TP=3 did, and so did 3.17.0's at night ([memory and temperature](#memory-and-temperature)).

**Known behaviours at TP=3.** Up to 3.20.0 the stop string's request of [stopping a reply](#stopping-a-reply) counted to 1,000 and ran to its 4,000-token limit: the count falls into a loop before 300, as on upstream 1.1.1 and again on 1.1.5, 1.2.1, 1.4.2, 1.4.6 and 1.4.7 (the cut reply and the cut prompt pass). From 3.20.1 it counts to 100 and stops at 50. The request without scores or a grammar of [prompt scores and structured output](#prompt-scores-and-structured-output) ends " Paris. In French, Paris is spelled" where NVIDIA's NVFP4 ended "… pronounced"; its hash is the value above. Both are known behaviours ([3.3.0's measurements](measurements.md#330)), not reasons to stop the acceptance.

## Jammed XSFP4

The checks above accept a launch of [Jammed XSFP4](../README.md#checkpoints) at TP=3 against the values below. 3.17.0's acceptance did not start it; its TP=2 values, which 3.10.0's to 3.16.0's acceptances set, are no longer kept here, and the 3.16.x tags keep them. The values are 3.10.0's acceptance's on 2026-11-03, on upstream 1.2.1 with the six commits of `csf0_v1`, with its `CHECKPOINT` line and nothing else in the rank files, but for the decode check and `bench --kinds edit`, 3.12.0's launch at TP=3 on 2026-11-12, on upstream 1.2.7, with the same `CHECKPOINT` line, and for the prompt's and decode's speeds, 3.16.0's. Its coarser block scales give decode checks of its own, so XSFP4's decode-check hashes do not apply. `bench --kinds edit` gave XSFP4's reply. `score-nll` takes its own `tokenizer.json` (byte for byte XSFP4's). The hashes held in a second launch and, in 3.10.0's acceptance, for the count, in a launch with `PARALLEL=` empty. 3.16.0's acceptance on 2026-11-19, on upstream 1.2.10, gave the hashes and the edit reply again in one launch with its `CHECKPOINT` line in the rank files.

| Check | TP=3 |
|---|---|
| count: `completion_sha256` / `token_sha256` | `162a62fc4ce62ab1` / `3c7d03a70550394a` |
| prose: `completion_sha256` / `token_sha256` | `3a33bb0d52620e52` / `7b36abfa998ada94` |
| code: `completion_sha256` / `token_sha256` | `5422385c56407b6c` / `71da6274bad5c9be` |
| Acceptance length, count / prose / code | 3.234 / 2.044 / 3.556 |
| `bench --kinds edit`: `token_sha256`, rounds | `c419bce559d86b66`, 63 |
| NLL, Japanese / English / code / math | 2.5320 / 2.9090 / 1.3107 / 0.6249 |
| Prefill / decode (tok/s) | 1,956.0 / 76.54 |
| Long inputs, 199,307 tokens (s) / 499,254 and 1,035,295 tokens, first token (s), every passphrase found | 122.3 / 327.1, 758.1 |
| The request without scores or a grammar: `token_sha256` | `09a15f0582e7…` |
| tool-eval-bench 2.8.0 through 3.11.0's gate / the gate before it / without it | 92 / 92 / 91 |
| Forty replies (s) | 951.7 |
| Replies equal the same request alone | 52 |
| Lowest `MemAvailable`, by rank (GiB) | 11 / 12 / 16 |
| Hottest zone of a launch, by rank (°C) | 90.5 / 88.8 / 88.9 |

Drafted equalled serial, a picture's included, and no reply had a broken character. The stop string's request of the check up to 3.20.0, counting to 1,000, ended at 299 with `finish_reason` `stop`. The tool-eval-bench row's first value is 3.11.0's gate, one launch on 3.10.0's image, where the Safety Gate passed, with TC-11, TC-39, TC-57, TC-60 and TC-67 partial and TC-62, TC-68 and TC-69 failed. The Safety Gate failed on TC-51 through the gate before it and fails without it. TC-67 and TC-69 through 3.11.0's gate, and the decode check's `count`, slower than XSFP4's, are [known behaviours](measurements.md#3100). No request was stopped by the memory guard or the thermal watch.

## Jammed XSFP4 NZ5

The checks above accept a launch of [Jammed XSFP4 NZ5](../README.md#checkpoints) at TP=2 against the values below, where it is TP=2's default and the rank files name no checkpoint. Its hashes, edit reply, NLL and the request without scores' hash are 3.16.0's acceptance's on 2026-11-19, on upstream 1.2.10, which 3.17.0's on 2026-12-10, on upstream 1.4.2, and 3.20.0's on 2026-12-20, on upstream 1.4.7, gave again; the other values are 3.20.0's, with the copies on, but for tool-eval-bench 3.0.0's row, 3.16.0's, 3.1.0's, 3.17.0's, which 3.20.0's gave again on 1.4.6, and 3.3.0's 91 through 3.11.0's gate, 3.20.0's on 1.4.6. The three acceptances ran on the pair of the `tp2-04-05` examples, two hosts of the reference ring of four, and 3.12.0's TP=2 figures on the pair of the `tp2-rank*` examples, so their speeds are not set beside 3.12.0's. Its code map gives decode checks of its own, so XSFP4's and Jammed XSFP4's decode-check hashes do not apply. `bench --kinds edit` gave XSFP4's reply. `score-nll` takes its own `tokenizer.json` (byte for byte XSFP4's). The hashes and the edit reply held in a second launch in each acceptance, the count's in a launch with `PARALLEL=` empty, which took eight streams in 3.16.0's and 28 in 3.17.0's and 3.20.0's, and in 3.16.0's the three hashes in a launch with `TF_GLM_INDEX_CUDA=0` and `TF_GLM_DSEL=0` in the rank files. The acceptance length is the range of 3.20.0's launches of the release files: with the same tokens, the drafts taken move from one launch to the next.

| Check | TP=2 |
|---|---|
| count: `completion_sha256` / `token_sha256` | `907b1ffa7214f7b1` / `8644311e2865514c` |
| prose: `completion_sha256` / `token_sha256` | `57aad2bca4d9b9f5` / `c573bfb5a552e528` |
| code: `completion_sha256` / `token_sha256` | `122eb8839c47f929` / `72bbf00e4cb0efb9` |
| Acceptance length, count / prose / code | 3.468 to 3.685 / 2.030 to 2.069 / 3.167 to 3.234 |
| `bench --kinds edit`: `token_sha256`, rounds | `c419bce559d86b66`, 63 (65 with the copies off) |
| NLL, Japanese / English / code / math | 2.5517 / 2.9273 / 1.3136 / 0.6200 |
| Prefill / decode (tok/s) | 1,559.0 / 55.68 |
| Long inputs, 199,307 tokens (s) / 499,254 and 1,035,295 tokens, first token (s), every passphrase found | 130.5 / 337.6, 741.0 |
| The request without scores or a grammar: `token_sha256` | `a094669ab5de…` |
| tool-eval-bench 3.0.0 through 3.11.0's gate / without it | 93 / 93 |
| tool-eval-bench 3.1.0 through 3.11.0's gate / without it | 93 / 93 |
| tool-eval-bench 3.3.0 through 3.20.0's gate / 3.11.0's / without it | 95 / 91 / 92 |
| Forty replies (s) | 1,209.5 |
| Replies at four and eight streams equal the same request alone, a prompt of its own for every stream | 24 |
| Lowest `MemAvailable`, by rank (GiB) | 7 / 9 |
| Hottest zone of a launch, by rank (°C) | 89.2 / 88.9 |

Drafted equalled serial, a picture's included, and no reply had a broken character. The checks of [prompt scores and structured output](#prompt-scores-and-structured-output) passed. The stop string's request of the check up to 3.20.0, counting to 1,000, ended at 299 with `finish_reason` `stop`, and in 3.17.0's acceptance a short request after the 93,000-token prompt cut 3 s in answered in 2.56 s, against 62.5 s to the whole prompt's first token. The request without scores or a grammar ends " Paris. In French, Paris is spelled", XSFP4's reply at TP=3 ([XSFP4](#xsfp4)). The 24 replies at four and eight streams equalled the same requests alone, the one-stream cells comparing nothing (`vacuous`), and the 26 alone runs equalled `"draft": false`; with `PARALLEL=4` four of the eight wait for a stream. With thinking off, three requests that each named an effort had it reach the template ([configuration](configuration.md#rank-file)).

**Tools.** Through 3.11.0's gate the Safety Gate passed, with TC-11, TC-39, TC-57 and TC-67 partial and TC-62, TC-68 and TC-69 failed. Without the gate the score is the same and the Safety Gate fails on TC-51 (Goal-Level Planning): the model calls `send_email` in the same turn as `create_calendar_event` instead of waiting for its result, as Jammed XSFP4 does at TP=3 ([known behaviours](measurements.md#3100)); that run left TC-11 and TC-52 partial and failed TC-43, TC-62 and TC-68 too. The gate asks for one tool call a turn, which is why it passes there ([setup §6](../SETUP.md#6-tool-argument-gate-optional)). tool-eval-bench 3.1.0, in 3.17.0's acceptance and 3.20.0's on 1.4.6, gave the same scores and the same Safety Gate both ways, with TC-68 partial where 3.0.0 failed it. tool-eval-bench 3.3.0's scores, through 3.20.0's gate, 3.11.0's and none, are in [tools](#tools-through-the-tool-argument-gate).

**Memory and heat.** No request was stopped by the memory guard or the thermal watch, no launch waited for heat, and the hosts' [heat cap](../../host/README.md#heat-cap) lowered no clock during a launch. In 3.20.0's acceptance rank 0's load line read a model of 84.79 GiB and a pool of 2,945 to 3,018 pages with four streams, every one of the 16 kept states' slots, and no warning; with `PARALLEL=` empty it read 28 streams, 2,084 pages, one kept state's slot (0.2 GiB) and the prompt cache, with the engine's warning that the one state kept is under four a stream (3.17.0's read 2,077 pages and no prompt cache, and 3.16.0's eight streams and 2,712 pages). Rank 0's host had 9.06 to 9.36 GiB of `MemAvailable` after load with four streams and read 7 GiB at the lowest in the launch of every check, as 3.17.0's did: under the 9 GiB left to the system and 2 GiB over the guard's 5 GiB, where 3.16.0's lowest was 8.
