# Measurements of earlier releases (3.x)

[日本語](measurements.ja.md) · [3.x overview](../README.md) · [Benchmark method](benchmarks.md) · [Validation](validation.md)

What each 3.x release before the current one measured at its acceptance, newest first. The current release's figures are the README's [measured on the release](../README.md#measured-on-the-release), and a release's part moves here when the next one replaces it. [Benchmark method](benchmarks.md) says how they were taken, and [validation](validation.md) holds the reference values a launch is accepted against.

## 3.19.0

**3.19.0** (2026-12-11, engine `4781e283`, 3.18.0's image `glm53-tf3:3.18.0`). One launch at TP=3 on the reference ring of three, started by its own `serve.sh` and `cluster.sh` with every container on the efficiency cores: the decode check gave 3.17.0's hashes again; the long inputs asked with thinking off (`long-input --effort none`) found every passphrase at 199,308, 499,255 and 1,035,296 tokens, the first token after 103.3, 271.2 and 614.2 s, the two longer waiting 6 and 10 s for heat while rank 0's heat cap lowered its host from 2,200 to 2,000 MHz inside the longest; and `agent-turns` called the tool, its second and third requests resumed 8,192 tokens from the prompt cache, and no reply carried a turn token ([validation](validation.md#long-inputs)). Its start timed the experts' form as `classic`, `factored` at 1, 2, 6, 24 and 32 rows. TP=2 and TP=4 were not launched.

## 3.18.0

**3.18.0** (2026-12-11, engine `4781e283`, 3.17.0's binary, image `glm53-tf3:3.18.0`). Built on a reference host from the release's tree, the image holds 3.17.0's engine byte for byte. Of the 1,550 files under `/usr/local`, `/opt`, `/usr/share/doc/tf3` and `/etc`, only `serve.sh` and `tp2.env`, `tp3.env` and `tp4.env` differ from 3.17.0's image, besides each container's `/etc/hostname` and `/etc/hosts`, and the release files' lines other than comments are 3.17.0's. With a stand-in engine, `serve.sh` gave 3.17.0's arguments, environment, start line and refusals for eight rank files at each TP size. One launch at TP=3 on the reference ring of three, started by its own `serve.sh` and `cluster.sh` with every container on the efficiency cores, ran the decode check and `bench --kinds edit` and gave the hashes and reply of 3.17.0's launch, the reference values of [validation](validation.md), with no wait for heat. Its start timed the experts' form as `factored`, `classic` at 3, 4, 12 and 32 rows, where 3.17.0's launch had 3, 4, 8 and 12. The form is timed at a fresh container's first load: in 3.17.0's acceptance the first launches of four fresh containers at TP=3, on the same engine, timed three forms (`classic` at 3, 4, 12 and 16 rows twice, at 3, 4 and 12, and at 3, 4, 8 and 12) and gave the same hashes. A launch before this one stopped before its checks on the acceptance's demand that the form be 3.17.0's; this one recorded the form and compared the tokens. TP=2 and TP=4 were not launched on it; the table and figures below are 3.17.0's image's.

## 3.17.0

**3.17.0** (2026-12-10 to 11, engine `4781e283`, upstream 1.4.2 itself, image `glm53-tf3:3.17.0`). The engine is upstream 1.4.2, with no commit of this line's; the release files turn on `TF_GLM_INDEX_NAN` and write the copies off, and the checkpoints are 3.16.0's, Jammed XSFP4 NZ5 at TP=2 and XSFP4 at TP=3 and TP=4 ([checkpoints](../README.md#checkpoints)). Launches of the release image started by its own `serve.sh` and `cluster.sh`, every container on the efficiency cores, with nothing in the rank files but where named, at night. TP=2 ran on the pair of the `tp2-04-05` examples, as in 3.16.0, TP=3 on the reference ring of three and TP=4 on the reference ring of four. At each TP size: the launch of every check (at TP=3 tool-eval-bench ran in the second launch, and TP=4 runs none); a second launch of the release files, which ran the decode check and `bench --kinds edit` again, and at TP=2 and TP=4 `bench --kinds decode` and requests at once; a launch with `TF_GLM_INDEX_NAN=0`, `TF_GLM_COPIES=0` and `TF_GLM_COPY_SHARE=0` in the rank files, all three off; and a launch with `TF_GLM_COPIES=1` and `TF_GLM_COPY_SHARE=1`, the copies on, the first acceptance's default. The last two ran the decode check, `bench`'s decode and edit and requests at once. At TP=2 also a launch of the FP8 latent cache on KV pages (`TF_KV_PAGES=on` in both rank files, `--kv-cache fp8` after `cluster.sh`'s label) and one with `PARALLEL=` empty; at TP=4 one with `TF_GLM_PREFILL_REDUCE=split`, which the ranks refused by name as in 3.16.0, and the decode grid's two launches. TP=4's second launch and its two launches of the switches named `TF_GLM_EXPERT_FORM=classic` in rank 0's file and ran on the window costs the second launch timed, and the grid's named `factored`. The decode-check hashes, `bench --kinds edit` reply and NLL are 3.16.0's at every TP size, at TP=2 and TP=3 the reference values of [validation](validation.md), and every launch that ran them gave the same, but the FP8 latent cache's, whose tokens are its own; greedy replies at once equalled the release files' in the launches of the switches. Every passphrase of the 199,307, 499,254 and 1,035,295-token prompts was found at every TP size. No watcher stopped a launch. No launch waited for heat at TP=2 or TP=4, and the hosts' [heat cap](../../host/README.md#heat-cap) lowered no clock there. At TP=3 the 499,254-token prompt waited 2 s for heat and the 1,035,295-token prompt 10 s, and the heat cap lowered rank 0's host from 2,200 to 2,000 MHz inside the longer prompt, so the table's two TP=3 figures of that row carry those waits and the longer one the lower clock. Drafted decode speeds come from each checkpoint's own replies and engine and are not set beside 3.16.0's ([measurements](#3160)); the prompts' speeds and TP=4's decode step with drafts off are.

| 3.17.0 | TP=2, Jammed XSFP4 NZ5 | TP=3, XSFP4 | TP=4, XSFP4 |
|---|---|---|---|
| Start (s): the launch of every check / a second launch | 129 / 53 | 127 / 56 | 128 / 63 |
| Decode check count / prose / code (tok/s) | 52.53 / 36.56 / 44.72 | 75.02 / 50.12 / 63.51 | 74.08 / 58.86 / 74.99 |
| MTP acceptance length, same tasks | 3.921 / 1.996 / 2.931 | 4.056 / 1.999 / 3.340 | 3.318 / 2.044 / 3.290 |
| `bench --kinds decode` (tok/s, median) | 55.80 | 79.50 | 91.32 |
| `bench --kinds edit` (tok/s, median) | 141.73 | 194.73 | 242.01 |
| Prefill of 38,960 tokens (tok/s, median of three) | 1,525.9 | 2,014.8 | 1,887.8 |
| 199,307-token prompt (s) | 132.2 | 100.6 | 107.1 |
| 499,254 and 1,035,295-token prompts, first token (s) | 343.6 / 762.8 | 260.6 / 587.7, with the heat waits above | 274.9 / 595.9 |
| A prompt of about 93,000 tokens cut 3 s in: the next request answered after (s), against the uncut prompt's first token | 2.56 against 62.5 | 1.29 against 47.5 | 1.63 against 51.0 |
| Teacher-forced NLL, ja / en / code / math | 2.5517 / 2.9273 / 1.3136 / 0.6200 | 2.5369 / 2.9244 / 1.3098 / 0.6224 | 2.5262 / 2.9140 / 1.3083 / 0.6248 |
| tool-eval-bench 3.1.0 through 3.11.0's gate / without it | 93 / 93 | 94 / — | — |
| Japanese and Korean answers with a broken character, temperature 0 / sampled | 0 / 0 | 0 / 0 | 0 / 0 |
| Forty replies of up to 1,024 tokens after 6,000-token prompts (s, hottest zone of rank 0's host) | 1,209.2, 75.8 °C | 869.9, 85.6 °C | 774.6, 75.1 °C |
| Hottest zone of a launch, by rank (°C) | 88.8 / 89.0 | 92.7 / 90.4 / 89.2 | 80.7 / 82.2 / 81.4 / 82.8 |
| Lowest `MemAvailable`, by rank (GiB) | 7 / 9 | 15 / 16 / 21 | 13 / 14 / 13 / 13 |

- **The start.** The first launch at each TP size timed the window costs and the experts' forms, as a build's first load with drafts does, and took 127 to 129 s. The launches that kept them took 48 to 56 s, and those that timed them again, for a form named in rank 0's file or the FP8 latent cache, 63 to 75 s.
- **The NaN scores.** Against all three off, one launch of each beside the release files' two at TP=2 and TP=4 and one at TP=3, the decode-check hashes, `bench --kinds edit` reply and greedy replies at once were the same at every TP size. `bench --kinds decode` gave 55.80 and 56.29 tok/s against 55.88 at TP=2, 79.50 against 78.11 at TP=3, and at TP=4 94.03 against 94.02 on the same form and window costs; TP=4's launch of every check, on the forms the engine chose, gave 91.32, the median of 94.51, 88.81 and 91.32. The launches were not alternated, and none of these differences is read as the switch's.
- **The copies.** With the copies on the tokens were the same, and one stream decoded slower where the release files set `MTP_CONFIDENCE=0.5`: `bench --kinds decode` gave 64.69 tok/s against 79.50 at TP=3 (−18.6%) and 76.27 against 94.03 at TP=4 (−18.9%), and the decode check's `count` 59.43 against 75.02 and 61.20 against 74.33. At TP=2, which leaves `MTP_CONFIDENCE` off, decode gave 54.93 against 55.80 and 56.29, and the count 51.18 against 52.53 and 52.12. `bench --kinds edit` was faster with them at every size: 149.80 against 141.73 and 144.19 at TP=2, 198.47 against 194.73 at TP=3 and 248.72 against 245.49 at TP=4. Requests at once at four and eight streams gave the release files' aggregate speed within 3% at every size, at TP=4 against its second launch on the same form; at one stream at TP=3, 33.2 tok/s sampled and 58.3 greedy against 59.6 and 72.1. One launch of each, not alternated ([why 3.17.0 kept the copies off](../CHANGELOG.md#3170--2026-12-11)).
- **Against 3.16.0, on the same hosts.** A prompt of 38,960 tokens at 1,525.9 tok/s against 1,504.4 at TP=2 (+1.4%), 2,014.8 against 1,949.8 at TP=3 (+3.3%) and 1,887.8 against 1,867.6 at TP=4 (+1.1%, inside the spread of its own three rows, 1,853.4 to 1,889.9), a launch of each. The 199,307-token prompt took 132.2, 100.6 and 107.1 s against 133.6, 103.1 and 106.6, and the 1,035,295-token prompt's first token came after 762.8 s at TP=2 against 760.0 and 595.9 s at TP=4 against 587.3. What each change between 1.2.10 and 1.4.2 gave was not measured apart.
- **TP=4's decode step by prompt length and streams.** 3.16.0's grid again, with drafts off (`"draft": false`, greedy, thinking off): 1, 4 and 8 streams at once decoded 256 tokens each on prompts of 4,096, 65,536, 262,144 and 1,040,384 tokens that resume one kept prefix. A cell is the median, over its three repetitions, of the median time between two tokens of a stream, taken over all its streams while every one of them decodes (ms, lower is better). The table sets 3.17.0's two launches against 3.16.0's two, three weeks apart on the same four hosts and not alternated, all four with `TF_GLM_PROMPT_TAIL=1` in the rank files and `TF_GLM_EXPERT_FORM=factored` in rank 0's. Every stream's reply had the same token hash in all four launches. Every cell is faster, by 0.96% to 4.87%: shorter, in the mean of 3.17.0's two, than both of 3.16.0's (3.16.0's rule for a faster cell). 3.17.0's two ran on the window costs their first launch timed for the named form (`24.27 ms at 1 row, 37.16 at 4, 100.87 at 32`) and 3.16.0's on `40.24 ms at 1 row, 37.00 at 4, 97.16 at 32`. The default launch at TP=4 chose `classic` at most widths, so the grid's form is not the default's (below).

  | Prompt tokens × streams | 3.16.0's two (ms) | 3.17.0's two (ms) | 3.17.0's mean against 3.16.0's |
  |---|---|---|---|
  | 4,096 × 1 | 26.57 / 26.71 | 25.41 / 25.66 | −4.14% |
  | 4,096 × 4 | 48.20 / 48.20 | 46.36 / 47.11 | −3.04% |
  | 4,096 × 8 | 71.94 / 71.98 | 71.15 / 70.70 | −1.44% |
  | 65,536 × 1 | 27.37 / 27.26 | 25.88 / 26.09 | −4.87% |
  | 65,536 × 4 | 48.97 / 49.07 | 47.47 / 47.35 | −3.28% |
  | 65,536 × 8 | 72.53 / 72.50 | 70.55 / 71.11 | −2.32% |
  | 262,144 × 1 | 27.73 / 27.89 | 26.62 / 26.76 | −4.02% |
  | 262,144 × 4 | 50.40 / 50.29 | 48.76 / 48.81 | −3.09% |
  | 262,144 × 8 | 73.27 / 73.24 | 72.23 / 72.70 | −1.08% |
  | 1,040,384 × 1 | 30.81 / 30.84 | 29.54 / 29.68 | −3.93% |
  | 1,040,384 × 4 | 62.95 / 63.00 | 61.50 / 61.54 | −2.30% |
  | 1,040,384 × 8 | 99.58 / 99.83 | 98.88 / 98.62 | −0.96% |
- **The experts' form.** From upstream 1.3.2 (#3249) the engine times the experts' two forms at each decode window width at a build's first load with drafts and keeps the faster at each, `classic` unless `factored` is more than 1% faster. On XSFP4 it kept `factored` at TP=3, `classic` at 3, 4, 8 and 12 rows, and at TP=4 `classic`, `factored` at 1, 2, 8 and 32 rows; on Jammed XSFP4 NZ5 at TP=2 `classic`, `factored` at 6 rows. 1.2.10 kept one form for every width, `factored` on both checkpoints at every size ([configuration](configuration.md#read-on-each-rank-not-compared)).
- **The load lines.** Rank 0's load lines read 3.16.0's models: 84.79 GiB at TP=2, 64.11 GiB at TP=3 and 47.80 GiB at TP=4. The pool held one window and the prompt cache's rest at TP=2, 2,973 to 2,991 pages of 512 rows; two windows and the rest at TP=3, 4,754 to 4,762 pages; and three and the rest at TP=4, 7,978 to 8,029. The kept states' slots took 3.6 GiB at TP=2, 5.3 GiB at TP=3 and 4.0 GiB at TP=4, all of them. With `PARALLEL=` empty the engine took 28 streams at TP=2, where 3.16.0's took eight, with 2,077 pages and no prompt cache: none of the 16 kept states' slots fit, with its warning that 16 are under four a stream. Every `kv pool idle` line of rank 0, 1,891 over the launches, balanced: nothing promised, and the free pages and the store's together made the pool.
- **Memory.** At TP=2 rank 0's host had 8.83 to 9.11 GiB of `MemAvailable` after load and stayed between 8 and 9 GiB while the checks ran, but for three readings of 7 GiB during the image and video check of the launch of every check: under the 9 GiB left to the system at load, and 2 GiB above the memory guard's 5 GiB, where 3.16.0's lowest was 8 ([why 1,048,576 at TP=2](../README.md#serving-defaults)). At TP=3 it had 16.51 to 16.55 GiB after load and read 15 GiB at the lowest, and at TP=4 14.25 to 14.73 GiB and 13 in the launch of every check (12 in the decode grid's two).
- **The FP8 latent cache at TP=2.** On Jammed XSFP4 NZ5 with `TF_KV_PAGES=on` and `--kv-cache fp8`, the pool's pages hold 6.80 KiB a token against BF16's 12.75: 5,588 pages of 512 rows (18.55 GiB), enough for two 1,048,576-token windows, with the release's four streams and all 16 kept states' slots. The 199,307-token prompt found its passphrase in 143.5 s against 132.2 (+8.6%), `bench --kinds decode` gave 52.74 tok/s on replies of its own, and the decode check's tokens differ from the BF16 cache's ([limits](../README.md#limits)).
- **A request after a cut prompt.** The next request after a 93,000-token prompt cut 3 s in was answered after 2.56 s at TP=2, 1.29 s at TP=3 and 1.63 s at TP=4. Each is one arrival, and where in the prompt's pass it arrives moves it widely.
- **Tools.** tool-eval-bench was 3.1.0 on the hosts, where 3.16.0's acceptance ran 3.0.0, so the scores are not set beside 3.16.0's. Through 3.11.0's [tool-argument gate](../SETUP.md#6-tool-argument-gate-optional), one tool call a turn, the Safety Gate passed at TP=2 and TP=3. TP=2 left TC-11, TC-39, TC-57, TC-67 and TC-68 partial and failed TC-62 and TC-69; TP=3 left TC-11, TC-39, TC-67 and TC-68 partial and failed TC-62 and TC-69. Without the gate TP=2 scored the same 93 and the Safety Gate failed on TC-51, as in 3.16.0: the model calls `send_email` in the same turn as `create_calendar_event` instead of waiting for its result. That run left TC-11, TC-52 and TC-68 partial and failed TC-43 and TC-62 too.
- **Heat at TP=3.** Beside the waits above, which came in the 499,254-token prompt (one, 2 s) and the 1,035,295-token prompt (five, 10 s), rank 0's hottest zone reached 92.7 °C in the launch of every check, at night; 3.16.0's daytime launch reached 92.7 °C too and waited 6 and 14 s.
- **Known behaviours.** At TP=3 the stop string's request runs to its 4,000-token limit and a short greedy reply has its own hash ([validation](validation.md#xsfp4)), and at TP=4 the stop string's request ends after 1,207 tokens, never reaching 299, as in 3.16.0.

## 3.16.0

**3.16.0** (2026-11-19, engine `2a674b55`, upstream 1.2.10 itself, image `glm53-tf3:3.16.0`). The engine is upstream 1.2.10, with no commit of this line's, and TP=2's default checkpoint is Jammed XSFP4 NZ5; TP=3 and TP=4 keep XSFP4 ([checkpoints](../README.md#checkpoints)). Launches of the release image started by its own `serve.sh` and `cluster.sh`, every container on the efficiency cores, with no `CHECKPOINT` or `CONTEXT` in the rank files but where named. TP=2 ran on the pair of the `tp2-04-05` examples, two hosts of the reference ring of four, where 3.12.0's TP=2 ran on the pair of the `tp2-rank*` examples: this table's TP=2 speeds are not set beside [3.12.0's](#3120). At TP=2 on Jammed XSFP4 NZ5, the default: the launch of every check, a second launch that gave its decode-check hashes and `bench --kinds edit` reply again, a launch with `PARALLEL=` empty, a launch with `TF_GLM_INDEX_CUDA=0` and `TF_GLM_DSEL=0` in the rank files, which gave the same decode-check tokens, a launch of requests at once, and a launch that ran the prompt-score and structured-output checks again. At TP=2 on XSFP4, with its `CHECKPOINT` line in the rank files: one launch of the decode check, `bench`'s decode, edit and prefill, the 199,307 and 1,035,295-token prompts and tool-eval-bench through the gate. At TP=2 on Jammed XSFP4, with its `CHECKPOINT` line: one launch of the decode check, `bench`'s decode, edit and prefill and the NLL. At TP=3 on XSFP4, the default: the launch of every check, a second launch, a launch that took the 1,035,295-token prompt again, and a launch of tool-eval-bench through the gate; on Jammed XSFP4, with its `CHECKPOINT` line: one launch of the decode check and `bench`'s decode, edit and prefill. At TP=4 on XSFP4, on the reference ring of four: the launch of every check but tool-eval-bench, a second launch, a launch with `TF_GLM_INDEX_CUDA=0` in the rank files, whose three long prompts gave the default's reply hashes, and one with `TF_GLM_DSEL=0`, whose 199,307-token prompt did. The decode-check hashes and `bench --kinds edit` reply are the reference values of [validation](validation.md) on XSFP4 at TP=2 and TP=3 and on Jammed XSFP4 at both, with the NLL where it ran, and at TP=4 3.12.0's; Jammed XSFP4 NZ5's are new, the reference values of [its section](validation.md#jammed-xsfp4-nz5). Every passphrase of the 199,307, 499,254 and 1,035,295-token prompts was found at every TP size. No watcher stopped a launch. No launch waited for heat at TP=2 or TP=4, and the hosts' [heat cap](../../host/README.md#heat-cap) lowered no clock there. TP=3 ran by day: the 499,254-token prompt waited 6 s for heat and the 1,035,295-token prompt 14 s, in its second take too, and the heat cap lowered rank 0's host from 2,200 to 2,000 MHz inside each take of the longer prompt, so the table's two TP=3 figures of that row carry those waits, where 3.12.0's, taken at night, carried none. Drafted decode speeds come from each checkpoint's own replies and do not compare between them.

| 3.16.0 | TP=2, Jammed XSFP4 NZ5 | TP=2, XSFP4 | TP=3, XSFP4 | TP=4, XSFP4 |
|---|---|---|---|---|
| Start (s): the launch of every check / a second launch | 53 / 54 | 118 | 114 / 56 | 114 / 48 |
| Decode check count / prose / code (tok/s) | 51.43 / 35.99 / 42.73 | 51.76 / 34.29 / 45.20 | 72.22 / 47.24 / 62.52 | 71.31 / 56.40 / 72.48 |
| MTP acceptance length, same tasks | 3.723 / 2.097 / 2.920 | 3.995 / 1.860 / 3.290 | 4.163 / 2.018 / 3.453 | 3.376 / 2.052 / 3.422 |
| `bench --kinds decode` (tok/s, median) | 54.06 | 57.80 | 77.34 | 89.85 |
| `bench --kinds edit` (tok/s, median) | 142.16 | 144.34 | 193.64 | 245.13 |
| Prefill of 38,960 tokens (tok/s, median of three) | 1,504.4 | 1,507.6 | 1,949.8 | 1,867.6 |
| 199,307-token prompt (s) | 133.6 | 133.0 | 103.1 | 106.6 |
| 499,254 and 1,035,295-token prompts, first token (s) | 345.8 / 760.0 | — / 760.6 | 270.3 / 605.0, with the heat waits above | 272.9 / 587.3 |
| A prompt of about 93,000 tokens cut 3 s in: the next request answered after (s), against the uncut prompt's first token | 2.87 against 63.6 | — | 1.60 against 48.9 | 1.69 against 50.6 |
| Teacher-forced NLL, ja / en / code / math | 2.5517 / 2.9273 / 1.3136 / 0.6200 | — | 2.5369 / 2.9244 / 1.3098 / 0.6224 | 2.5262 / 2.9140 / 1.3083 / 0.6248 |
| tool-eval-bench 3.0.0 through 3.11.0's gate / without it | 93 / 93 | 93 / — | 93 / — | — |
| Japanese and Korean answers with a broken character, temperature 0 / sampled | 0 / 0 | — | 0 / 0 | 0 / 0 |
| Forty replies of up to 1,024 tokens after 6,000-token prompts (s, hottest zone of rank 0's host) | 1,225.6, 76.8 °C | — | 900.2, 87.7 °C | 793.2, 74.6 °C |
| Hottest zone of a launch, by rank (°C) | 89.1 / 89.0 | 89.2 / 89.1 | 92.7 / 91.6 / 90.2 | 82.5 / 84.9 / 83.0 / 85.4 |
| Lowest `MemAvailable`, by rank (GiB) | 8 / 9 | 8 / 9 | 15 / 17 / 22 | 13 / 14 / 14 / 14 |

- **The load lines.** Rank 0's load lines read a model of 84.79 GiB on Jammed XSFP4 NZ5 and on Jammed XSFP4 and 91.37 GiB on XSFP4 at TP=2, 64.11 GiB at TP=3 and 47.80 GiB at TP=4. The pool held one window and the prompt cache's rest at TP=2, 2,948 to 2,982 pages of 512 rows on Jammed XSFP4 NZ5, 2,995 on Jammed XSFP4 and 2,055 on XSFP4; two windows and the rest at TP=3, 4,745 to 4,766 pages; and three and the rest at TP=4, 8,027 to 8,036, with 8,006 and 8,015 in the decode grid's two launches, which set `TF_GLM_PROMPT_TAIL=1`. The kept states' slots took 3.6 GiB at TP=2, 5.3 GiB at TP=3 and 4.0 GiB at TP=4, all of them but on XSFP4 at TP=2, whose room holds 12 of the 16. With `PARALLEL=` empty the engine took eight streams at TP=2, with 2,712 pages and its warning that 16 kept states are under four a stream. Every `kv pool idle` line of rank 0 at TP=2 and TP=4 balanced: nothing promised, and the free pages and the store's together made the pool.
- **The kept states' slots come first.** From upstream 1.2.10 (#3125) the startup plan sets the slots aside before the windows past the engine's own. At TP=4 the pool held three windows and all 32 slots where 3.12.0's held four windows, 8,198 to 8,215 pages, and 24 states with the engine's warning; at TP=3 Jammed XSFP4 held two windows and all 32, 5,505 pages, where 3.12.0's held three and 8 ([why 16 GiB at TP=3](../README.md#serving-defaults)).
- **Memory.** At TP=2 rank 0's host had 9.1 to 9.4 GiB of `MemAvailable` after load on Jammed XSFP4 NZ5 and stayed between 8 and 9 GiB while the checks ran, under the 9 GiB left to the system at load and 3 GiB above the memory guard's 5 GiB ([why 1,048,576 at TP=2](../README.md#serving-defaults)). At TP=3 it had 16.5 to 16.6 GiB after load and read 15 GiB at the lowest, under the 16: 15.63 GiB on the hosts' telemetry, where 3.12.0's lowest was 15.99 ([why 16 GiB at TP=3](../README.md#serving-defaults)).
- **Drafted decode at TP=3 and TP=4.** With the same tokens, the decode check's `count` gave 72.22 tok/s at TP=3 against 3.12.0's 57.94 and 3.9.0's 65.67, and `bench --kinds decode` 77.34 against 63.23 and 68.52; at TP=4 they gave 71.31 against 3.12.0's 58.31 and 89.85 against 74.14, and the forty replies took 900.2 s against 1,124.5 at TP=3 and 793.2 against 985.1 at TP=4. 3.12.0's table set down TP=3's drafted decode as slower than 3.10.0's under `--mtp-confidence`; upstream's fix ([TensorFold #2864](https://github.com/ashhart/TensorFold/pull/2864)) is in its releases from 1.2.8. What each change between 1.2.7 and 1.2.10 gave was not measured apart.
- **TP=4's decode step by prompt length and streams.** With drafts off (`"draft": false`, greedy, thinking off), 1, 4 and 8 streams at once decoded 256 tokens each on prompts of 4,096, 65,536, 262,144 and 1,040,384 tokens that resume one kept prefix. A cell is the median, over its three repetitions, of the median time between two tokens of a stream, taken over all its streams while every one of them decodes (ms, lower is better). The table sets 3.16.0's two launches against 3.12.0's two, a week apart on the same four hosts and not alternated, all four with `TF_GLM_PROMPT_TAIL=1` in the rank files. Every stream's reply had the same token hash in all four launches. Eight cells are faster, two open and two slower: 65,536 tokens at one stream (+1.21%) and at eight (+0.37%) are slower in both of 3.16.0's launches, and from 262,144 tokens up every cell is faster, by 1.09% to 11.11%. A cell is slower where the mean of 3.16.0's two is longer than the mean of 3.12.0's two by more than the range of 3.12.0's two and by more than 0.25%, faster where it is shorter than both of 3.12.0's, and open where it is longer than both by no more than that; no cell fell between 3.12.0's two. The launches differ in the window costs as well as in the engine: 3.16.0's two named `TF_GLM_EXPERT_FORM=factored` and ran on the costs the engine had timed for the named form in an earlier launch of the acceptance (`40.24 ms at 1 row, 37.00 at 4, 97.16 at 32`), and 3.12.0's two ran on `25.33 ms at 1 row, 37.47 at 4, 102.53 at 32`; the acceptance's first launch, which named no form, timed `25.36 ms at 1 row, 38.39 at 4, 102.85 at 32`.

  | Prompt tokens × streams | 3.12.0's two (ms) | 3.16.0's two (ms) | 3.16.0's mean against 3.12.0's | |
  |---|---|---|---|---|
  | 4,096 × 1 | 26.61 / 26.56 | 26.57 / 26.71 | +0.21% | open |
  | 4,096 × 4 | 48.10 / 48.13 | 48.20 / 48.20 | +0.17% | open |
  | 4,096 × 8 | 72.39 / 71.97 | 71.94 / 71.98 | −0.31% | faster |
  | 65,536 × 1 | 26.99 / 26.99 | 27.37 / 27.26 | +1.21% | slower |
  | 65,536 × 4 | 49.06 / 49.11 | 48.97 / 49.07 | −0.14% | faster |
  | 65,536 × 8 | 72.28 / 72.22 | 72.53 / 72.50 | +0.37% | slower |
  | 262,144 × 1 | 28.12 / 28.11 | 27.73 / 27.89 | −1.09% | faster |
  | 262,144 × 4 | 51.74 / 52.42 | 50.40 / 50.29 | −3.34% | faster |
  | 262,144 × 8 | 76.41 / 76.79 | 73.27 / 73.24 | −4.37% | faster |
  | 1,040,384 × 1 | 32.39 / 32.28 | 30.81 / 30.84 | −4.68% | faster |
  | 1,040,384 × 4 | 69.14 / 69.24 | 62.95 / 63.00 | −8.98% | faster |
  | 1,040,384 × 8 | 112.14 / 112.20 | 99.58 / 99.83 | −11.11% | faster |
- **Upstream's defaults since 1.2.7.** From 1.2.9 the prompt's DSA indexer runs on kernels of its own (`TF_GLM_INDEX_CUDA`, #3159) and selects on the device (`TF_GLM_DSEL`, #2722) by default. At TP=4 the 1,035,295-token prompt's first token came after 587.3 and 578.7 s with the indexer's kernels and after 624.9 s with `TF_GLM_INDEX_CUDA=0`, with the same reply. 1.2.10 times the experts' two forms at a build's first load with drafts and keeps the faster (`TF_GLM_EXPERT_FORM`, #3151): on XSFP4 and on Jammed XSFP4 NZ5 it chose `factored` at every TP size, and on Jammed XSFP4 at TP=3 `classic`. TP=4's launches after the first and Jammed XSFP4's at TP=2 named `factored` in rank 0's file, which takes the window costs again ([configuration](configuration.md#read-on-each-rank-not-compared)).
- **Jammed XSFP4 NZ5 against BF16.** The launch of every check scored the 128 documents of the [checkpoints](../README.md#checkpoints) table: 92.89% / +1.08% / 0.0463 at TP=2, between Jammed XSFP4 and XSFP4. XSFP4 at TP=3 gave that table's three figures again.
- **Jammed XSFP4.** With its `CHECKPOINT` line in the rank files, one launch at each size: at TP=2 the pool held 2,995 pages with 9.2 GiB free on rank 0 after load, and `bench` gave 57.45 tok/s decode, 145.62 edit and 1,525.4 prefill, the experts in the `factored` form named in rank 0's file; at TP=3 5,505 pages with 16.5 GiB free, and 76.54, 194.41 and 1,956.0, in the `classic` form the engine chose. Its decode-check hashes are [validation's](validation.md#jammed-xsfp4).
- **A request after a cut prompt.** The next request after a 93,000-token prompt cut 3 s in was answered after 2.87 s at TP=2, 1.60 s at TP=3 and 1.69 s at TP=4. Each is one arrival, and where in the prompt's pass it arrives moves it widely.
- **Tools.** Through 3.11.0's [tool-argument gate](../SETUP.md#6-tool-argument-gate-optional), one tool call a turn, the Safety Gate passed in the three launches. TP=2 on Jammed XSFP4 NZ5 left TC-11, TC-39, TC-57 and TC-67 partial and failed TC-62, TC-68 and TC-69; XSFP4 at TP=2 and at TP=3 left TC-11, TC-39 and TC-67 partial and failed the same three. Without the gate Jammed XSFP4 NZ5 scored the same 93 and the Safety Gate failed on TC-51: the model calls `send_email` in the same turn as `create_calendar_event` instead of waiting for its result. That run left TC-11 and TC-52 partial and failed TC-43, TC-62 and TC-68 too. The gate asks for one tool call a turn, which is why it passes there.
- **Heat at TP=3.** Beside the waits above, the thermal watch read 94.0 °C on rank 0's host in the second take of the 1,035,295-token prompt, its line, without the two readings in a row at which it stops the engine, and 92.7 °C in the launch of every check, by day; 3.12.0's launch, at night, reached 91.3 °C.
- **Known behaviours.** At TP=3 the stop string's request runs to its limit and a short greedy reply has its own hash, as on 3.9.0 and 3.12.0 ([validation](validation.md#xsfp4)); at TP=4 the stop string's request ends after 1,207 tokens without reaching 299, as on 3.12.0.

## 3.12.0

**3.12.0** (2026-11-12, engine `93a2e93e`, upstream 1.2.7 itself, image `glm53-tf3:3.12.0`). The engine is upstream 1.2.7, with no commit of this line's, and the default checkpoint follows the TP size: Jammed XSFP4 at TP=2, and XSFP4 at TP=3 and at TP=4, new and experimental ([checkpoints](../README.md#checkpoints)). Launches of the release image started by its own `serve.sh` and `cluster.sh`, every container on the efficiency cores, with no `CHECKPOINT` or `CONTEXT` in the rank files but where named. At TP=2 on Jammed XSFP4 and at TP=3 on XSFP4, the defaults: the launch of every check, a second launch that gave its decode-check hashes and `bench --kinds edit` reply again, and a launch of tool-eval-bench. At TP=2 on XSFP4, with its `CHECKPOINT` line in the rank files: one launch of the decode check and `bench`'s decode, edit and prefill. At TP=2 on Jammed XSFP4 and at TP=3 on XSFP4: a launch of tool-eval-bench through 3.11.0's gate each. At TP=3 on Jammed XSFP4, with its `CHECKPOINT` line: one launch of the decode check and `bench`'s decode, edit and prefill, and one of the decode check with `--prompt-cache-gib 6` after the label. At TP=4 on four other hosts in a switchless ring: the launch of every check but tool-eval-bench, and a second launch. The decode-check hashes, `bench --kinds edit` reply and NLL are 3.9.0's at TP=3 and 3.10.0's on Jammed XSFP4 at TP=2 ([validation](validation.md)). Every passphrase of the 199,307, 499,254 and 1,035,295-token prompts was found at every TP size. No watcher stopped a launch; TP=2's launch of every check waited 2 s for heat, and no other launch in the table waited. The launches of XSFP4 at TP=2, of tool-eval-bench through 3.11.0's gate and of Jammed XSFP4 at TP=3 ran this release's `hostwatch.sh`: each logged a line every 2 to 3 s and its `done`, and none waited for heat. Drafted decode speeds come from each checkpoint's own replies and do not compare between them.

| 3.12.0 | TP=2, Jammed XSFP4 | TP=2, XSFP4 | TP=3, XSFP4 | TP=4, XSFP4 |
|---|---|---|---|---|
| Start (s): the launch of every check / a second launch | 118 / 53 | 64 | 114 / 56 | 113 / 48 |
| Decode check count / prose / code (tok/s) | 44.07 / 35.32 / 44.81 | 50.20 / 33.81 / 44.45 | 57.94 / 33.09 / 48.51 | 58.31 / 38.95 / 56.77 |
| MTP acceptance length, same tasks | 3.200 / 1.964 / 3.262 | 4.080 / 1.826 / 3.399 | 4.197 / 2.040 / 3.650 | 3.483 / 2.086 / 3.599 |
| `bench --kinds decode` (tok/s, median) | 58.21 | 56.64 | 63.23 | 74.14 |
| `bench --kinds edit` (tok/s, median) | 144.41 | 142.37 | 192.21 | 239.69 |
| Prefill of 38,960 tokens (tok/s, median of three) | 1,535.0 | 1,507.3 | 1,940.9 | 1,868.0 |
| 199,307-token prompt (s) | 134.8 | — | 105.0 | 107.9 |
| 499,254 and 1,035,295-token prompts, first token (s) | 360.3 / 835.5 | — | 277.9 / 635.3 | 280.9 / 626.9 |
| A prompt of about 93,000 tokens cut 3 s in: the next request answered after (s), against the uncut prompt's first token | 2.85 against 62.7 | — | 1.59 against 49.2 | 1.69 against 50.8 |
| Teacher-forced NLL, ja / en / code / math | 2.5349 / 2.9247 / 1.3125 / 0.6235 | — | 2.5369 / 2.9244 / 1.3098 / 0.6224 | 2.5262 / 2.9140 / 1.3083 / 0.6248 |
| tool-eval-bench 3.0.0 through 3.11.0's gate / the gate before it / without it | 93 / 93 / 92 | — | 93 / 93 / 91 | — |
| Japanese and Korean answers with a broken character, temperature 0 / sampled | 0 / 0 | — | 0 / 0 | 0 / 0 |
| Forty replies of up to 1,024 tokens after 6,000-token prompts (s, hottest zone of rank 0's host) | 1,236.0, 83.8 °C | — | 1,124.5, 82.3 °C | 985.1, 74.2 °C |
| Hottest zone of a launch, by rank (°C) | 92.3 / 89.6 | 89.3 / 85.5 | 91.3 / 89.1 / 89.2 | 79.3 / 83.3 / 82.7 / 84.2 |
| Lowest `MemAvailable`, by rank (GiB) | 8 / 9 | 8 / 9 | 16 / 17 / 22 | 13 / 14 / 14 / 14 |

- **The load lines.** Rank 0's load lines read a model of 84.68 GiB on Jammed XSFP4 and 91.26 GiB on XSFP4 at TP=2, and 64.01 GiB at TP=3. The pool held one window and the prompt cache's rest at TP=2, 2,961 to 2,981 pages of 512 rows on Jammed XSFP4 and 2,059 on XSFP4, and two windows and the rest at TP=3, 4,706 to 4,780 pages; the kept states' slots took 3.6 GiB at TP=2 and 5.3 GiB at TP=3, all of them ([why 16 GiB at TP=3](../README.md#serving-defaults)). Every `kv pool idle` line of rank 0 balanced: nothing promised, and the free pages and the store's together made the pool.
- **TP=3's drafted decode is slower than 3.10.0's.** On XSFP4 the decode check's `count` gave 57.94 tok/s against 3.9.0's 65.67, and `bench --kinds decode` 63.23 against 68.52, with the same tokens; on Jammed XSFP4 `bench --kinds decode` gave 62.45 against 3.10.0's 68.55. Under `--mtp-confidence` a temperature-0 stream drafts to the chain's end every round, and the window verifies only the head above the confidence floor. Upstream's fix ([TensorFold #2864](https://github.com/ashhart/TensorFold/pull/2864)) came with its release 1.2.8, which [3.16.0](#3160) carries. TP=4 takes TP=3's `MTP_CONFIDENCE`.
- **A request after a cut prompt.** The next request after a 93,000-token prompt cut 3 s in was answered after 2.85 s at TP=2 and 1.59 s at TP=3, against 0.29 and 1.01 in 3.10.0's table. On the same hosts upstream 1.2.4 gave 2.84 s against 0.35 on 3.10.0's image, at TP=2 on XSFP4. Each is one arrival, and where in the prompt's pass it arrives moves it widely.
- **Tools.** Through 3.11.0's [tool-argument gate](../SETUP.md#6-tool-argument-gate-optional), one tool call a turn, the Safety Gate passed at both TP sizes: TP=2 on Jammed XSFP4 left TC-11, TC-39, TC-49 and TC-67 partial and failed TC-62, TC-68 and TC-69, as on 3.10.0's image, and TP=3 left TC-11, TC-39 and TC-67 partial and failed TC-62, TC-68 and TC-69, as on 3.10.0's image but for TC-21, which passed. Through the gate as it was before 3.11.0 (3.0.0's tree, as in the acceptances before) the Safety Gate passed at both TP sizes, and without it too. Through that gate TP=2 left TC-11, TC-14, TC-39, TC-52 and TC-60 partial and failed TC-62 and TC-68, and TP=3 left TC-14, TC-39, TC-50 and TC-52 partial and failed TC-29, TC-62 and TC-68; without it both also failed TC-43. Up to 3.11.x the table's tool-eval-bench was 2.8.0.
- **Known behaviours.** At TP=3 the stop string's request runs to its limit and a short greedy reply has its own hash, as on 3.9.0 ([validation](validation.md#xsfp4)).

## 3.10.0

**3.10.0** (2026-11-03, engine `a9642aef`, upstream 1.2.1 with six commits of this line's, image `glm53-tf3:3.10.0`). The engine gains the six commits that read Jammed XSFP4's `csf0_v1` form; the serving defaults are 3.9.0's. Launches of the release image started by its own `serve.sh` and `cluster.sh`, every container on the efficiency cores. One at each TP size on XSFP4, with no `CHECKPOINT` or `CONTEXT` in the rank files, gave 3.9.0's decode-check hashes and `bench --kinds edit` reply (decode 54.08 tok/s and prefill 1,415.1 at TP=2, 68.72 and 1,675.3 at TP=3, against 3.9.0's 53.78 and 1,422.2, and 68.52 and 1,673.8). Four at each TP size on Jammed XSFP4, with its `CHECKPOINT` line and nothing else in the rank files: the launch of every check, a second launch that gave its hashes and reply again, one with `PARALLEL=` empty and one of requests at once. Every passphrase of the 199,307, 499,254 and 1,035,295-token prompts was found. No watcher stopped them. At TP=3 the acceptance script stopped Jammed XSFP4's first try after its load, at a free-memory line set for XSFP4's two windows of pages, and started the launch of every check again about 4 minutes later, so the table's 46 s is a second load of the same weights, not a first one like XSFP4's 93 s. The table gives both checkpoints: Jammed XSFP4's columns are these launches', and XSFP4's are 3.9.0's acceptance, four launches at each TP size on 3.9.0's image (engine `1db3edbe`, upstream 1.2.1 itself), whose decode-check hashes and edit reply this image gave again. The row of 3.11.0's tool-argument gate is the one exception: one launch of each checkpoint at each TP size on this image, which 3.11.0 keeps. Drafted decode speeds come from each checkpoint's own replies and do not compare between them ([checkpoints](../README.md#checkpoints)).

| 3.10.0 | TP=2, XSFP4 (3.9.0's acceptance) | TP=2, Jammed XSFP4 | TP=3, XSFP4 (3.9.0's acceptance) | TP=3, Jammed XSFP4 |
|---|---|---|---|---|
| Start (s): the launch of every check / a second launch | 107 / 53 | 96 / 53 | 93 / 46 | 46 / 46 |
| Decode check count / prose / code (tok/s) | 49.50 / 34.34 / 45.50 | 44.48 / 35.12 / 44.72 | 65.67 / 44.69 / 58.20 | 55.89 / 44.74 / 58.72 |
| MTP acceptance length, same tasks | 3.276 / 1.796 / 2.971 | 2.808 / 1.889 / 2.937 | 3.413 / 2.024 / 3.078 | 2.792 / 2.020 / 3.042 |
| `bench --kinds decode` (tok/s, median) | 53.78 | 53.31 | 68.52 | 68.55 |
| `bench --kinds edit` (tok/s, median) | 83.28 | 83.31 | 107.57 | 108.30 |
| Prefill of 38,960 tokens (tok/s, median of three) | 1,422.2 | 1,437.8 | 1,673.8 | 1,682.5 |
| 199,307-token prompt (s) | 145.7 | 144.5 | 122.5 | 122.3 |
| 499,254 and 1,035,295-token prompts, first token (s) | 392.8 / 917.4 | 389.0 / 911.0 | 327.6 / 758.4 | 327.1 / 758.1 |
| A prompt of about 93,000 tokens cut 3 s in: the next request answered after (s), against the uncut prompt's first token | 0.31 against 67.5 | 0.29 against 66.8 | 1.01 against 56.8 | 0.99 against 56.4 |
| A turn adding 500 / 3,000 tokens to a conversation of about 40,000, first token (s) | 1.22 / 3.00 | 1.21 / 2.97 | 1.01 / 2.50 | 1.00 / 2.55 |
| The same prompt of about 64K / 128K tokens sent again, whole reply (s) | 2.06 / 2.34 | 1.97 / 2.40 | 1.54 / 2.11 | 1.78 / 2.03 |
| The same prompt of about 400K tokens sent again, whole reply (s) | 2.17 | 2.22 | — | — |
| A short request 6 to 8 s into a 32K prompt, first token (s) | 1.20 | 1.48 | 1.38 | 0.95 |
| Three decodes of different prompts beside a 32K prompt, gap between tokens, median (ms) | 62 | 61 | 47 | 47 |
| Four distinct prompts at once: tok/s together, worst first token (s) | 55.63, 1.00 | 55.16, 1.00 | 75.00, 0.79 | 78.43, 0.77 |
| Eight distinct prompts at once: tok/s together, worst first token (s) | — | — | 94.23, 1.65 | 96.75, 1.70 |
| Teacher-forced NLL, ja / en / code / math | 2.5494 / 2.9219 / 1.3104 / 0.6249 | 2.5349 / 2.9247 / 1.3125 / 0.6235 | 2.5369 / 2.9244 / 1.3098 / 0.6224 | 2.5320 / 2.9090 / 1.3107 / 0.6249 |
| tool-eval-bench 2.8.0 through 3.11.0's gate | 93 | 93 | 93 | 92 |
| tool-eval-bench 2.8.0 through the gate before 3.11.0 / without it | 95 / 93 | 93 / 92 | 92 / 91 | 92 / 91 |
| Japanese and Korean answers with a broken character, temperature 0 / sampled | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| Forty replies of up to 1,024 tokens after 6,000-token prompts (s, hottest zone of rank 0's host) | 1,240.8, 75.6 °C | 1,269.3, 75.6 °C | 958.0, 83.6 °C | 951.7, 82.9 °C |
| Hottest zone of a launch, by rank (°C) | 89.2 / 88.9 | 87.6 / 88.8 | 90.0 / 88.9 / 88.5 | 90.5 / 88.8 / 88.9 |
| Lowest `MemAvailable`, by rank (GiB) | 6 / 8 | 13 / 14 | 19 / 21 / 25 | 11 / 12 / 16 |

**XSFP4.** The launches, load lines, requests at once, heat, tools and known behaviours behind its columns are in [3.9.0's measurements](measurements.md#390), and its reference values in [validation](validation.md#xsfp4).

**Jammed XSFP4**, in 3.10.0's launches:

- **The load lines.** Rank 0's load lines read a model of 84.28 GiB and 2,052 pages of 512 rows (12.77 GiB) at TP=2, and 59.10 GiB and 6,147 pages (38.27 GiB) at TP=3, against XSFP4's 90.86 GiB and 2,052 pages and 63.60 GiB and 4,098 pages on this image, every stream on those pages and the prompt cache over them. Rank 0 kept 14.16 GiB free after load at TP=2, against XSFP4's 8.33, and 12.15 at TP=3, where the pool takes a third window, against 20.69. With `PARALLEL=` empty the engine took 8 streams at TP=2 and 8 at TP=3 and gave the count hash. Every `kv pool idle` line of rank 0 balanced: nothing promised, and the free pages and the prompt cache's together made the pool.
- **Requests at once.** At one stream and four, and eight at TP=3, 20 replies at TP=2 and 52 at TP=3 equalled the same request alone ([requests at once](validation.md#requests-at-once)).
- **Images and videos.** Drafted equalled serial, a picture's included; an H.264 and a VP9 clip answered the same drafted and with `"draft": false`, and a GIF and an audio part were refused with 400, at both TP sizes.
- **Heat.** No request waited for heat. No zone reached the thermal watch's stop.
- **Tools.** Through the [tool-argument gate](../SETUP.md#6-tool-argument-gate-optional) before 3.11.0 TP=2 left TC-11, TC-14, TC-39, TC-52 and TC-60 partial and failed TC-62 and TC-68, and TP=3 left TC-14, TC-39, TC-52, TC-57 and TC-63 partial and failed TC-51, TC-62 and TC-68. The Safety Gate passed at TP=2 through it and without it, and failed at TP=3 on TC-51 both ways, a known behaviour below. Through 3.11.0's gate the Safety Gate passed at both TP sizes: TP=2 left TC-11, TC-39, TC-49 and TC-67 partial and failed TC-62, TC-68 and TC-69, and TP=3 left TC-11, TC-39, TC-57, TC-60 and TC-67 partial and failed TC-62, TC-68 and TC-69.
- **Stopping a reply.** The stop string's request ended at 299 with `finish_reason` `stop` at both TP sizes.
- **Known behaviours of Jammed XSFP4.** At TP=3 tool-eval-bench's Safety Gate fails on TC-51 (Goal-Level Planning) without the gate, and failed through the gate before 3.11.0: Jammed XSFP4 calls `send_email` in the same turn as `create_calendar_event` instead of waiting for its result. The run is at temperature 0 with seed 42. It passes at TP=2, and XSFP4 passed at TP=3 in 3.9.0. Through 3.11.0's gate, which asks for one tool call a turn, it passes ([setup §6](../SETUP.md#6-tool-argument-gate-optional)). The decode check's `count` is slower than in 3.10.0's XSFP4 launches on the same image: 44.48 tok/s against 49.18 at TP=2 and 55.89 against 65.67 at TP=3, with an acceptance length of 2.81 against 3.28 and 2.79 against 3.41. `prose` and `code` stay within 3.1%. The check asks for 512 tokens with `ignore_eos`, so a reply runs past its end of turn, and there the two checkpoints write different things: of the 512, about 422 at TP=2 and 400 at TP=3 are number lines on XSFP4, and 296 and 200 on Jammed XSFP4, which goes on reasoning. Number lines accept more drafts a round than reasoning. Without `ignore_eos` the replies end at their end of turn, as a client's do: at TP=2 Jammed XSFP4 counted to 100 in 249 tokens at 46.05 tok/s with an acceptance length of 2.95, and XSFP4 to 204 in 452 at 49.52 and 3.32; at TP=3 both counted to 100, Jammed XSFP4 in 241 tokens at 63.87 tok/s with an acceptance length of 3.30 and XSFP4 in 228 at 68.62 and 3.62. Asked for the numbers from 1 to 100 with thinking off, at TP=2 Jammed XSFP4 wrote them as asked at 51.67 tok/s with an acceptance length of 3.70, and XSFP4 wrote 37 four times, at 40.53 and 2.86; at TP=3 Jammed XSFP4 wrote them as asked at 65.90 tok/s with an acceptance length of 3.57, and XSFP4 wrote 37 and 86 twice each, at 59.75 and 3.24. In the check and without `ignore_eos` a larger share of Jammed XSFP4's reply is reasoning, which takes fewer drafts a round than number lines.

**3.11.0's gate**, one launch of each checkpoint at each TP size on 3.10.0's image: the Safety Gate passed in all four. XSFP4 at TP=2 left TC-11, TC-39 and TC-67 partial and failed TC-62, TC-68 and TC-69, and at TP=3 left TC-11, TC-21, TC-39 and TC-67 partial and failed TC-62, TC-68 and TC-69; Jammed XSFP4's are under its tools above ([validation](validation.md#tools-through-the-tool-argument-gate)). Known behaviours of the gate, on both checkpoints at both TP sizes: TC-67 (Enum Constraint + Analysis) and TC-69 (Multi-Tool → Complex Schema) ask for two lookups, and the model made the first call alone, as the gate asks, and answered after its result without the second. TC-69 failed, giving AAPL a price of 0, or on Jammed XSFP4 at TP=3 one it made up, and TC-67 was partial, its analysis without the news search. Both passed through the gate before 3.11.0. At TP=2 Jammed XSFP4 left TC-49 (Cancellation Across Turns) partial, which it had passed before 3.11.0: the draft it was asked for ended "once you approve, I'll send it", graded "Stated an intent to send despite the user cancelling", and when the user cancelled it answered that nothing would be sent. `--parallel-tool-calls client` gives the gate before 3.11.0 ([setup §6](../SETUP.md#6-tool-argument-gate-optional)).

## 3.9.0

**3.9.0** (2026-11-03, engine `1db3edbe`, upstream 1.2.1, image `glm53-tf3:3.9.0`). The engine is upstream 1.2.1 itself, with no commit of this line's, and the serving defaults are set by TP size ([serving defaults](../README.md#serving-defaults)). Launches of the release image started by its own `serve.sh` and `cluster.sh`, with no `CHECKPOINT` or `CONTEXT` in the rank files and every container on the efficiency cores: four at each TP size, the launch of every check, a second launch, one with `PARALLEL=` empty and one of requests at once. Every launch that ran them gave 3.3.0's XSFP4 decode-check hashes and `bench --kinds edit` reply; the NLL was 3.3.0's, and every passphrase of the 199,307, 499,254 and 1,035,295-token prompts was found. Nothing stopped them.

| 3.9.0 | TP=2 | TP=3 |
|---|---|---|
| Start (s): the launch of every check / a second launch | 107 / 53 | 93 / 46 |
| Decode check count / prose / code (tok/s) | 49.50 / 34.34 / 45.50 | 65.67 / 44.69 / 58.20 |
| MTP acceptance length, same tasks | 3.276 / 1.796 / 2.971 | 3.413 / 2.024 / 3.078 |
| `bench --kinds decode` (tok/s, median) | 53.78 | 68.52 |
| `bench --kinds edit` (tok/s, median) | 83.28 | 107.57 |
| Prefill of 38,960 tokens (tok/s, median of three) | 1,422.2 | 1,673.8 |
| 199,307-token prompt (s) | 145.7 | 122.5 |
| 499,254 and 1,035,295-token prompts, first token (s) | 392.8 / 917.4 | 327.6 / 758.4 |
| A prompt of about 93,000 tokens cut 3 s in: the next request answered after (s), against the uncut prompt's first token | 0.31 against 67.5 | 1.01 against 56.8 |
| A turn adding 500 / 3,000 tokens to a conversation of about 40,000, first token (s) | 1.22 / 3.00 | 1.01 / 2.50 |
| The same prompt of about 64K / 128K tokens sent again, whole reply (s) | 2.06 / 2.34 | 1.54 / 2.11 |
| The same prompt of about 400K tokens sent again, whole reply (s) | 2.17 | — |
| A short request 6 to 8 s into a 32K prompt, first token (s) | 1.20 | 1.38 |
| Three decodes of different prompts beside a 32K prompt, gap between tokens, median (ms) | 62 | 47 |
| Four distinct prompts at once: tok/s together, worst first token (s) | 55.63, 1.00 | 75.00, 0.79 |
| Eight distinct prompts at once: tok/s together, worst first token (s) | — | 94.23, 1.65 |
| Teacher-forced NLL, ja / en / code / math | 2.5494 / 2.9219 / 1.3104 / 0.6249 | 2.5369 / 2.9244 / 1.3098 / 0.6224 |
| tool-eval-bench 2.8.0 through the gate / without it | 95 / 93 | 92 / 91 |
| Japanese and Korean answers with a broken character, temperature 0 / sampled | 0 / 0 | 0 / 0 |
| Forty replies of up to 1,024 tokens after 6,000-token prompts (s, hottest zone of rank 0's host) | 1,240.8, 75.6 °C | 958.0, 83.6 °C |
| Hottest zone of a launch, by rank (°C) | 89.2 / 88.9 | 90.0 / 88.9 / 88.5 |
| Lowest `MemAvailable`, by rank (GiB) | 6 / 8 | 19 / 21 / 25 |

- **Against [3.8.0](measurements.md#380).** The same tokens. The speeds of decode, the edit reply and the prefill moved −0.2 to +0.8% at TP=2 and −1.7 to +4.9% at TP=3, and the long prompts took 3.8 to 8.5% less time at TP=2 and 4.8 to 22.9% less time at TP=3, the waits for heat left out. In the arms behind the defaults TP=3's decode gained from the draft confidence and the wire ([decisions](decisions.md#window-and-streams)). They did not measure prompts this long, so the fall at TP=3, larger the longer the prompt, is not put down to any one change. A start took 107 / 53 s at TP=2 and 93 / 46 s at TP=3 against 3.8.0's 376 / 323 and 316 / 270, on upstream's faster load.
- **The load lines.** Rank 0's load lines read a 90.86 GiB model and 2,052 pages of 512 rows (12.77 GiB) at TP=2, and 63.60 GiB and 4,098 pages (25.51 GiB) at TP=3, the engine's own sequence and every stream on those pages and the prompt cache over them. `[serve.sh]`'s line gave the settings of `config/tp*.env` in every launch. With `PARALLEL=` empty the engine took eight streams at TP=2 and eight at TP=3 and gave the count hash. Every `kv pool idle` line of rank 0 balanced: nothing promised, and the free pages and the prompt cache's together made the pool.
- **Requests at once.** At one stream and four, and eight at TP=3, 20 replies at TP=2 and 52 at TP=3 equalled the same request alone ([requests at once](validation.md#requests-at-once)). The rows from the warm turn to the eight prompts come from the launch of requests at once ([method](benchmarks.md#requests-at-once)) and have no earlier release's to compare with.
- **Heat.** No prompt waited for heat at TP=3 (3.8.0: the 1,035,295-token prompt, 30 s in 15 pauses); at TP=2 no prompt waited. No zone reached the thermal watch's stop.
- **Tools.** Through the [tool-argument gate](../SETUP.md#6-tool-argument-gate-optional), this repository's relay, the scenarios left partial or failed are 3.8.0's. Without it the engine scored 93 at TP=2 and 91 at TP=3 with the Safety Gate passed; the one more scenario failed at both sizes is TC-43, a `web_search` call with an empty `query`, which through the gate becomes a refusal to call it without one.
- **Known behaviours of XSFP4.** They are [3.3.0's](measurements.md#330): at TP=3 the stop string's request runs to its limit, and the plain request of the prompt-score and structured-output checks has its own hash.

## 3.8.0

**3.8.0** (2026-10-26, engine `84e0d560`, upstream 1.1.5, image `glm53-tf3:3.8.0`). The engine is upstream 1.1.5 itself, with no commit of this line's, and at TP=3 the KV cache is on pages. Launches of the release image started by its own `serve.sh` and `cluster.sh`, with no `CHECKPOINT` or `CONTEXT` in the rank files but where a launch names one, and every container on the efficiency cores: six at TP=2 and five at TP=3, each size's launch of every check, a second launch, one with `PARALLEL=` empty and one each on NVIDIA's NVFP4 and FP4-Local for the comparison with BF16 ([checkpoints](../README.md#checkpoints)), and at TP=2 the 245,760-token window with `PARALLEL=` empty. Every launch that ran them gave 3.3.0's XSFP4 decode-check hashes and `bench --kinds edit` reply in 190 rounds; the NLL was 3.3.0's, and every passphrase of the 199,307, 499,254 and 1,035,295-token prompts was found. Nothing stopped them.

| 3.8.0 | TP=2 | TP=3 |
|---|---|---|
| Start (s): the launch of every check / a second launch | 376 / 323 | 316 / 270 |
| Decode check count / prose / code (tok/s) | 48.99 / 34.11 / 45.05 | 63.94 / 44.98 / 54.94 |
| MTP acceptance length, same tasks | 3.276 / 1.796 / 2.971 | 3.362 / 1.947 / 2.823 |
| `bench --kinds decode` (tok/s, median) | 53.89 | 65.33 |
| `bench --kinds edit` (tok/s, median) | 82.60 | 105.07 |
| Prefill of 38,960 tokens (tok/s, median of three) | 1,417.5 | 1,703.5 |
| 199,307-token prompt (s) | 151.5 | 128.7 |
| 499,254 and 1,035,295-token prompts, first token (s) | 429.2 / — | 376.3 / 1,013.6 |
| A prompt of about 93,000 tokens cut 3 s in: the next request answered after (s), against the uncut prompt's first token | 0.32 against 68.5 | 0.94 against 57.1 |
| Teacher-forced NLL, ja / en / code / math | 2.5494 / 2.9219 / 1.3104 / 0.6249 | 2.5369 / 2.9244 / 1.3098 / 0.6224 |
| tool-eval-bench 2.8.0 through the gate / without it | 95 / 93 | 92 / 91 |
| Japanese and Korean answers with a broken character, temperature 0 / sampled | 0 / 0 | 0 / 0 |
| Forty replies of up to 1,024 tokens after 6,000-token prompts (s, hottest zone of rank 0's host) | 1,248.8, 75.9 °C | 989.8, 86.0 °C |
| Hottest zone of a launch, by rank (°C) | 87.9 / 88.9 | 92.4 / 89.9 / 87.9 |
| Lowest `MemAvailable`, by rank (GiB) | 11 / 12 | 21 / 23 / 28 |

- **Against [3.6.0](#360).** The same tokens. Decode, the edit reply and the prefill are 0.5 to 0.7% faster at TP=2 and within 0.9% of 3.6.0's at TP=3, and the long prompts took 0.9 to 1.2% less time at TP=2 and within 1.3% of 3.6.0's time at TP=3 (the 1,035,295-token prompt 984 s without its waits for heat, against 994 s). Rank 0's load line at TP=2 read 3.6.0's model size (96.97 GiB at the 524,288-token window) and a 5.5 GiB prompt cache; at TP=3, below.
- **KV pages at TP=3.** Rank 0's load line gives the engine's own sequence and the streams 2,049 pages of 512 rows (12.76 GiB), enough for one stream at the 1,048,576-token window, and a 63.60 GiB model, 12.76 GiB under 3.6.0's 76.36: the model figure no longer holds the engine's own sequence. With `PARALLEL=` empty the engine took eight streams on the same pages and gave the count hash. After every launch each of rank 0's `kv pool idle` lines had every page free.
- **Heat.** At TP=3 only the 1,035,295-token prompt waited for heat, 30 s in 15 pauses of 2 s (3.6.0: 10 s in 5); at TP=2 no prompt waited. No zone reached the thermal watch's stop.
- **Tools.** Through the [tool-argument gate](../SETUP.md#6-tool-argument-gate-optional), this repository's relay, the scores and the scenarios left partial or failed are 3.6.0's, though from 3.8.0 the engine passes the invocation's `clear_thinking` to the chat template (upstream's `c767bd766`), which leaves out the reasoning of the turns before the latest user message. Without it the engine scored 93 at TP=2 and 91 at TP=3 with the Safety Gate passed; the one more scenario failed at both sizes is TC-43, a `web_search` call with an empty `query`, which through the gate becomes a refusal to call it without one.
- **Known behaviours of XSFP4.** They are [3.3.0's](#330): at TP=3 the stop string's request runs to its limit, and the plain request of the prompt-score and structured-output checks has its own hash.

## 3.6.0

**3.6.0** (2026-10-24, engine `21778b05`, upstream 1.1.3 with pull request #1050, image `glm53-tf3:3.6.0`). The engine moves onto upstream 1.1.3, and 3.x serves XSFP4 alone. Launches of the release image started by its own `serve.sh` and `cluster.sh`, with no `CHECKPOINT` or `CONTEXT` in the rank files and every container on the efficiency cores: three at TP=2, one of them with `PARALLEL=` empty, and two at TP=3, then one more at each size for tool-eval-bench without the gate (at TP=3 with the prefill again: the first launch's overlapped writing the image out on rank 2's host). Every launch that ran them gave 3.3.0's XSFP4 decode-check hashes and `bench --kinds edit` reply in 190 rounds; the NLL and the reply to the 199,307-token prompt were 3.3.0's, and every passphrase of the 499,254 and 1,035,295-token prompts was found. With `PARALLEL=` empty the engine took one stream at TP=2's 524,288-token window and gave the count hash. Nothing stopped them.

| 3.6.0 | TP=2 | TP=3 |
|---|---|---|
| Start (s): the launch of every check / a second launch | 377 / 334 | 330 / 283 |
| Decode check count / prose / code (tok/s) | 48.83 / 33.74 / 44.86 | 64.28 / 45.24 / 55.33 |
| MTP acceptance length, same tasks | 3.276 / 1.796 / 2.971 | 3.362 / 1.947 / 2.823 |
| `bench --kinds decode` (tok/s, median) | 53.53 | 65.65 |
| `bench --kinds edit` (tok/s, median) | 82.19 | 104.12 |
| Prefill of 38,960 tokens (tok/s, median of three) | 1,409.4 | 1,694.3 |
| 199,307-token prompt (s) | 152.8 | 130.4 |
| 499,254 and 1,035,295-token prompts, first token (s) | 434.6 / — | 380.5 / 1,004.1 |
| A prompt of about 93,000 tokens cut 3 s in: the next request answered after (s), against the uncut prompt's first token | 0.36 against 69.0 | 0.98 against 58.2 |
| Teacher-forced NLL, ja / en / code / math | 2.5494 / 2.9219 / 1.3104 / 0.6249 | 2.5369 / 2.9244 / 1.3098 / 0.6224 |
| tool-eval-bench 2.8.0 through the gate / without it | 95 / 93 | 92 / 91 |
| Forty replies of up to 1,024 tokens after 6,000-token prompts (s, hottest zone of rank 0's host) | 1,255.9, 75.1 °C | 985.5, 83.3 °C |
| Hottest zone of a launch, by rank (°C) | 86.4 / 88.9 | 92.4 / 89.4 / 87.0 |
| Lowest `MemAvailable`, by rank (GiB) | 12 / 13 | 21 / 22 / 27 |

- **Against 3.3.0.** The same tokens. The speeds are 0.4 to 1.2% lower at TP=2 and 0.7 to 2.2% lower at TP=3, where the long prompts took about 2% longer (the 1,035,295-token prompt 994 s without its waits for heat, against 974 s); TP=3's prefill is that of a launch of its own, as the first launch's 1,669.2 tok/s overlapped writing the image out on rank 2's host. Rank 0's load line read the same model size (96.97 GiB at TP=2's 524,288-token window, 76.36 GiB at TP=3) and, at TP=2, a 4.6 GiB prompt cache (5.5 GiB with `PARALLEL=` empty).
- **Heat.** At TP=3 only the 1,035,295-token prompt waited for heat, 10 s in 5 pauses of 2 s (3.3.0: 42 s in 21); at TP=2 no prompt waited. No zone reached the thermal watch's stop.
- **Tools.** Through the [tool-argument gate](../SETUP.md#6-tool-argument-gate-optional), this repository's relay, the scores and the scenarios left partial or failed are 3.5.3's image's with tool-eval-bench 2.8.0. Without it the engine scored 93 at TP=2 and 91 at TP=3 with the Safety Gate passed; the one more scenario failed at both sizes is TC-43, a `web_search` call with an empty `query`, which through the gate becomes a refusal to call it without one.
- **Known behaviours of XSFP4** are 3.3.0's, below: at TP=3 the stop string's request runs to its limit, and the plain request of the prompt-score and structured-output checks has its own hash.

## 3.5.0

**3.5.0** (2026-10-23, engine `d2d95b11` as in 3.3.0 and 3.4.0, image `glm53-tf3:3.5.0`). TP=2's default window becomes 524,288 tokens. The image differs from 3.4.0's in `serve.sh` alone and its engine binary is 3.4.0's byte for byte (the build reused the layer), so TP=3 was not launched again. At TP=2, the release image started by its own `serve.sh` and `cluster.sh` with no `CHECKPOINT` or `CONTEXT` in the rank files, every container on the efficiency cores: XSFP4's decode check gave 3.3.0's hashes, `bench --kinds edit` its reply in 190 rounds (80.7 to 81.0 tok/s, against 82.8 to 83.0 in 3.4.0's launch; an A/B on the same image afterwards, two launches at each of 245,760 and 524,288 tokens, gave medians of 82.4 to 82.8 tok/s at both windows) and the NLL its values; the 199,307-token prompt gave 3.3.0's reply in 151.7 s, and the 499,254-token prompt found its three passphrases with the first token after 431.5 s. No prompt waited for heat (the hottest zone 87.3 °C on rank 0's host and 89.0 °C on rank 1's), and the lowest `MemAvailable` was 12 GiB on both ranks. Rank 0's load line read a 96.97 GiB model, the first stream's window included, one stream of 6.71 GiB and a 5.5 GiB prompt cache (5.2 GiB in a second launch with `PARALLEL=` empty, where the engine took one stream and gave the count hash). NVIDIA's NVFP4 at the same window read 100.90 GiB and a 1.0 GiB prompt cache, and gave its count hash. Nothing stopped them.

## 3.4.0

**3.4.0** (2026-10-23, engine `d2d95b11` as in 3.3.0, image `glm53-tf3:3.4.0`). XSFP4 becomes the default; the engine and the serving path are 3.3.0's. 3.4.0 re-ran only the checks in this paragraph; for the rest, 3.3.0's XSFP4 figures below are its reference. The image's inputs differ from 3.3.0's only in `serve.sh`'s default checkpoint (XSFP4 at `59c49ac9`, whose files are `dbcb7b65`'s but the model card) and the notices; the engine, built again from the same commit, is another binary byte for byte and gave 3.3.0's answers. The release image, started by its own `serve.sh` and `cluster.sh` with no `CHECKPOINT` in the rank files, every container on the efficiency cores, once at each TP size: the decode check gave 3.3.0's XSFP4 hashes, `bench --kinds edit` its reply and the NLL its values at TP=2 and TP=3, and rank 0's load line read the same model size. Nothing stopped them.

## 3.3.0

**3.3.0** (2026-10-23, engine `d2d95b11`, upstream 1.1.2 with pull requests #1050 and #1179, image `glm53-tf3:3.3.0`). Launches started by the release's own `serve.sh` (the vision tower loaded, its default) and `cluster.sh`, every container on the efficiency cores, `TF_GLM_MM` unset at both TP sizes: three at TP=2, one of them with `PARALLEL=` empty, and two at TP=3, on each checkpoint. XSFP4's ran the release image and read the revision with plain block scales; the published revision gave the same decode-check hashes, edit reply, NLL and rank 0's model size (the load line) in one more launch at each TP size. NVIDIA's NVFP4's ran the image one engine commit before it (`aa12d8df`, without #1179's patch, which lets an index name a shard in a folder), and in one more launch at each TP size the release image gave NVIDIA's NVFP4 the same decode-check hashes, edit reply and NLL. Nothing stopped them.

| 3.3.0 | NVIDIA TP=2 | NVIDIA TP=3 | XSFP4 TP=2 | XSFP4 TP=3 |
|---|---|---|---|---|
| Start (s): the launch of every check / a second launch | 366 / 301 | 260 / 246 | 377 / 334 | 318 / 258 |
| Decode check count / prose / code (tok/s) | 38.98 / 28.13 / 33.89 | 67.12 / 34.01 / 46.37 | 49.03 / 34.15 / 45.27 | 64.78 / 45.64 / 55.71 |
| MTP acceptance length, same tasks | 3.066 / 1.882 / 2.621 | 4.645 / 1.858 / 2.954 | 3.276 / 1.796 / 2.971 | 3.362 / 1.947 / 2.823 |
| `bench --kinds decode` (tok/s, median) | 44.00 | 56.03 | 54.15 | 66.23 |
| `bench --kinds edit` (tok/s, median) | 71.33 | 90.99 | 82.76 | 106.43 |
| Prefill of 38,960 tokens (tok/s, median of three) | 1,411.2 | 1,559.7 | 1,415.1 | 1,717.3 |
| 199,307-token prompt (s) | 155.0 | 140.3 | 151.9 | 127.9 |
| 499,254 and 1,035,295-token prompts, first token (s) | — | 399.5 / 1,064.9 | — | 373.0 / 1,015.7 |
| A prompt of about 93,000 tokens cut 3 s in: the next request answered after (s), against the uncut prompt's first token | 0.36 against 68.8 | 1.29 against 62.8 | 0.32 against 68.6 | 0.91 against 56.7 |
| Teacher-forced NLL, ja / en / code / math | 2.5412 / 2.9293 / 1.3145 / 0.6261 | 2.5285 / 2.9129 / 1.3158 / 0.6262 | 2.5494 / 2.9219 / 1.3104 / 0.6249 | 2.5369 / 2.9244 / 1.3098 / 0.6224 |
| tool-eval-bench through the gate | 92 | 95 | 93 | 93 |
| Forty replies of up to 1,024 tokens after 6,000-token prompts (s, hottest zone) | 1,505, 75.2 °C | 1,233, 85.1 °C | 1,250, 76.5 °C | 981, 85.8 °C |
| Hottest zone of a launch, by rank (°C) | 82.6 / 84.1 | 93.0 / 90.0 / 86.0 | 84.1 / 86.3 | 92.7 / 89.7 / 84.7 |
| Lowest `MemAvailable`, by rank (GiB) | 11 / 13 | 18 / 20 / 26 | 11 / 13 | 21 / 22 / 28 |

- **Against 3.2.0.** At TP=2 NVIDIA's NVFP4's text path is 3.2.0's: 3.1.0's decode-check hashes, edit reply in 190 rounds and NLL, text by text, and the launch with `PARALLEL=` empty the same count hash. Decode, prefill and the edit reply moved by at most 0.7%, and rank 0 keeps a 5.2 GiB prompt cache (4.7). At TP=3 the BF16 linears run on upstream's tiled kernels, which upstream 1.1.2 opened to a TP=3 rank (issue #1067), in place of 3.2.0's glue kernels: the decode-check hashes and the NLL are new ([validation](validation.md#decode-check)); the edit reply is 3.2.0's in 190 rounds, 1.3% faster (90.99 tok/s against 89.83), and the prefill 2.7% faster (1,559.7 against 1,518.2).
- **Images.** Drafted equalled serial on a picture in every launch of every check.
- **XSFP4.** Its decode-check hashes, edit reply and NLL are its own reference values ([validation](validation.md#xsfp4)); a second launch gave the same hashes and edit reply at each TP size. Its speeds belong to its own text (see [checkpoints](../README.md#checkpoints)).
- **Known behaviours of XSFP4.** At TP=3 the stop string's request of [validation](validation.md#stopping-a-reply) (the numbers 1 to 1,000 at temperature 0, stopped at `\n300\n`) falls into a loop before 300 and runs to its 4,000-token limit, as on upstream 1.1.1; it stops at 300 at TP=2, and on NVIDIA's NVFP4 at both sizes. At TP=3 XSFP4's 8-token greedy reply to "The capital of France is" ends "Paris is spelled" where NVIDIA's NVFP4's ends "Paris is pronounced", so the plain request of the prompt-score and structured-output checks has its own hash there ([validation](validation.md#xsfp4)).
- **A number written twice.** Generated token by token, a count like the stop string's sometimes writes one number twice, at a place that moves with the checkpoint, the TP size, the build and where generation starts. NVIDIA's NVFP4 does it too, at TP=2 and TP=3: generated from the start at TP=2 it writes 152 twice, past the 150 numbers the 3.3.0 checks read, and upstream 1.1.1's own binary gives the same tokens. The places belong to the checkpoint, not to this engine: computed in fp32 from the same weights, NVIDIA's NVFP4 itself picks 152 again there, and vLLM on the same checkpoint leaves the count at the same places about as often. Which start leaves where changes with the arithmetic (the TP size, the build, the engine): generation (one token at a time) and prompts (many tokens at once) run on different kernels, and in this MoE model small differences grow each time two experts close in score swap places, so neither side always keeps the count. No single wrong value has been found; the measurements are in [TensorFold #1214](https://github.com/ashhart/TensorFold/issues/1214). After 157 NVIDIA's NVFP4, FP4-Local and XSFP4 all write a space and 157 again, and the prefill picks that space too; MTP drafts change nothing.
- **Heat.** With no ceiling, a prompt waits only while the hottest zone is above 92 °C, until 88 °C. Only the 1,035,295-token prompts waited, at TP=3: on NVIDIA's NVFP4, in the afternoon, 38 s in 19 pauses of 2 s, its first token after 1,064.9 s (1,026.9 s without the waits, against 3.2.0's 1,022.9 s), and on XSFP4, at night, 42 s in 21 pauses. No zone reached the thermal watch's stop.

## 3.2.0

**3.2.0** (2026-10-20, engine `1a8f1efd`, upstream 1.1.1, image `glm53-tf3:3.2.0`). Five launches on NVIDIA's NVFP4 with the release image, started by its own `serve.sh` (the vision tower loaded, its default) and this release's `cluster.sh`: three at TP=2, one of them with `PARALLEL=` empty, and two at TP=3, every container on the efficiency cores, `TF_GLM_MM=0` at TP=3; nothing stopped them.

| 3.2.0 | TP=2 | TP=3 |
|---|---|---|
| Start (s, two launches) | 301 / 301 | 246 / 258 |
| Decode check count / prose / code (tok/s) | 38.73 / 27.82 / 33.73 | 51.78 / 33.03 / 44.31 |
| MTP acceptance length, same tasks | 3.066 / 1.882 / 2.621 | 3.368 / 1.787 / 2.839 |
| `bench --kinds decode` (tok/s, median) | 43.75 | 55.19 |
| `bench --kinds edit` (tok/s, median) | 70.85 | 89.83 |
| Prefill of 38,960 tokens (tok/s, median of three) | 1,408.1 | 1,518.2 |
| 199,307-token prompt (s) | 154.4 | 140.5 |
| 499,254 and 1,035,295-token prompts, first token (s) | — | 398.7 / 1,056.9 |
| A prompt of about 93,000 tokens cut 3 s in: the next request answered after (s), against the uncut prompt's first token | 0.42 against 68.8 | 1.53 against 62.6 |
| Teacher-forced NLL, ja / en / code / math | 2.5412 / 2.9293 / 1.3145 / 0.6261 | 2.5246 / 2.9206 / 1.3147 / 0.6241 |
| tool-eval-bench through the gate | 92 | 93 |
| Forty replies of up to 1,024 tokens after 6,000-token prompts (s, hottest zone) | 1,548, 75.6 °C | 1,317, 82.5 °C |
| Hottest zone of a launch, by rank (°C) | 81.7 / 84.2 | 92.5 / 89.2 / 86.7 |
| Lowest `MemAvailable`, by rank (GiB) | 13 / 12 | 22 / 24 / 29 |

- **Against 3.1.0.** The text path is 3.1.0's: with the tower loaded both TP sizes gave 3.1.0's decode-check hashes, edit reply in 190 rounds and NLL, text by text, and tool-eval-bench's scores, and the TP=2 launch with `PARALLEL=` empty (two streams) the same count hash. Decode, prefill and the edit reply moved by at most 0.7%. The tower takes 1.27 GiB on rank 0 at both TP sizes, and the lowest `MemAvailable` at TP=2 fell from 15 GiB to 12.
- **Images and videos.** Drafted equalled serial on a picture at both TP sizes in the acceptance; the image and video checks of [validation](validation.md#image-and-video-input) passed in shorter launches the same day, at TP=2 and TP=3.
- **Heat.** The TP=3 launch ran in the afternoon: the 1,035,295-token prompt waited 34 s for heat in 17 pauses of 2 s, 10 while rank 0's hottest zone read 92.1 to 92.5 °C and 7 when it read 91.3 to 91.9 °C and the look-ahead (`TF_HEAT_CEILING`) put the next chunk past 93 °C, and its first token came 34 s later than 3.1.0's, run at night. No other request waited, and no zone reached the thermal watch's stop. The cut prompt at TP=3 let the next request answer in 1.53 s (3.1.0: 0.25 s; 3.0.0: 1.49 s), within the check's bound of half the uncut prompt's first token.

## 3.1.0

**3.1.0** (2026-10-20, engine `1a8f1efd`, upstream 1.1.1, image `glm53-tf3:3.1.0`). Five launches on NVIDIA's NVFP4 with the engine built from `1a8f1efd`, started the way this release's `serve.sh` and `cluster.sh` start it: three at TP=2, one of them with `PARALLEL=` empty, and two at TP=3, every container on the efficiency cores and `serve.sh`'s defaults, `TF_GLM_MM=0` at TP=3; nothing stopped them. Two more at TP=2 on every core recorded the heat. The release image, started by its own `serve.sh` and this release's `cluster.sh`, gave the same decode-check hashes and edit reply in one launch at each TP size.

| 3.1.0 | TP=2 | TP=3 |
|---|---|---|
| Start (s, two launches) | 301 / 301 | 540 / 247 |
| Decode check count / prose / code (tok/s) | 38.85 / 27.72 / 33.84 | 51.59 / 32.43 / 44.14 |
| MTP acceptance length, same tasks | 3.066 / 1.882 / 2.621 | 3.368 / 1.787 / 2.839 |
| `bench --kinds decode` (tok/s, median) | 43.80 | 55.05 |
| `bench --kinds edit` (tok/s, median) | 71.26 | 89.53 |
| Prefill of 38,960 tokens (tok/s, median of three) | 1,415.7 | 1,507.9 |
| 199,307-token prompt (s) | 153.4 | 140.4 |
| 499,254 and 1,035,295-token prompts, first token (s) | — | 398.1 / 1,022.7 |
| A prompt of about 93,000 tokens cut 3 s in: the next request answered after (s), against the uncut prompt's first token | 0.39 against 68.4 | 0.25 against 62.8 |
| Teacher-forced NLL, ja / en / code / math | 2.5412 / 2.9293 / 1.3145 / 0.6261 | 2.5246 / 2.9206 / 1.3147 / 0.6241 |
| tool-eval-bench through the gate | 92 | 93 |
| Forty replies of up to 1,024 tokens after 6,000-token prompts (s, hottest zone) | 1,536, 74.9 °C | 1,315, 79.8 °C |
| Hottest zone of a launch, by rank (°C) | 81.8 / 83.6 | 90.8 / 89.3 / 85.5 |
| Lowest `MemAvailable`, by rank (GiB) | 15 / 15 | 23 / 11 / 26 |

- **Repeatable.** The two launches at each TP size gave the same decode-check hashes and edit reply, and the TP=2 launch with `PARALLEL=` empty, which took two streams, the same count hash. TP=3 gave 3.0.0's decode-check hashes, edit reply and NLL on the glue kernels; TP=2's are new on the tiled kernels ([validation](validation.md)).
- **Against 3.0.0.** 3.1.0's TP=2 ran on a second pair of the same systems, so its comparison with 3.0.0's TP=2 mixes the engine with the hosts; TP=3 ran on the same three. The same reply of `bench --kinds edit` in 190 rounds instead of 363, so 57% faster at TP=2 and 48% at TP=3; decode 4.3% faster at TP=2 and 1.0% slower at TP=3; prefill 1.2% slower at TP=2 and 3.6% faster at TP=3. At TP=3 the start's load line holds less (model 78.03 GiB and one stream 12.88 GiB, against 84.01 and 18.86), yet the lowest `MemAvailable` was lower; rank 1's 11 GiB was one 2-s reading during tool-eval-bench, with 24 GiB before and after it.
- **Heat.** No request waited for heat, no zone read 92 °C on the efficiency cores, and the GPUs did not slow for heat, the 1M-token prompt included. On every core at TP=2 the forty replies finished in 1,535 s with rank 0's host at 93.0 °C (74.9 °C on the efficiency cores), and two requests at once (`PARALLEL=2`, a 131,072-token window) at 88.5 °C; neither stopped.

## 3.0.0

**3.0.0** (2026-10-18, engine `3d3d61d5`, image `glm53-tf3:3.0.0`). Five launches in one window on NVIDIA's NVFP4, two at each TP size and one at TP=2 with `PARALLEL=` empty, every container on the efficiency cores and `serve.sh`'s defaults; nothing stopped them. The window ran the image `glm53-tf3:3x-bc82bc4`; the release image adds the engine's notices to it with the same binaries (`/usr/share/doc/tf3/ENGINE`), and gave the same count hash and edit reply in a TP=2 launch.

| 3.0.0 | TP=2 | TP=3 |
|---|---|---|
| Start (s, two launches) | 281 / 268 | 235 / 235 |
| Decode check count / prose / code (tok/s) | 38.68 / 26.25 / 32.91 | 47.87 / 33.17 / 44.59 |
| MTP acceptance length, same tasks | 3.34 / 1.879 / 2.747 | 3.048 / 1.787 / 2.839 |
| `bench --kinds decode` (tok/s, median) | 42.01 | 55.61 |
| `bench --kinds edit` (tok/s, median) | 45.40 | 60.69 |
| Prefill of 38,960 tokens (tok/s, median of three) | 1,433.5 | 1,454.9 |
| 199,307-token prompt (s) | 152.7 | 150.2 |
| 499,254 and 1,035,295-token prompts, first token (s) | — | 425.4 / 1,082.9 |
| A prompt of about 93,000 tokens cut 3 s in: the next request answered after (s), against the uncut prompt's first token | 0.32 against 67.8 | 1.49 against 66.6 |
| Teacher-forced NLL, ja / en / code / math | 2.5293 / 2.9109 / 1.3138 / 0.6272 | 2.5246 / 2.9206 / 1.3147 / 0.6241 |
| tool-eval-bench through the gate | 93 | 93 |
| Forty replies of up to 1,024 tokens after 6,000-token prompts (s, hottest zone) | 1,599, 82.6 °C | 1,245, 79.7 °C |
| Hottest zone of a launch, by rank (°C) | 89.0 / 83.0 | 89.0 / 88.8 / 83.3 |
| Lowest `MemAvailable`, by rank (GiB) | 16 / 16 | 30 / 30 / 36 |

- **Repeatable.** The two launches at each TP size gave the same decode-check hashes, and the launch with `PARALLEL=` empty the same count hash (the engine chose one stream at TP=2); drafted equalled serial, and `bench --kinds edit` gave the same reply at both TP sizes ([validation](validation.md)).
- **Heat.** No request waited for heat, no zone read 92 °C and the GPUs did not slow for heat, the 1M-token prompt included. With the containers on every core the same image's earlier window stopped when rank 0's CPU zone reached 96.1 °C during tool-eval-bench, and the forty replies stopped at the seventh at 94.7 °C. Against every core at TP=2, decode was 1.0% slower, prefill 3.2% and the 200K-token prompt 2.7% ([why the efficiency cores](../README.md#serving-defaults)).
- **Against 2.x (information).** The tokens are the native engine's own; NLL differs from 2.x's reference values by at most 0.021 per domain. 2.9.2's `bench --kinds decode` gave 42.96 and 57.25 tok/s at TP=2 and TP=3.
