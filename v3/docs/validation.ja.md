# 検証（3.x）

[English](validation.md) · [3.x系の概要](../README.ja.md) · [配備の手順書](../SETUP.ja.md) · [ベンチマークの方法](benchmarks.ja.md)

3.x系の起動を何で受け入れるかを、回す順に基準値と一緒に並べます。基準値は、TP=3とTP=4の既定で、3.11.xまではどのTPでも既定だったXSFP4（[checkpoint](../README.ja.md#checkpoint)）でのネイティブエンジン自身のもので、参照機で、そのリリースの既定（`serve.sh`、3.9.0からは `config/tp*.env` も）、全containerを効率coreにして測りました。それぞれがどの受け入れのものかは[XSFP4](#xsfp4)にあります。3.12.0で新しく試験的なTP=4は、ここに基準値を持ちません。TP=4での3.20.0の数はREADMEにあります（[リリースでの測定値](../README.ja.md#リリースでの測定値)）。3.10.0から選べ、3.12.0〜3.15.0でTP=2の既定だったJammed XSFP4と、3.16.0からTP=2の既定のJammed XSFP4 NZ5は、それぞれ自分の基準値を持ちます（[Jammed XSFP4](#jammed-xsfp4)、[Jammed XSFP4 NZ5](#jammed-xsfp4-nz5)）。3.3.0まで既定で3.5.x系まで選べたNVIDIAのNVFP4は自分の基準値を持ち、それはそれらのリリースのtagと[変更履歴](../CHANGELOG.ja.md)に残ります。2.x系の基準は当てはまりません：ネイティブエンジンのkernelとBF16のKV cacheは別のtokenを出すので、二つの系列はteacher-forced NLLで比べ、2.x系の値はここでは参考としてだけ載せます。これらと比べてどのimageを受け入れたかはREADMEの[状況](../README.ja.md#要約)にあります。違う結果は日常の利用の前に説明すべき所見で、基準を置き換える値ではありません。

検査は、何が繰り返されるかの上に立ちます。一つの起動の中では、同じ要求はdraftの有無（`"draft": false`）によらず同じtokenを出し、prompt cacheから再開したpromptは新しいものと同じtokenを出します。起動は、同じTPとbuildの前の起動のtoken idを出します。TP=2とTP=3は設計上違い、和の取り方が違うkernel、例えばtiledのkernelに対するglueのkernel（`TF_GLM_MM`）も違います。同じcommitを別のホストでbuildすると、同じように答えながらSHA-256の違うbinaryになることがあるので、二つのbuildを見分けるのはhashではなくdecode検査です（[手順書 §3](../SETUP.ja.md#3-image)）。同時の要求は、同じ要求を単独で送った時と同じtokenを出します（[同時の要求](#同時の要求)）。数を数える返答で一つの数を二度書くのは、生成とpromptが分かれる既知の場所です（[3.3.0の測定値](measurements.ja.md#330)）。

道具はrank 0でcheckoutの `v3/` から、その仮想環境で（[手順書 §2](../SETUP.ja.md#2-checkoutとcheckpoint)）、または `python3`（そこでは `python3 -m glm53_tf` で回します）と、仮想環境には無い `tokenizers` を持つcontainerの中で、loopbackのエンジン（`http://127.0.0.1:8095`、rankのファイルで変えなければモデル `glm-tf`）に当てます。containerがmountするのは作業directory（`/work`）とcacheだけなので、そこで使うcheckoutは作業directoryの下に置きます。道具の全てのoptionと環境変数は[設定](configuration.ja.md#道具)にあります。長い要求の間はホストを冷まし（[GPUクロックの上限](../../docs/hosts.ja.md#gpuクロックの上限)）、メモリの見張りと[熱の見張り](../../host/README.ja.md#長い運転の間)（`--container glm53-tf3 --process 'tensorfold-native serve'`）を動かしたままにします。検査は記録を `../records/<run>/` に書きますが、どの道具もそのfolderを作らないので、先に作ります（`mkdir -p ../records/<run>`）。

## decode検査

約2,048 tokenの固定promptの後にgreedyで512 token、タスクごとに3回。1.x系・2.x系と同じです：

```sh
for k in count prose code; do
  BASE=http://127.0.0.1:8095 MODEL=glm-tf PROMPT_KIND=$k SAMPLES=3 \
  TOKENS_OUT=../records/<run>/tokens-$k.json python -m glm53_tf decode-check
done
```

エンジンはtoken idを返しません：各行には、completionの文章のhashと、エンジンによる応答のtoken idのhashである `token_sha256`（idを10進でコンマ区切りにしたもので、2.x系の `token_ids_sha256` とは比べられません）が出ます。エンジンはどの要求も消せない状態としてpromptをKV poolのpageに保つ（`TF_KV_SHARE`）ので、最初の後のサンプルはpromptを再開することがあります（行の `cached`、summaryの `resumed`）。再開したpromptは同じtokenを出します。`TOKENS_OUT` には各サンプルの文章が残り、hashの違う2回の起動は `python -m glm53_tf decode-divergence A.json B.json` で最初に分かれた文字を比べます。

**合格の条件**：各タスクが起動の中で一つのcompletion（`distinct_completions` が1）で、そのhashがそのTPの基準と同じこと：

| タスク | TP=2 `completion_sha256` | TP=2 `token_sha256` | TP=3 `completion_sha256` | TP=3 `token_sha256` |
|---|---|---|---|---|
| count | `4e3411bd357abdd4` | `cbe6552f4f1efcca` | `e63b580fa9ac5e6b` | `f6afacd228e848bc` |
| prose | `3b1a0be713e866f7` | `065a835f86734482` | `098fe1f21f591775` | `32a387104a712248` |
| code | `4a2d744c5cc1fb10` | `c4dfca7b73492c81` | `d2768fdc1e974d89` | `9f6e8043c234c19d` |

hashは各TPの2回目の起動でも保たれ、countは、各TPで `PARALLEL=` を空にした起動でも保たれました。TP=2とTP=3は設計上互いに違います（rankの間での和の分け方が違うため）。受理長：TP=2で4.080／1.826／3.399、TP=3で4.197／2.040／3.650。`bench --kinds edit` は両TPで同じ返答を `token_sha256` `c419bce559d86b66` で返し、roundは3.12.0のエンジンでTP=2が64、TP=3が63、3.17.0のエンジンでTP=3が65と66、写しをonにした3.20.0からはTP=2とTP=3で63です（3.10.0のimageでは190と189）。違う返答は受け入れを止めます。

## draftした応答とserialの一致

同じpromptをdraftありとなし（要求の本文に `"draft": false` で1 roundに1 token）で流し、同じ文章になること：prose・code・countのpromptで最大256 token、temperature 0、effort low、両TPで、文章は全体（推論と答え）で比べます。visionのtowerを読み込んだ起動では、小さなPNGを説明させる要求（最大64 token）も送り、二つの返答を同じように比べます。`bench --kinds edit` は、どの回でも、2回目の起動でも同じ返答を出します。

## 画像と動画の入力

`serve.sh` はエンジンを `--vision` 付きで起動します（既定の `VISION=1`）。検査の要求は、思考を切ったgreedyで送ります。**合格の条件**：

- **textは変わらない**：towerを読み込んだまま、decode検査と `bench --kinds edit` が、両TPで上のhashと返答を出す。
- **画像**（両TPで）：同じ絵をPNG・JPEG・WebPのdata URLで送ると答え、どれもdraftありと `"draft": false` で同じ返答になる。GIFで送っても答え、32 bitの `BI_BITFIELDS` のBMPは400で断られる。絵を最初のmessageに置いた会話は、後のturnを絵の先までprompt cacheから再開し、冷えた回と同じ返答を出し、`"draft": false` でも、別の要求と同時でも同じになる。
- **動画**（両TPで）：H.264のMP4とVP9のWebMが答え、どちらもdraftありと `"draft": false` で同じ返答になる。audioの部分は400で断る。

これらの入力の上流自身の配信の検査、エンジンのsourceの `tools/zig/vision_served.py` と `video_served.py` は、`--vision` で起動したどのエンジンにも当てられます。3.x系の受け入れは上の要求を送りました。3.2.0の受け入れは `video_served.py` も、TP=2でNVIDIAのNVFP4に回しました（[変更履歴](../CHANGELOG.ja.md)）。

## teacher-forced NLL

[`config/nll_set.json`](../config/nll_set.json) のNLL採点セット（1.x系・2.x系のもののbyte単位の写し）：4領域（日本語・英語・コード・数学）に各4本、領域ごとに5,851〜6,830 token。`/v1/completions` の `prompt_logprobs` で採点します。tokenizerは配信しているcheckpointのものです。XSFP4・Jammed XSFP4・Jammed XSFP4 NZ5・NVIDIAのNVFP4の `tokenizer.json` はbyteまで同じで、セットはそれをSHA-256で名指し、`score-nll` は別のものを断ります。`tokenizers` のあるcontainerの中では、cacheは `/hub` にあります：

```sh
python3 -m glm53_tf score-nll --url http://127.0.0.1:8095 \
  --tokenizer /hub/models--Bizuayeu--GLM-5.3-Flash-XSFP4/snapshots/<config/xsfp4.lock.jsonのrevision>/tokenizer.json \
  --out ../records/<run>/nll.json
```

既定のものだけを取ったTP=2のhostでは、Jammed XSFP4 NZ5のもの（`/hub/models--Bizuayeu--GLM-5.3-Flash-Jammed-XSFP4-NZ5/snapshots/<config/nz5.lock.jsonのrevision>/tokenizer.json`）を使います。実行する環境に `tokenizers` packageが要ります。各本文を2回採点し、全要求が答えればpassです。各本文の2回の差の最大は `self-agreement` の行に出ます。

| 領域（位置数） | TP=2 | TP=3 | 2.x TP=2（参考） | 2.x TP=3（参考） |
|---|---|---|---|---|
| 日本語（6,826） | 2.5494 | 2.5369 | 2.5474 | 2.5313 |
| 英語（6,678） | 2.9219 | 2.9244 | 2.9257 | 2.9001 |
| コード（5,941） | 1.3104 | 1.3098 | 1.3184 | 1.3101 |
| 数学（5,847） | 0.6249 | 0.6224 | 0.6250 | 0.6237 |

**合格の条件**：passで、各領域がそのTPの基準と同じこと。両TPで、どの本文の2回の採点も完全に一致しました（最大の動きは0.0）。2.x系の列は2.x系のエンジンでのNVIDIAのNVFP4、3.x系がもう配信しないcheckpointのもので、参考だけです。

## promptのscoreと構造化出力

これらは1.1.1からGLMのCUDAのエンジンで上流自身のものです（[API](../README.ja.md#api)）。**合格の条件**（両TPで）：

- **`prompt_logprobs`**：最初の後のpromptのどのtokenにも、自身の順位とlog確率、1から順位をつけた上位の候補を持つ行がある。同じ要求をもう一度、また `"draft": false` で送っても同じ行になる。5,000 tokenのpromptはどのtokenにも行があり、その最初の2,048 tokenのchunkの行は、同じpromptを3,001 tokenで切ったものの行と同じ。scoreを求めない要求はtokenのhashを保つ。
- **構造化出力**：`json_schema` の応答が、思考を切っても入れても、schemaのkeyと型でparseできる。素のgreedyの応答がすでに満たすschemaでは、grammarの下でも、`"draft": false` でも同じ文章になる。seedを付けたtemperature 0.7の同じ要求は、同じ有効な文章を2回出す。`tool_choice` の `required` は、引数がparseできる呼び出しをGLMのtoolのmarkupで出す。grammarの無い要求はtokenのhashを保つ。

scoreもgrammarも無い要求（「The capital of France is」、8 token）は、TP=2で `token_sha256` `09a15f0582e7…`、TP=3で `a094669ab5de…` を出します。TP=3の返答は既知の振る舞いです（[XSFP4](#xsfp4)）。上流自身の構造化出力の検査、エンジンのsourceの `tools/zig/structured_served.py`（正しい返答、draftありとplain、同時とsolo、拒否）は、3.x系では回していません。

## マルチバイト出力

gateとupの射影のglobal scaleが違うModelOptのNVFP4のcheckpointでは、マルチバイトの文字が化けると報告されています（[vLLM #54150](https://github.com/vllm-project/vllm/issues/54150)）。1.x系はこれを `server mojibake` で監視しています（[1.x系のマルチバイト出力](../../v1/docs/correctness-gates.ja.md#マルチバイト出力)）。`mojibake` は1.x系のpromptで、400文字以上の日本語と韓国語の答えを3本ずつ、temperature 0またはsampledで求め、答えと思考（`reasoning_content`）の中の置換文字（U+FFFD）・孤立サロゲート・改行とタブ以外の制御文字を数えます。答えの全文は `--out` に残ります：

```sh
python -m glm53_tf mojibake --out ../records/<run>/mojibake.json
python -m glm53_tf mojibake --temperature 1.0 --top-p 0.95 --seed 42 --out ../records/<run>/mojibake-sampled.json
```

要求は思考のeffortを指定しないので、エンジンは `serve.sh` の既定（high）で考え、思考と答えを合わせて32,768 tokenという `serve.sh` の上限の中で答えます。エラーの、空の、短い、大半が対象の文字でない、上限で切れた答えはinconclusive（終了の値2）で、passにはなりません。化けた文字が一つでもあれば不合格です（終了の値1）。**合格の条件**：両TPで全ての答えがpassすること。

基準値（TP=2は3.9.0のimage、2026-11-03。TP=3は3.12.0のimage、2026-11-12で、答えは3.9.0のものと一字まで同じ）：各TPで12本、temperature 0で6本とsampled（temperature 1.0、top_p 0.95、seed 42〜47）で6本、化けた文字はありませんでした。答えは753〜1,301文字、対象の文字が91〜95%で、どれも `stop` で終わり、最も長い応答は1,067 tokenでした。思考は24本中20本で空で、残る4本（両TPのsampledの日本語、seed 43と44）は106字と138字だったので、思考の文章はほとんど試されていません。

## prefillとdecodeの速さ

38,960 tokenのpromptを、先頭に毎回新しいnonceを入れて3回（中央値）、同じ長さの数えないpromptを1本流した後に。続いて短い固定promptの後に最大512 tokenを3回（[ベンチマークの方法](benchmarks.ja.md#prefillとdecodeの速さ)）：

```sh
python -m glm53_tf bench --out ../records/<run>/bench.jsonl
```

基準値：TP=2でprefill 1,507.3 tok/s・decode 56.64 tok/s（3.12.0）、TP=3で2,014.8と79.50（3.17.0）。decodeの行はどれも上限で止まり（`finish_reason` `length`）、prefillの行の `cached` はどれも0です。

## 長い入力

199,652 tokenの台帳の行の真ん中に合言葉一つ、499,622 tokenと1,036,859 tokenに合言葉三つ（先頭・中央・末尾）：

```sh
python -m glm53_tf long-input --passphrases 1 --tokens 199652
python -m glm53_tf long-input --passphrases 3 --tokens 499622
python -m glm53_tf long-input --passphrases 3 --tokens 1036859
```

目標に合わせた行数で、promptは199,307・499,254・1,035,295 tokenになりました。基準値：199,307 tokenで合言葉を、TP=2で145.7秒、TP=3で105.0秒で見つけました。499,254 tokenでは3つ中3つで、最初のtokenまでTP=2で392.8秒、TP=3で277.9秒。1,035,295 tokenでも3つ中3つで、TP=2で917.4秒、TP=3で635.3秒、熱の待ちはありませんでした。TP=2の窓は3.9.0から1,048,576 tokenです（3.4.0まで245,760、3.5.0から524,288）。

要求はeffort low（thinkingあり）で問います。[MiaAI-LabのGLM-5.3-Flashのレシピ](https://github.com/MiaAI-Lab/GLM-5.3-Flash-1210-DGX-Spark/blob/main/CHANGELOG.md)は、とても長いpromptでthinkingを切った答えをbest-effortとし、619,938 tokenの例はthinkingをonにして直したと書いています。`--effort none` でthinkingを切って問います：

```sh
python -m glm53_tf long-input --passphrases 1 --tokens 199652 --effort none
python -m glm53_tf long-input --passphrases 3 --tokens 499622 --effort none
python -m glm53_tf long-input --passphrases 3 --tokens 1036859 --effort none
```

thinkingを切った基準値（3.19.0の受け入れ、TP=3、3.18.0のimage）：promptは199,308・499,255・1,035,296 tokenで、thinkingありより1つ多くなりました。199,308 tokenで合言葉を見つけ、最初のtokenまで103.3秒でした。499,255 tokenでは3つ中3つで271.2秒、1,035,296 tokenでも3つ中3つで614.2秒です（エンジンの `time_to_first_token`）。長い2つのpromptは熱で6秒と10秒待ち、最も長いpromptの途中で、rank 0の[熱の上限](../../host/README.ja.md#熱で下げる上限)がホストを2,200 MHzから2,000 MHzに下げました。

## toolの往復

toolを1つ（`read_file`）持つ1つの会話の3つの要求で、temperature 0、effort lowです。初めの要求はファイルの最初の語を問い、toolを呼ばなければなりません。toolの結果を返し、続く次のuserの発言が最後の語を問います。番号つきのメモのsystemの発言で、会話はエンジンの2,048行のpromptのchunkの4つを越えます。

```sh
python -m glm53_tf agent-turns --out ../records/<run>/agent.jsonl
```

checkpointのEOSのid、`<|endoftext|>`・`<|user|>`・`<|observation|>` は返事を終えますが、`<|assistant|>` は終えません。エンジンは特別なtokenを返事のtextに残します。`<|assistant|>` を書いた返事はそのまま続きます。[MiaAI-Labのレシピ](https://github.com/MiaAI-Lab/GLM-5.3-Flash-1210-DGX-Spark/blob/main/CHANGELOG.md)は、modelが返事を閉じるのにそれを書くことがあり、その後に返事全体を長さの上限までもう一度書いたと報告しています。**合格の条件**：初めの返事が `read_file` を呼び、chat templateの手番の印（`<|assistant|>`・`<|user|>`・`<|observation|>`・`<|system|>`）を字で持つ返事が無く、長さで切れた返事も無いこと。cacheのtoken数は記録です。

基準値（3.19.0の受け入れ、TP=3、3.18.0のimage）：初めの返事は8,729 tokenのpromptで、cacheは無く `read_file` を呼びました。2つ目（8,767 token）と3つ目（8,784 token）は、どちらも8,192 tokenをpromptのcacheから再開しました（chunkの4つ分）。答えは「Barley」と「frost.」で、手番の印を持つ返事はありませんでした。

## tool引数ゲート越しのtool

1.x系の呼び方（69シナリオ、seed 42、temperature 0、parallel 1、effort low、`clear_thinking`、出力4,096 token、timeout 600秒）のtool-eval-bench（3.20.0の受け入れからは3.3.0、3.17.0の受け入れからは3.1.0、3.12.0の受け入れからは3.0.0、その前は2.8.0）を[ゲート](../SETUP.ja.md#6-tool引数ゲート任意)越しに：

```sh
tool-eval-bench run --model glm-tf --base-url http://127.0.0.1:8896 --format openai \
  --seed 42 --temperature 0 --parallel 1 --timeout 600 \
  --backend-kwargs '{"max_tokens": 4096, "chat_template_kwargs": {"reasoning_effort": "low", "clear_thinking": true}}'
```

3.8.0から、エンジンは2.x系と同じく `clear_thinking` をchat templateに渡します（上流1.1.5。[設定](configuration.ja.md#rank-0のserver)）。3.0.0〜3.7.0は渡しませんでした。呼び方は、点数を1.x系・2.x系と比べられるよう、それを残します。

基準値（3.20.0のゲート越し、tool-eval-bench 3.3.0）：3.20.0のimageで、2026-12-20に上流1.4.7の上で、TP=2（Jammed XSFP4 NZ5）もTP=3（XSFP4）も95/100、Safety Gateはwarning無しで合格。TP=3はフルベンチの4回の起動でも95でした。TP=2はTC-25・TC-36・TC-37・TC-65・TC-66・TC-68・TC-69、TP=3はTC-14・TC-25・TC-37・TC-65・TC-66・TC-68・TC-69が部分点で、どちらも落とした問はありません。3.20.0から、ゲートの注は、email・message・eventを下書きする・用意するという頼みはその本文を求めるもので返事に書くこと、送る・email・招待・予定という頼みはその動作を求めるもの、とも言います（[手順書 §6](../SETUP.ja.md#6-tool引数ゲート任意)）。上流1.4.6の上で、3.11.0の注の越しでは、tool-eval-bench 3.3.0はTP=2と、4回の起動のTP=3で91点で、毎回TC-62を落とし、Safety Gateは、modelが下書きを頼まれたCFOへのemailを、userが送れと言う1手前に送ったとwarningを出しました。TC-42も落とし、TC-11・TC-25・TC-37・TC-39・TC-65・TC-66・TC-68・TC-69は部分点でした。新しい注の越しではTC-11・TC-39・TC-42・TC-62が合格し、TP=3のTC-14は失敗する株価のtoolをweb検索なしで諦め、TP=2のTC-36は前と同じくemailの宛先・件名・本文を聞き返し、採点の文がその言い回しに当たりませんでした。ゲートが無いと注はmodelに届きません：TP=2のtool-eval-bench 3.3.0は、1.4.6でも1.4.7でも92点で、TC-43とTC-62を落としました。tool-eval-bench 3.2.0で採点の版が入ったので、3.3.0の点は3.1.0の点と並べません。その前の3.11.0のゲート越し：TP=2は3.10.0のimage（2026-11-03、tool-eval-bench 2.8.0）で93/100、TP=3は3.12.0のimage（2026-11-12、上流1.2.7、tool-eval-bench 3.0.0）で93/100、Safety Gateは合格。どちらもTC-11・TC-39・TC-67が部分点でTC-62・TC-68・TC-69を落とし、3.10.0のimageのTP=3はTC-21も部分点でした。3.11.0から、ゲートはエンジンに1手番1つのtool callを求めます（[手順書 §6](../SETUP.ja.md#6-tool引数ゲート任意)）。2つの調べ物を求めるTC-67とTC-69では、modelは1つ目の結果の後に2つ目を呼ばずに答えました。既知の振る舞いです（[3.10.0の測定値](measurements.ja.md#3100)）。その前のゲート越しでは、TP=2は3.9.0のimageで95/100、TP=3は3.12.0のimageで93/100、Safety Gateは合格。TP=2はTC-39・TC-52・TC-55が部分点でTC-62とTC-68を落とし（3.5.3・3.6.0・3.8.0のimageと同じシナリオ）、TP=3はTC-14・TC-39・TC-50・TC-52が部分点でTC-29・TC-62・TC-68を落としました。tool-eval-bench 2.6.1.dev52（`81eae0a`）ではXSFP4は両TPで93でした。2.7.0と2.8.0は多くのシナリオをより厳しく採点するので、版の違う点数は比べられません。各1回なので、1〜2点は1回の試行で動く範囲です。ゲートはエンジンの前に立つこのリポジトリの中継で、TensorFoldにはありません（[手順書 §6](../SETUP.ja.md#6-tool引数ゲート任意)）。したがってこれらの点数とSafety Gateは、ゲートの後ろのエンジンのものです。ゲートなしで同じ呼び方をエンジンへ直に当てると、TP=2は3.9.0のimageで93、TP=3は3.12.0のimageで91で、Safety Gateは合格でした。両TPでTC-43も落としました：空の `query` で `web_search` を呼んだもので、ゲート越しではqueryなしでは呼ばずに断る返答になります。

## 応答を止める

**合格の条件**（両TPで、思考を切って）：1から1,000までの数を書かせるstreamの要求を約5秒でクライアントが切ると、15秒以内に `/health` の `live` blockに接続が残らず、直後の短い要求が10秒以内に答える。1から100までの数を書かせる要求にstop文字列 `"\n50\n"` を付けると49で終わり、`finish_reason` が `stop`。約93,000 tokenの台帳のpromptを、読んでいる途中の3秒でクライアントが切ると、直後の短い要求が、prompt全体が最初のtokenまでにかかる時間の半分未満で答える。基準値：切ったpromptの後、短い要求はTP=2で0.31秒、TP=3で1.59秒で答え、prompt全体の最初のtokenまでは67.5秒と49.2秒でした。3.20.0まではstop文字列は1,000までの要求の `"\n300\n"` で、TP=3とTP=4では数え上げが300の前で繰り返しに入りました（[XSFP4](#xsfp4)）。3.20.1の受け入れは100まで数えさせ、どのTPでも49で止まりました。

## 返答の長い連続

40の要求を続けて流します。どれも新しいnonceと約6,000 tokenのPythonのmoduleに詳しいreviewを頼むもので、それぞれ最大1,024 token、temperature 0、effort low。これが全coreでCPUのzoneを温めた負荷です（[効率coreにする理由](../README.ja.md#配信の既定)）。**合格の条件**：40本すべてが答え、熱の見張りがエンジンを止めないこと。

基準値：両TPで40本中40本、TP=2で1,240.8秒、TP=3で1,124.5秒、rank 0のホストの最も熱いzoneは75.6 °Cと82.3 °Cでした。全coreでは、TP=2のこうした40本（NVIDIAのNVFP4、3.1.0）が、rank 0のホストを93.0 °Cにして終わり、熱の見張りの止める温度まで1 °Cでした（[効率coreにする理由](../README.ja.md#配信の既定)）。

## 同時の要求

既定はTP=2で4本、TP=3で8本のstreamを配信するので、受け入れはその既定の起動で上流の `tools/bench_concurrent.py` と `tools/bench_prompts.json`（固定したcommitのエンジンのソースにあり、標準ライブラリだけで動く。この2つのfileの写しから回すので、`--output` はこのcheckoutの `records/` を名指す）を回します：streamごとに上流の `tools/bench_prompts.json` の別のprompt（`--prompts`。上流1.3.xからは、同じpromptを同時に送った要求は最初のfillを分け合う）、sampledとgreedy、1本・4本・8本、それぞれ256 tokenで（TP=2では8本のうち4本がstreamの空きを待ちます）、各返答を同じ要求の単独の返答と比べ（`--alone`）、単独の返答を `"draft": false` と比べます（`--serial`）：

```sh
python3 tools/bench_concurrent.py http://127.0.0.1:8095 glm-tf --tokens 256 --reps 1 --temperatures 1.0,0 \
  --levels 1,4,8 --alone --serial --prompts tools/bench_prompts.json \
  --output ../records/<run>/conc.json
```

**合格の条件**：失敗する返答も違う返答もないこと。基準値（streamごとに別のprompt）：3.17.0の受け入れのTP=3で4本と8本の24本の返答が同じ要求の単独の返答と同じで、単独の返答26本も `"draft": false` と同じでした。3.20.0の受け入れのTP=2とTP=4でも同じです。1本のcellは同時にdecodeするstreamが無いので、単独の返答との比べは何も比べません（`vacuous`）。それより前の、全streamに同じpromptを送った受け入れでは、TP=2で20本、TP=3で52本の返答が同じ要求の単独の返答と同じで、単独の返答と `"draft": false` の比べ20回と54回も同じでした。同時の要求の時間は判定を持たず、[3.10.0の測定値](measurements.ja.md#3100)にあります（[方法](benchmarks.ja.md#同時の要求)）。

## メモリと温度

メモリの見張りのlog（`<WORK>/logs/hostwatch-<label>.log`）に、実行中の各ホストの最低の `MemAvailable` が残ります。ホストの記録は2秒ごとにACPIの最も熱いzoneを示します。rank 0のlogは、prefillの熱の待ちごとの秒数を `heat_wait_s` の行に出します。応答はそれを運びません。

基準値（XSFP4）：起動の中の最低の `MemAvailable` は、TP=2でrank 0・1が8・9 GiB（3.12.0の起動でも3.16.0の起動でも）、TP=3でrank 0・1・2が15・16・21 GiB（3.17.0と3.20.0の受け入れ。3.16.0では15・17・22）でした。rank 0は、systemに残すメモリ（TP=2で9 GiB、TP=3で16 GiB）の1 GiB下まで読む事があります。この値はエンジンの計画が起動の時に残す量で、床ではありません。床はmemory guardの5 GiBです（[TP=3で16 GiBにする理由](../README.ja.md#配信の既定)）。起動の中の最も熱いzoneは、TP=2で89.2・89.1 °C（`tp2-04-05` のexampleの対での3.16.0の起動）、TP=3で92.7・90.4・89.2 °C（3.17.0の全検査の起動）でした。TP=2では熱で待った要求はありません。3.17.0の受け入れのTP=3の全検査の起動は夜に回し、499,254 tokenと1,035,295 tokenのpromptが熱で2秒と10秒待ち、長い方の途中でホストの[熱の上限](../../host/README.ja.md#熱で下げる上限)がrank 0のホストを2,000 MHzに下げました。昼に回した3.16.0の起動は6秒と14秒待って92.7・91.6・90.2 °C、夜に回した3.12.0の起動は待ちが無く、91.3 °Cでした（[長い入力](#長い入力)）。

**合格の条件**：どの実行もメモリの見張りにも熱の見張り（94 °C以上の読みが2回続く）にも止められないこと。

## XSFP4

上の基準値はXSFP4のものです（[checkpoint](../README.ja.md#checkpoint)）：decode検査のhash・編集の返答・NLLは、tiledのBF16のlinearが両TPで回る上流1.1.2（issue #1067）の上での2026-10-22の3.3.0の受け入れで決め、上流1.2.1の上での2026-11-03の3.9.0の受け入れと、TP=3では上流1.2.7の上での2026-11-12の3.12.0の受け入れが同じ値を出しました（hashと編集の返答は各TPの2回の起動で、NLLは1回目で）。TP=2では3.12.0の1回の起動が、hashと編集の返答を同じにしました。他の数はTP=3では3.12.0の受け入れのもので、TP=2ではdecode検査と `bench` が3.12.0の、他の検査が3.9.0の受け入れのものですが、TP=2のtoolの最初の基準値は3.10.0のimageでの3.11.0のゲート越しのものです（[tool](#tool引数ゲート越しのtool)）。3.8.0と3.9.0の受け入れが読んだのは公開するrevisionで、3〜44層のrouted expertのblockのスケールを可逆に圧縮して持ちます。3.3.0の受け入れが読んだのは、同じtensorで素のblockのスケールのrevisionです。`score-nll` にはXSFP4自身の `tokenizer.json`（NVIDIAのNVFP4のものとbyteまで同じ）を渡します。上流1.2.10の上での2026-11-19の3.16.0の受け入れは、TP=3でhash・編集の返答・NLLを同じ値で返し、tokenは同じまま、TP=3のdraftありのdecodeは速くなりました（[TensorFold #2864](https://github.com/ashhart/TensorFold/pull/2864)、上流は1.2.8から）。上流1.4.2の上での2026-12-10の3.17.0の受け入れも、TP=3でそれらを同じ値で返しました（hashと編集の返答は2回目の起動でも、65と66 round）。それでTP=3のprefillとdecodeの基準値は3.17.0のもので、[メモリと温度](#メモリと温度)の基準値もそうです。TP=2のその基準値は3.12.0と3.16.0の起動のものです。tool-eval-benchは3.1.0で、点は3.0.0と並べません：TP=3で3.11.0のゲート越しに94点、Safety Gateは合格で、TC-11・TC-39・TC-67・TC-68が部分点、TC-62・TC-69を落としました。2026-12-20の上流1.4.7の上で写しをonにした3.20.0の受け入れは、TP=3でそれらを再び返し、hashとeditの返答は2回目の起動でも同じで、roundは63でした。写しありのdecodeの速さはREADMEのもの（[リリースでの測定値](../README.ja.md#リリースでの測定値)）、tool-eval-bench 3.3.0の点は[tool](#tool引数ゲート越しのtool)にあります。他の数は上に書いた受け入れのままです。速さはこのcheckpointのもので、自分とだけ比べられます（[checkpoint](../README.ja.md#checkpoint)）。

`PARALLEL=` を空にすると、エンジンはKVのpageの上でTP=2で8本、TP=3で8本のstreamを取り、どれもそのTPのcountのhashを出しました。rank 0の `kv pool idle` の行はどれも合っていました：約束されたpageは0で、空きのpageとprompt cacheのpageでpoolの全部です。このエンジン（上流1.2.1）は、cacheがpageを持つ間この行に ` (UNEVEN)` と付けました。上流1.2.2（#1993）からは、合っているidleのpoolに印は付きません。上流1.2.7の上の3.12.0の受け入れでは、rank 0のこの行1,384本のどれにも付きませんでした。draftした応答はserialと同じでした（絵を含む要求も）。H.264とVP9の動画はdraftしても `"draft": false` でも同じ応答で、GIFとaudioの部分は400で断られました。3.9.0の受け入れでは、TP=2でもTP=3でも、熱で待った要求はありませんでした。昼に回した3.16.0のTP=3の起動と、夜に回した3.17.0の起動は待ちました（[メモリと温度](#メモリと温度)）。

**TP=3の既知の振る舞い。** 3.20.0までの[応答を止める](#応答を止める)のstop文字列の要求は、1,000まで数えさせ、4,000 tokenの上限まで走りました：数え上げが300の前で繰り返しに入るためで、上流1.1.1でも1.1.5でも1.2.1でも1.4.2でも1.4.6でも1.4.7でも同じでした（切った応答と切ったpromptは合格）。3.20.1からは100まで数えさせ、50で止めます。[promptのscoreと構造化出力](#promptのscoreと構造化出力)のscoreもgrammarも無い要求は、NVIDIAのNVFP4が「… pronounced」で終わったのに対して「 Paris. In French, Paris is spelled」で終わり、そのhashは上の値です。どちらも既知の振る舞いで（[3.3.0の測定値](measurements.ja.md#330)）、受け入れを止める理由にはしません。

## Jammed XSFP4

上の検査は、TP=3の[Jammed XSFP4](../README.ja.md#checkpoint)の起動を次の値と比べて受け入れます。3.17.0の受け入れはこれを起動していません。3.10.0〜3.16.0の受け入れが決めたTP=2の値はここにはもう載せず、3.16.x系のtagに残ります。値は、上流1.2.1に `csf0_v1` の6つのcommitを足したエンジンで、rankのファイルにその `CHECKPOINT` の1行だけを足した、2026-11-03の3.10.0の受け入れの値です。ただしdecode検査と `bench --kinds edit` は、同じ `CHECKPOINT` の行で2026-11-12に上流1.2.7の上で起動した3.12.0のTP=3の値、promptとdecodeの速さは3.16.0の値です。blockのスケールが粗いのでdecode検査の返答はこのcheckpointのものになり、XSFP4のdecode検査のhashは当てはまりません。`bench --kinds edit` はXSFP4と同じ返答でした。`score-nll` には自身の `tokenizer.json`（XSFP4のものとbyteまで同じ）を渡します。hashは2回目の起動でも保たれ、3.10.0の受け入れでは、countは `PARALLEL=` を空にした起動でも保たれました。2026-11-19の3.16.0の受け入れ（上流1.2.10）は、rankのファイルの `CHECKPOINT` の行で起こした1回の起動で、hashとeditの返答を同じ値で返しました。

| 検査 | TP=3 |
|---|---|
| countの `completion_sha256` / `token_sha256` | `162a62fc4ce62ab1` / `3c7d03a70550394a` |
| proseの `completion_sha256` / `token_sha256` | `3a33bb0d52620e52` / `7b36abfa998ada94` |
| codeの `completion_sha256` / `token_sha256` | `5422385c56407b6c` / `71da6274bad5c9be` |
| 受理長、count / prose / code | 3.234 / 2.044 / 3.556 |
| `bench --kinds edit`：`token_sha256`、round | `c419bce559d86b66`, 63 |
| NLL、日本語 / 英語 / code / math | 2.5320 / 2.9090 / 1.3107 / 0.6249 |
| prefill / decode（tok/s） | 1,956.0 / 76.54 |
| 長い入力、199,307 token（秒） / 499,254と1,035,295 token、最初のtoken（秒）、合言葉はすべて見つかる | 122.3 / 327.1, 758.1 |
| scoreもgrammarも無い要求：`token_sha256` | `09a15f0582e7…` |
| tool-eval-bench 2.8.0、3.11.0のゲート越し / その前のゲート越し / ゲートなし | 92 / 92 / 91 |
| 40の返答（秒） | 951.7 |
| 同じ要求の単独の返答と同じ返答 | 52 |
| 最低の `MemAvailable`、rankごと（GiB） | 11 / 12 / 16 |
| 起動の中の最も熱いzone、rankごと（°C） | 90.5 / 88.8 / 88.9 |

draftした応答はserialと同じでした（絵を含む要求も）。化けた文字のある返答はありません。3.20.0までの1,000まで数える検査では、stop文字列の要求は299で止まり、`finish_reason` は `stop` でした。tool-eval-benchの行の最初の値は3.10.0のimageでの3.11.0のゲート越しの1回の起動のもので、Safety Gateは合格し、TC-11・TC-39・TC-57・TC-60・TC-67が部分点でTC-62・TC-68・TC-69を落としました。Safety Gateは、その前のゲート越しではTC-51で落ち、ゲートなしでは落ちます。3.11.0のゲート越しのTC-67・TC-69と、decode検査の `count` がXSFP4より遅いことは[既知の振る舞い](measurements.ja.md#3100)です。メモリの見張りと熱の見張りに止められた要求はありません。

## Jammed XSFP4 NZ5

上の検査は、TP=2の[Jammed XSFP4 NZ5](../README.ja.md#checkpoint)の起動を次の値と比べて受け入れます。TP=2の既定なので、rankのファイルにcheckpointは書きません。hash・editの返答・NLL・scoreもgrammarも無い要求のhashは、2026-11-19の上流1.2.10の上での3.16.0の受け入れの値で、2026-12-10の上流1.4.2の上での3.17.0の受け入れと、2026-12-20の上流1.4.7の上での3.20.0の受け入れが同じ値を返しました。他の値は写しをonにした3.20.0のものですが、tool-eval-bench 3.0.0の行は3.16.0の、3.1.0の行は3.17.0のもの（1.4.6の上の3.20.0が同じ点を返した）、3.3.0の3.11.0のゲート越しの91は1.4.6の上の3.20.0のものです。3つの受け入れは `tp2-04-05` のexampleの対（参照機の4台のリングのうちの2台）で、3.12.0のTP=2の値は `tp2-rank*` のexampleの対で取ったので、速さは3.12.0と並べません。code mapが違うのでdecode検査のhashは独自で、XSFP4とJammed XSFP4のhashは当てはまりません。`bench --kinds edit` はXSFP4と同じ返答でした。`score-nll` は自分の `tokenizer.json`（XSFP4のものとbyteまで同じ）を使います。hashとeditの返答はどちらの受け入れでも2回目の起動で同じで、countのhashは `PARALLEL=` を空にした起動（3.16.0では8本、3.17.0と3.20.0では28本のstream）でも、3.16.0では3つのhashがrankのファイルで `TF_GLM_INDEX_CUDA=0` と `TF_GLM_DSEL=0` にした起動でも同じでした。受理長は3.20.0のリリースのファイルの起動の幅です：tokenが同じでも、採られるdraftは起動ごとに動きます。

| 検査 | TP=2 |
|---|---|
| countの `completion_sha256` / `token_sha256` | `907b1ffa7214f7b1` / `8644311e2865514c` |
| proseの `completion_sha256` / `token_sha256` | `57aad2bca4d9b9f5` / `c573bfb5a552e528` |
| codeの `completion_sha256` / `token_sha256` | `122eb8839c47f929` / `72bbf00e4cb0efb9` |
| 受理長、count / prose / code | 3.468〜3.685 / 2.030〜2.069 / 3.167〜3.234 |
| `bench --kinds edit`：`token_sha256`、round | `c419bce559d86b66`, 63（写しoffでは65） |
| NLL、日本語 / 英語 / code / math | 2.5517 / 2.9273 / 1.3136 / 0.6200 |
| prefill / decode（tok/s） | 1,559.0 / 55.68 |
| 長い入力、199,307 token（秒） / 499,254と1,035,295 token、最初のtoken（秒）、合言葉はすべて見つかる | 130.5 / 337.6, 741.0 |
| scoreもgrammarも無い要求：`token_sha256` | `a094669ab5de…` |
| tool-eval-bench 3.0.0、3.11.0のゲート越し / ゲートなし | 93 / 93 |
| tool-eval-bench 3.1.0、3.11.0のゲート越し / ゲートなし | 93 / 93 |
| tool-eval-bench 3.3.0、3.20.0のゲート越し / 3.11.0のゲート越し / ゲートなし | 95 / 91 / 92 |
| 40の返答（秒） | 1,209.5 |
| 4本と8本で同じ要求の単独の返答と同じ返答、streamごとに別のprompt | 24 |
| 最低の `MemAvailable`、rankごと（GiB） | 7 / 9 |
| 起動の中の最も熱いzone、rankごと（°C） | 89.2 / 88.9 |

draftした応答はserialと同じでした（絵を含む要求も）。化けた文字のある返答はありません。[promptのscoreと構造化出力](#promptのscoreと構造化出力)の検査は通りました。3.20.0までの1,000まで数える検査では、stop文字列の要求は299で止まり、`finish_reason` は `stop` でした。3.17.0の受け入れでは、約93,000 tokenのpromptを3秒で切った後の短い要求は2.56秒で答えました（promptを切らない時の最初のtokenまでは62.5秒）。scoreもgrammarも無い要求は「 Paris. In French, Paris is spelled」で終わり、XSFP4のTP=3の返答と同じです（[XSFP4](#xsfp4)）。4本と8本の同時の24の返答は同じ要求の単独の返答と同じで（1本のcellは何も比べない、`vacuous`）、単独の返答の26の検査は `"draft": false` と同じでした。`PARALLEL=4` なので、8本のうち4本はstreamの空きを待ちます。thinkingを切った要求は、effortを名指した3つとも、そのeffortがtemplateに届きました（[設定](configuration.ja.md#rankのファイル)）。

**tool。** 3.11.0のゲート越しではSafety Gateは合格で、TC-11・TC-39・TC-57・TC-67が部分点、TC-62・TC-68・TC-69を落としました。ゲートなしでは点は同じで、Safety GateはTC-51（Goal-Level Planning）で落ちます：`create_calendar_event` の結果を待たずに、同じturnで `send_email` を呼びます。Jammed XSFP4のTP=3と同じ振る舞いです（[既知の振る舞い](measurements.ja.md#3100)）。この回はTC-11・TC-52が部分点で、TC-43・TC-62・TC-68も落としました。ゲートは1 turnに1つのtool呼び出しを頼むので、ゲート越しでは通ります（[手順書 §6](../SETUP.ja.md#6-tool引数ゲート任意)）。3.17.0の受け入れと1.4.6の上の3.20.0のtool-eval-bench 3.1.0は、どちらでも同じ点と同じSafety Gateで、3.0.0が落としたTC-68は部分点でした。tool-eval-bench 3.3.0の、3.20.0のゲート越し・3.11.0のゲート越し・ゲートなしの点は[tool](#tool引数ゲート越しのtool)にあります。

**メモリと熱。** メモリの見張りと熱の見張りが止めた要求は無く、熱を待った起動も、起動の間にホストの[熱の上限](../../host/README.ja.md#熱で下げる上限)がclockを下げたこともありません。3.20.0の受け入れのrank 0のloadの行は、モデル84.79 GiB、4本のstreamで2,945〜3,018 pageのpool、16の残す状態のslotの全部で、警告はありません。`PARALLEL=` が空の時は28本のstreamと2,084 pageで、保持する状態のslot 1つ（0.2 GiB）とprompt cacheが入り、残す1つの状態は1 streamあたり4つを下回る、というエンジンの警告が出ます（3.17.0では2,077 pageでprompt cacheは無く、3.16.0では8本のstreamと2,712 page）。rank 0のホストの `MemAvailable` は、4本のstreamの起動で読み込みの後に9.06〜9.36 GiB、全検査の起動の最低は3.17.0と同じく7 GiBでした。システムに残す9 GiBを下回り、見張りの5 GiBより2 GiB上です。3.16.0の最低は8 GiBでした。
