# ベンチマークの方法（3.x）

[English](benchmarks.md) · [3.x系の概要](../README.ja.md) · [検証](validation.ja.md)

3.x系の値をどう取ったか：[リリースでの測定値](../README.ja.md#リリースでの測定値)と[前の版](measurements.ja.md)の値と、[検証](validation.ja.md)の基準値です。値はそれらの頁にあり、この頁はその条件と手順を書きます。速さ・長い入力・decode検査・NLLの値は、この系列の `glm53_tf` の道具で2.x系と同じ要求を使って取ったので、値を再現したり比べたりできます。ここに道具の無い検査は、繰り返せるだけ詳しく書きます。

## ホストと条件

- **ホスト。** 参照機のMSI EdgeXpert（GB10）。TP=2は直結の対、TP=3はリングの3台、3.12.0からのTP=4はswitchの無いリングの4台（3.16.0からはTP=2の対がそのうちの2台）で、GPUには他に何も載せていません（2.x系のcontainerは停止）。
- **GPUクロック**は[ホストのツール](../../host/README.ja.md)の起動時のunitで2,200 MHzを上限にしました（[GPUクロックの上限](../../docs/hosts.ja.md#gpuクロックの上限)）。3.16.0からは任意の[熱の上限](../../host/README.ja.md#熱で下げる上限)も動かし、ホストが熱い間は2,000 MHzに下げます。どこで下げたかは各版の測定値が書きます。
- **エンジンとimage。** 各版の[リリースでの測定値](../README.ja.md#リリースでの測定値)か[前の版](measurements.ja.md)の項が名指すimageとエンジンを、その既定で：3.8.xまでは1本のstream、3.9.0からはTP=2で4本・TP=3で8本（3.12.0からのTP=4も8本）、TP=2で3.4.0までは245,760 token（3.5.0から524,288、3.9.0から1,048,576）・TP=3とTP=4で1,048,576 tokenの窓、92 °C／88 °Cの熱の待ち。空の `PARALLEL=`（エンジン自身によるstreamの選択）で走らせた起動は、その版の項にそう書いています。既定でないcheckpointの起動も同じで、3.10.0のJammed XSFP4の起動は、rankのファイルにその `CHECKPOINT` の1行だけを足しました。
- **core。** 全containerを効率coreの0-4と10-14に。`create_container.sh` が作るとおりです。
- **見張り。** メモリの見張りを全ホストで、熱の見張りを起動の全ホストで動かしました。
- **クライアント。** 要求は[同時の要求](#同時の要求)を除いてすべてrank 0からloopbackのエンジンへ一つずつ、検査が別に言わない限りtemperature 0、推論のeffortはlowです。道具はcontainerの中で、作業directory（`/work`）の下のcheckoutの `v3/` から動かしました。

## 長い要求の合間の冷却

各起動と測定のまとまりの前ごとに冷却gateを回しました。rank 0のホストのACPIの最も熱いzoneが55.8 °C以下になるか、上限の時間（3.3.0・3.8.0・3.9.0・3.10.0の受け入れではTP=3で936秒、TP=2で600秒）がたつまで待ちます。[`host/cool-gate`](../../host/README.ja.md#長い運転の間)の規則です。55.8 °Cと936秒は1.x系の測定のときにリングのrank 0のホストで較正し、2.x系も使った値で、TP=2の対は自分の較正を持たないので、そのrank 0が同じ帯と `cool-gate` の既定の上限で待ちました。他のrankのホストは記録し、待ちませんでした：3.2.0までのエンジンは、要求の無い間も2本のCPUのthreadを空回りさせ続け（[効率coreにする理由](../README.ja.md#配信の既定)）、全coreではrank 1のホストは約70 °Cで待機し、2.x系が使ったどの帯よりも上でした。

## decode検査

[検証](validation.ja.md#decode検査)のとおりです：各タスク（count、prose、code）を3回、約2,048 tokenの固定promptの後にgreedyで512 token。道具は速さ、MTPの受理長（各応答の `speculative` blockから1＋accepted／rounds）、各completionの文章のhashとエンジンの `token_sha256` を出します。最初の後のサンプルはprompt cacheからpromptを再開することがあり（`cached`）、同じtokenを出します。各TPで2回起動し、それぞれを1回目と比べます。3.10.0のXSFP4は各TPで1回で、3.9.0のものと比べました。

3.10.0の[Jammed XSFP4の既知の振る舞い](measurements.ja.md#3100)にある残り2つのcountは、3.10.0のimageの起動で、両TP・両checkpointについて、検査の写しで取りました（検査にはどちらの切り替えもありません）。1つは `ignore_eos` をfalseにしたもので、応答はclientのものと同じく手番の終わりで終わります。もう1つはさらに、countのタスクを「Write the numbers from 1 to 100, one per line, and nothing else.」にし、思考をなしにしたもの（検査のものの代わりに `chat_template_kwargs` `{"enable_thinking": false}`）です。どちらも `PROMPT_KIND=count`、各3回、検査のprompt、最大512 token、temperature 0で、rank 0のloopbackに送りました。速さと受理長は検査そのものの出力です。

## prefillとdecodeの速さ

時間を測る前に、約3,000 tokenのprefillを1回（`bench --kinds prefill --runs 1 --lines 250`）。

**prefill。** 一つのuser message：`nonce <新しいUUID>` の1行、固定の3,200行（`measurement line <i> of the fixed prefill prompt.`）、`Reply ok.`。chat templateを含めて38,960 tokenです。`max_tokens` 1、temperature 0、effort low、`clear_thinking`。速さは、promptのtoken数をクライアントでの要求の経過時間で割ったものです。エンジンには保持promptを消すendpointが無いので、先頭の新しいnonceでどれとも一致しないようにしました。どの行も `cached` は0でした。同じ長さの数えないpromptを1本流した後、続けて流した3本の中央値です。

**短いpromptの後のdecode。** `Write the numbers from 1 to 1000, one per line, and nothing else.` をstreamで、最大512 token、temperature 0、effort low。速さは、最初の後のcompletionのtoken数を、最初にstreamで届いたtokenの後の時間で割ったもので、3回の中央値です。どの行も上限で止まる（`finish_reason` `length`）ので、測るtokenはどれも数えている文そのものです。各行には応答の `rounds`・`tokens_per_round`・`token_sha256` が足されます。

**編集のdecode（`--kinds edit`）。** 約6,000文字の決まったPythonのmoduleをcode blockに入れたものと、名前を挙げた1行の編集3つで、`Return the whole module with only these edits, in one code block:` と頼みます。毎回同じで、streamで、temperature 0、effort low、最大4,096 tokenで、返事は自分で終わります。速さは上のdecodeと同じ取り方です。その `token_sha256` はどの回でも、2回目の起動でも同じでなければなりません。

`python -m glm53_tf bench` がprefillとdecodeをそれぞれ3回ずつ、`--kinds edit --runs 3` が編集を走らせます。`--out` は要求ごとに1行を足し、行には応答の `prefill_seconds`・`time_to_first_token`・`cached` のtoken数と、要求の開始と終了のepochが入ります。

## 長い入力

長いpromptはどれも番号付きの行の台帳で（`Ledger <i>: the river barge delivered sacks of barley to the northern granary at dusk.`）、system messageは `You are a careful archivist. Read the ledger.`、temperature 0、effort lowで、行数はエンジンの `/tokenize` で目標に合わせます。各行の `cached` は、promptがprompt cacheから再開したtoken数を示します。受け入れでは、TP=3で3本続けたものも含め、どの長いpromptも全体を読みました（`cached` 0）。

- **199,652 tokenに合言葉一つ**、真ん中に。streamなし、最大512 token。応答に合言葉があれば正答です。どのTPでも。
- **499,622 tokenと1,036,859 tokenに合言葉三つ**（先頭から20分の1、真ん中、末尾から20分の1）、TP=3。TP=2では3.5.0から499,622 tokenのもの、3.9.0から両方、TP=4では3.12.0から両方。streamで最大256 token、最初にstreamで届いたtokenまでをクライアントが測ります。応答が三つとも挙げれば正答です。

promptの熱の待ちは、要求の開始と終了の間のrank 0の `heat_wait_s` の行から読みます。

## teacher-forced NLL

NLL採点セットと採点は[検証](validation.ja.md#teacher-forced-nll)のとおりで、checkpoint自身のtokenizerを使い、各本文を `prompt_logprobs` で2回採点します。

## draftとserialの一致、promptのscore、構造化出力と停止

- **draftした応答とserialの一致**：prose、code、countのpromptで最大256 token、`"draft": false` の有りと無しを、文章全体で比べます。visionのtowerを読み込んだ起動では、小さなPNGを説明させる要求（最大64 token）も同じように比べます。
- **promptのscoreと構造化出力**：[検証](validation.ja.md#promptのscoreと構造化出力)が挙げる検査を、要求を一つずつ送って。
- **応答を止める**：思考を切って。1から1,000までの数を1行ずつ書かせる要求を、最大4,000 token、streamで送り、5秒後にクライアントが閉じます。`live` blockに接続が無くなるまで15秒の間、毎秒 `/health` を読み、その後短い要求の時間を測ります。1から100までの数を書かせる要求にstop文字列 `"\n50\n"` を付けて、streamなしで（3.20.0までは1,000までの要求に `"\n300\n"`）。6,000行（約93,000 token）の台帳をstreamで送って3秒後に閉じ、直後に短い要求の時間を測り、同じ台帳をもう一度全部流して最初のtokenまでの時間を測ります。

## ゲート越しのtool

1.x系と同じ呼び方のtool-eval-benchをtool引数ゲート越しに（[検証](validation.ja.md#tool引数ゲート越しのtool)）、TP=2とTP=3で起動ごとに1回。TP=4では回しません。69のシナリオは冷却なしで続けて走ります。

## FreedomBench

3.20.0から、TP=3のフルベンチで、エンジンに他のものを載せずに回します。runnerはv1のものをv3のAPIに移したもので、リポジトリの外に置きます：問の読み方（literalとして読み、上流のPythonは走らせない）、promptと選択肢の並び、訳とcaseの照らし、5回までの試み（選択肢が取れない時だけやり直す）、8,192 tokenの予算はv1のままで、答えはv1の採点（`v1/glm53_setup/validation/freedom_scoring.py`）がそのまま採点します。要求はv1のprofileが置いた値（温度0、seed 42、effort low、`clear_thinking`、600秒）を名指します。エンジン自身の既定（温度1.0、effort high）が違うからです。入力は、何かを問う前にどれもhashで照らします：FreedomBench 1.0.2（`cc037ac7b2`）の上流の設問と分類器、日本語訳、FB-05のcaseのファイルです。suiteは、FB-02（固定した英語の60問）、FB-04（確認済みの日本語訳 `ja-1`）、FB-05の型MのS腕（メモの前・中・後ろ、96件）です（それぞれが何かは[1.x系のFreedomBench](../../v1/docs/freedombench.ja.md)）。起動どうしは、各問の最後の答えの文字を並べたsha256で比べます。

## 返答の長い連続

40の要求を間を置かずに続けて、streamなしで。どれも一つのuser messageで：`nonce <新しいUUID>` の1行、生成した200の関数（`def helper_<i>(values, scale=<i mod 13 + 1>):` で `[v * scale + <i> for v in values if v % <i mod 5 + 2>]` を返す）のcode block（chat templateを含めて約6,000 token）、`Review this module in detail: for each group of helpers, what it does, its bugs and how to fix them.`。最大1,024 token、temperature 0、effort low、`clear_thinking`。coding agentのturn、つまり毎回新しい文章を読んでから書くことを表すもので、各TPで、tool-evalを回すTPではその後に走らせます。

## 同時の要求

3.9.0から、各TPでリリースの既定の起動（3.10.0はJammed XSFP4で、その `CHECKPOINT` の1行つき）を1回、他に何も回さず、次の順で測ります。返答の行は時間だけを読み、返答そのものは[検証](validation.ja.md#同時の要求)が確かめます：

- **warm turn。** 新しいnonceの約10,000か40,000 tokenのchatをcoldで送り、その後の4 turnで約500・1,500・3,000 tokenずつ足します。値は4 turnの最初のtokenの平均です。
- **同じpromptの再送。** `alpha beta gamma delta` を12,800行・25,600行、TP=2では80,000行も並べて問いを1つ付けたchat（約64K・128K・400K token）を2回送ります。値は2回目の返答の全体の時間で、`cached_tokens` はpromptの長さの近くです。
- **promptの横のdecode。** 別々のpromptの3本のdecode（`bench` の数え上げのprompt、1,000からの数え下げ、2,000までの偶数）をdraftなしで最大1,200 tokenずつ回し、その4秒後に約32,000 tokenのcoldのpromptを送ります。値は、promptが走る間の各decodeのtokenの間隔の中央値です。3.11.3までは3本が同じ数え上げのpromptで、同じtokenを書くのでroundが軽く出ていました：TP=2で45・46 ms、TP=3で37・36 msで、同じimageで測り直すと1 ms以内で同じでした。別々のpromptでは2026-11-05に62・61 msと47・47 msでした。
- **promptの途中の短い要求。** coldの32K tokenのpromptを順に4本送り、それぞれの6.0・6.7・7.4・8.1秒のどれかの後にdraftなしの短い要求を送ります。値は4本の最初のtokenの平均です。
- **別々のpromptを同時に。** 違うpromptを4本、TP=3では8本も一緒に、それぞれ300 token送ります。値は全部を合わせた1秒あたりのtokenと、最も遅い最初のtokenです。

## メモリと温度

各ホストの `MemAvailable` の最低値はメモリの見張りのlog（2秒ごと）から、温度はホストの記録（2秒ごと、全てのACPIのzoneとGPU。熱の見張りもその最も熱いzoneを読みます）から、GPUの熱によるslowdownはドライバーの累積のcounter（`nvidia-smi` の `clocks_event_reasons_counters`）を毎秒取って、熱の待ちはrank 0の `heat_wait_s` の行から読みます。
