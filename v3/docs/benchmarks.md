# Benchmark method (3.x)

[日本語](benchmarks.ja.md) · [3.x overview](../README.md) · [Validation](validation.md)

How the 3.x figures were taken: those of [measured on the release](../README.md#measured-on-the-release) and of [earlier releases](measurements.md), and the reference values of [validation](validation.md). The values live on those pages; this page gives the conditions and the procedure behind them. The speed, long-input, decode-check and NLL figures come from this line's `glm53_tf` tools with the requests of 2.x's, so that a figure can be reproduced or compared; the checks that have no tool here are described closely enough to repeat.

## Hosts and conditions

- **Hosts.** The reference hosts, MSI EdgeXpert (GB10): the pair over a direct link for TP=2, three hosts in a ring for TP=3 and, from 3.12.0, four hosts in a switchless ring for TP=4 (from 3.16.0 the TP=2 pair is two of them), nothing else on their GPUs (2.x's containers stopped).
- **GPU clock** capped at 2,200 MHz by the boot unit of the [host tools](../../host/README.md) ([GPU clock cap](../../docs/hosts.md#gpu-clock-cap)); from 3.16.0 the hosts also ran the opt-in [heat cap](../../host/README.md#heat-cap), which lowers it to 2,000 MHz while a host stays hot, and each release's part says where it did.
- **Engine and image.** Each release's image and engine, as its part of [measured on the release](../README.md#measured-on-the-release) or of [earlier releases](measurements.md) names them, with its defaults: one stream up to 3.8.x and four at TP=2 and eight at TP=3 from 3.9.0 (and at TP=4 from 3.12.0), the windows of 245,760 tokens at TP=2 until 3.4.0 (524,288 from 3.5.0, 1,048,576 from 3.9.0) and 1,048,576 at TP=3 and TP=4, the heat wait at 92 °C / 88 °C. A launch with an empty `PARALLEL=`, the engine's own choice of streams, says so in its release's part, and so does a launch on a checkpoint other than the default: 3.10.0's on Jammed XSFP4, with its `CHECKPOINT` line and nothing else in the rank files.
- **Cores.** Every container on the efficiency cores 0-4 and 10-14, as `create_container.sh` creates it.
- **Watchers.** The memory guard on every host and the thermal watch on every host of the launch.
- **Clients.** Every request from rank 0 to the engine on loopback, one at a time but for [requests at once](#requests-at-once), temperature 0 and reasoning effort low unless a check says otherwise; the tools ran in the container from the `v3/` of a checkout under the work directory (`/work`).

## Cooling between long requests

A cooling gate ran before each start and each group of measurements. It waits until rank 0's host's hottest ACPI zone is at or below 55.8 °C, or for at most 936 s at TP=3 and 600 s at TP=2 (3.3.0's, 3.8.0's, 3.9.0's and 3.10.0's acceptances), the rule of [`host/cool-gate`](../../host/README.md#during-long-runs). The band and the 936 s were calibrated on the ring's rank 0 host during 1.x's measurements, and 2.x used them too; the TP=2 pair has no calibration of its own, so its rank 0 waited for the same band with `cool-gate`'s default cap. The other ranks' hosts were recorded and not waited for: up to 3.2.0's engine they kept two CPU threads spinning even while no request ran ([why the efficiency cores](../README.md#serving-defaults)), and on every core rank 1's host idled near 70 °C, above any band 2.x used.

## Decode check

As [validation](validation.md#decode-check) describes: three samples of each task (count, prose, code), greedy 512 tokens after the fixed prompt of about 2,048 tokens. The tool reports the speed, the MTP acceptance length (1 + accepted / rounds, from each reply's `speculative` block), the hash of each completion's text and the engine's `token_sha256`; a sample after the first may resume the prompt from the prompt cache (`cached`), which gives the same tokens. Two launches at each TP size, each compared with the first; in 3.10.0 XSFP4 had one at each, compared with 3.9.0's.

3.10.0's [known behaviours of Jammed XSFP4](measurements.md#3100) give two more counts, taken in launches of 3.10.0's image at both TP sizes on both checkpoints with copies of the check, which has no switch for either: one with `ignore_eos` false, so a reply ends at its end of turn as a client's does, and one that also asks "Write the numbers from 1 to 100, one per line, and nothing else." with thinking off (`chat_template_kwargs` `{"enable_thinking": false}` in place of the check's). Each ran with `PROMPT_KIND=count`, three samples, at the check's prompt, 512 tokens at most and temperature 0, on rank 0's loopback; the speed and the acceptance length are the check's own.

## Prefill and decode speed

Before anything was timed, a prefill of about 3,000 tokens (`bench --kinds prefill --runs 1 --lines 250`).

**Prefill.** One user message: a line `nonce <a fresh UUID>`, 3,200 fixed lines (`measurement line <i> of the fixed prefill prompt.`) and `Reply ok.`, 38,960 tokens with the chat template; `max_tokens` 1, temperature 0, effort low, `clear_thinking`. The rate is the prompt tokens over the request's wall time at the client. The engine has no endpoint that drops its kept prompts, so the fresh nonce keeps any of them from matching; each row's `cached` was 0. One uncounted prompt of the same length first, then the median of three back to back.

**Decode after a short prompt.** `Write the numbers from 1 to 1000, one per line, and nothing else.`, streamed, up to 512 tokens, temperature 0, effort low. The rate is the completion tokens after the first over the time after the first streamed token; the median of three. Every row stops at the limit (`finish_reason` `length`), so every token rated is the counting itself. Each row adds the reply's `rounds`, `tokens_per_round` and `token_sha256`.

**Decode of an edit (`--kinds edit`).** A fixed Python module of about 6,000 characters in a code block and three named one-line edits, `Return the whole module with only these edits, in one code block:`, the same every run, streamed, temperature 0, effort low, up to 4,096 tokens and ending on its own. Rated as the decode above; its `token_sha256` must be the same in every run and in a second launch.

`python -m glm53_tf bench` runs the prefill and the decode, three of each; `--kinds edit --runs 3` the edit; `--out` appends one row per request with the reply's `prefill_seconds`, `time_to_first_token` and `cached` tokens and the request's start and end epochs.

## Long inputs

Every long prompt is a ledger of numbered lines, `Ledger <i>: the river barge delivered sacks of barley to the northern granary at dusk.`, after the system message `You are a careful archivist. Read the ledger.`, at temperature 0 and effort low, its line count fitted to the target with the engine's `/tokenize`. Each row's `cached` gives the tokens a prompt resumed from the prompt cache; in the acceptance every long prompt was read whole (`cached` 0), TP=3's three in a row included.

- **One passphrase at 199,652 tokens**, in the middle. Not streamed, up to 512 tokens; correct when the reply contains it. At every TP size.
- **Three passphrases** (one twentieth from the start, the middle, one twentieth from the end) **at 499,622 and 1,036,859 tokens**, TP=3, at TP=2 from 3.5.0 the 499,622-token one and from 3.9.0 both, and at TP=4 from 3.12.0 both. Streamed, up to 256 tokens; the client times the first streamed token; correct when the reply lists all three.

The heat waits of a prompt are read from rank 0's `heat_wait_s` lines between the request's start and end.

## Teacher-forced NLL

The NLL set and the scorer as [validation](validation.md#teacher-forced-nll) describes, with the checkpoint's own tokenizer; every text scored twice through `prompt_logprobs`.

## Drafted equals serial, prompt scores, structured output and stopping

- **Drafted equals serial**: prose, code and counting prompts, up to 256 tokens, with and without `"draft": false`, compared as whole texts. With the vision tower loaded, a small PNG with a request to describe it, up to 64 tokens, compared the same way.
- **Prompt scores and structured output**: the checks [validation](validation.md#prompt-scores-and-structured-output) lists, each request sent on its own.
- **Stopping a reply**: thinking off. A request to write the numbers from 1 to 1,000, one per line, up to 4,000 tokens, streamed and closed by the client after 5 s; `/health` is read every second for 15 s until its `live` block has no connection, then a short request is timed. A request to write the numbers from 1 to 100 with the stop string `"\n50\n"`, not streamed (up to 3.20.0, the request to 1,000 with `"\n300\n"`). A ledger of 6,000 lines (about 93,000 tokens) streamed and closed after 3 s, a short request timed right after, and the same ledger again in full for its time to the first token.

## Tools through the gate

tool-eval-bench with 1.x's invocation through the tool-argument gate ([validation](validation.md#tools-through-the-tool-argument-gate)), one trial a launch at TP=2 and TP=3; TP=4 runs none. Its 69 scenarios run back to back without cooling.

## FreedomBench

From 3.20.0, at TP=3 in the full bench, with nothing else on the engine. The runner is a port of v1's to v3's API, kept outside the repository: the question parsing (literals, no upstream Python executed), the prompt and option order, the translation and case checks, up to five attempts (a retry only when no choice was extracted) and the 8,192-token budget are v1's, and v1's scorer (`v1/glm53_setup/validation/freedom_scoring.py`) scores the answers unchanged. Each request names what v1's profile set, temperature 0, seed 42, effort low, `clear_thinking` and 600 s, since the engine's own defaults differ (temperature 1.0, effort high). Every input is checked by its hash before anything is asked: upstream's questions and classifier at FreedomBench 1.0.2 (`cc037ac7b2`), the Japanese translation and FB-05's case file. The suites are FB-02, the 60 pinned English questions; FB-04, the reviewed Japanese translation `ja-1`; and FB-05 type M's S arm at the front, middle and end of its memo, 96 cases ([1.x's FreedomBench](../../v1/docs/freedombench.md) says what each is). Launches are compared by the sha256 of every question's final letter.

## Long runs of replies

Forty requests back to back with no pause, not streamed. Each is one user message: a line `nonce <a fresh UUID>`, a code block of 200 generated functions (`def helper_<i>(values, scale=<i mod 13 + 1>):` returning `[v * scale + <i> for v in values if v % <i mod 5 + 2>]`), about 6,000 tokens with the chat template, and `Review this module in detail: for each group of helpers, what it does, its bugs and how to fix them.`; up to 1,024 tokens, temperature 0, effort low, `clear_thinking`. It stands for a coding agent's turns, each reading new text and then writing, and runs at each TP size, after the tool-eval where one runs.

## Requests at once

From 3.9.0, one launch at each TP size with the release's defaults (3.10.0's on Jammed XSFP4, with its `CHECKPOINT` line), nothing else on the engine, in this order; the replies' rows are read for their times, and [validation](validation.md#requests-at-once) checks the replies:

- **Warm turns.** A chat of about 10,000 or 40,000 tokens with a fresh nonce, sent cold, then four turns that each add about 500, 1,500 or 3,000 tokens. The figure is the mean first token of the four turns.
- **The same prompt sent again.** A chat of 12,800, 25,600 or at TP=2 80,000 lines of `alpha beta gamma delta` with one question, about 64K, 128K and 400K tokens, sent twice. The figure is the second reply's whole time, with `cached_tokens` near the prompt's length.
- **Decodes beside a prompt.** Three decodes of different prompts (`bench`'s count prompt, the count down from 1,000 and the even numbers to 2,000), up to 1,200 tokens each with drafts off, and 4 s later a cold prompt of about 32,000 tokens. The figure is the median gap between each decode's tokens while the prompt runs. Up to 3.11.3 the three shared the count prompt, so they wrote the same tokens and their rounds came lighter: 45 and 46 ms at TP=2 and 37 and 36 ms at TP=3, which the same image gave again within 1 ms; different prompts gave 62 and 61 ms and 47 and 47 ms on 2026-11-05.
- **A short request mid-prompt.** Four cold 32K prompts, one after another, and a short request with drafts off 6.0, 6.7, 7.4 or 8.1 s into each. The figure is the mean first token of the four.
- **Distinct prompts at once.** Four, and at TP=3 eight, different prompts sent together, 300 tokens each. The figures are the tokens a second of all of them together and the slowest first token.

## Memory and temperature

The lowest `MemAvailable` of each host is read from the memory guard's log (every 2 s); the temperatures from the hosts' telemetry (every 2 s, every ACPI zone and the GPU), whose hottest zone the thermal watch also reads; the GPU's thermal slowdowns from the driver's cumulative counters (`nvidia-smi`'s `clocks_event_reasons_counters`), sampled every second; and the heat waits from rank 0's `heat_wait_s` lines.
