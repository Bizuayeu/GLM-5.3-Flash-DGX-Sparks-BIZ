# 前の版の測定値（3.x）

[English](measurements.md) · [3.x系の概要](../README.ja.md) · [ベンチマークの方法](benchmarks.ja.md) · [検証](validation.ja.md)

今の版より前の3.x系の各版が受け入れで測った値を、新しい順に並べます。今の版の値はREADMEの[リリースでの測定値](../README.ja.md#リリースでの測定値)にあり、次の版が出るとその版の項をここへ移します。値の取り方は[ベンチマークの方法](benchmarks.ja.md)に、起動を受け入れる基準値は[検証](validation.ja.md)にあります。

## 3.19.0

**3.19.0**（2026-12-11、エンジン `4781e283`、3.18.0のimage `glm53-tf3:3.18.0`）。参照機の3台のリングで、それ自身の `serve.sh` と `cluster.sh` で全containerを効率coreに置いてTP=3を1回起動しました。decode検査は再び3.17.0のhashを返しました。thinkingを切って問う長い入力（`long-input --effort none`）は、199,308・499,255・1,035,296 tokenで合言葉をすべて見つけ、最初のtokenまで103.3・271.2・614.2秒でした。長い2つは熱で6秒と10秒待ち、最も長いpromptの途中でrank 0の熱の上限がホストを2,200 MHzから2,000 MHzに下げました。`agent-turns` はtoolを呼び、2つ目と3つ目の要求は8,192 tokenをpromptのcacheから再開し、手番の印を持つ返事はありませんでした（[検証](validation.ja.md#長い入力)）。起動が測ったexpertの形は `classic`（1・2・6・24・32行は `factored`）です。TP=2とTP=4は起動していません。

## 3.18.0

**3.18.0**（2026-12-11、エンジン `4781e283`、3.17.0と同じbinary、image `glm53-tf3:3.18.0`）。参照機でリリースの木からbuildしたimageは、3.17.0のエンジンをbyteまで同じに持ちます。`/usr/local`・`/opt`・`/usr/share/doc/tf3`・`/etc` の下の1,550のファイルのうち、3.17.0のimageと違うのは `serve.sh` と `tp2.env`・`tp3.env`・`tp4.env` だけで（ほかにcontainerごとの `/etc/hostname` と `/etc/hosts`）、リリースのファイルの注釈でない行は3.17.0のものです。代わりのエンジンで回した `serve.sh` は、どのTPでも8つのrankのファイルに3.17.0と同じ引数・環境・起動の行・断りを返しました。参照機の3台のリングで、それ自身の `serve.sh` と `cluster.sh` で全containerを効率coreに置いてTP=3を起動し、decode検査と `bench --kinds edit` を回して、3.17.0の起動と同じhashと返答（[検証](validation.ja.md)の基準値）を返しました。熱で待ってはいません。起動が測ったexpertの形は `factored`（3・4・12・32行は `classic`）で、3.17.0の起動では3・4・8・12行でした。形は新しいcontainerの初めのloadで測って決まります。3.17.0の受け入れでも、同じエンジンの4つの新しいcontainerのTP=3の初めの起動が3通りの形（`classic` が3・4・12・16行で2回、3・4・12行、3・4・8・12行）を測り、hashは同じでした。この前の1回の起動は、形が3.17.0と同じことを求めた受け入れの照らしで、検査の前に止まりました。この起動は形を記録し、tokenを照らしました。TP=2とTP=4はこのimageで起動しておらず、下の表と数は3.17.0のimageのものです。

## 3.17.0

**3.17.0**（2026-12-10〜11、エンジン `4781e283`、上流1.4.2そのもの、image `glm53-tf3:3.17.0`）。エンジンはこの系列のcommitを持たない上流1.4.2で、リリースのファイルは `TF_GLM_INDEX_NAN` をonにし、写しをoffと書きます。checkpointは3.16.0と同じで、TP=2はJammed XSFP4 NZ5、TP=3とTP=4はXSFP4です（[checkpoint](../README.ja.md#checkpoint)）。リリースのimageを、全containerを効率coreに置いて、それ自身の `serve.sh` と `cluster.sh` で夜に起動しました。rankのファイルには、名指した所のほか何も書いていません。TP=2は3.16.0と同じく `tp2-04-05` のexampleの対、TP=3は参照機の3台のリング、TP=4は参照機の4台のリングで回しました。どのTPでも、全検査の起動（TP=3ではtool-eval-benchを2回目の起動で回し、TP=4では回さない）、decode検査と `bench --kinds edit` をもう一度回したリリースのファイルの2回目の起動（TP=2とTP=4では `bench --kinds decode` と同時の要求も）、rankのファイルで `TF_GLM_INDEX_NAN=0`・`TF_GLM_COPIES=0`・`TF_GLM_COPY_SHARE=0` にして3つともoffにした起動、`TF_GLM_COPIES=1` と `TF_GLM_COPY_SHARE=1` で写しをonにした起動（初めの受け入れの既定）です。後の2つはdecode検査、`bench` のdecodeとedit、同時の要求を回しました。TP=2ではほかに、KVのpageの上のFP8のlatent cacheの起動（両rankのファイルに `TF_KV_PAGES=on`、`cluster.sh` のlabelの後に `--kv-cache fp8`）と、`PARALLEL=` を空にした起動、TP=4では `TF_GLM_PREFILL_REDUCE=split` の起動（3.16.0と同じく、rankは名前を挙げて断りました）と、decodeのgridの2回の起動です。TP=4の2回目の起動とswitchの2つの起動は、rank 0のファイルで `TF_GLM_EXPERT_FORM=classic` を名指し、2回目の起動が測った窓の値付けの上で走りました。gridの起動は `factored` を名指しました。decode検査のhash、`bench --kinds edit` の返答、NLLはどのTPでも3.16.0のもので、TP=2とTP=3では[検証](validation.ja.md)の基準値です。それを回した起動はどれも同じ値を返しました。違うのは、自分のtokenを持つFP8のlatent cacheの起動だけです。switchの起動の同時のgreedyの返答は、リリースのファイルの起動と同じでした。199,307・499,254・1,035,295 tokenのpromptの合言葉は、どのTPでもすべて見つかりました。見張りが止めた起動はありません。TP=2とTP=4では熱で待った起動は無く、ホストの[熱の上限](../../host/README.ja.md#熱で下げる上限)がclockを下げた事もありません。TP=3では499,254 tokenのpromptが熱で2秒、1,035,295 tokenのpromptが10秒待ち、長い方のpromptの途中で、熱の上限がrank 0のホストを2,200 MHzから2,000 MHzに下げました。表のその行のTP=3の2つの数はこの待ちを含み、長い方は下がったclockも含みます。draftありのdecodeの速さは各checkpointが自分で書いた返答とエンジンの上の数で、3.16.0の数（[前の版の測定値](#3160)）とは並べません。並べるのはpromptの速さと、draftを切ったTP=4のdecodeの1 stepです。

| 3.17.0 | TP=2、Jammed XSFP4 NZ5 | TP=3、XSFP4 | TP=4、XSFP4 |
|---|---|---|---|
| 起動（秒）：全検査の起動 / 2回目の起動 | 129 / 53 | 127 / 56 | 128 / 63 |
| decode検査 count / prose / code（tok/s） | 52.53 / 36.56 / 44.72 | 75.02 / 50.12 / 63.51 | 74.08 / 58.86 / 74.99 |
| MTPの受理長、同じタスク | 3.921 / 1.996 / 2.931 | 4.056 / 1.999 / 3.340 | 3.318 / 2.044 / 3.290 |
| `bench --kinds decode`（tok/s、中央値） | 55.80 | 79.50 | 91.32 |
| `bench --kinds edit`（tok/s、中央値） | 141.73 | 194.73 | 242.01 |
| 38,960 tokenのprefill（tok/s、3回の中央値） | 1,525.9 | 2,014.8 | 1,887.8 |
| 199,307 tokenのprompt（秒） | 132.2 | 100.6 | 107.1 |
| 499,254 tokenと1,035,295 tokenのprompt、最初のtoken（秒） | 343.6 / 762.8 | 260.6 / 587.7（上の熱の待ちを含む） | 274.9 / 595.9 |
| 約93,000 tokenのpromptを3秒で切った後、次の要求が答えるまで（秒）、切らないpromptの最初のtokenとの比べ | 2.56（62.5） | 1.29（47.5） | 1.63（51.0） |
| teacher-forced NLL、ja / en / code / math | 2.5517 / 2.9273 / 1.3136 / 0.6200 | 2.5369 / 2.9244 / 1.3098 / 0.6224 | 2.5262 / 2.9140 / 1.3083 / 0.6248 |
| tool-eval-bench 3.1.0、3.11.0のゲート越し / ゲートなし | 93 / 93 | 94 / — | — |
| 化けた文字のある日本語と韓国語の答え、temperature 0 / sampled | 0 / 0 | 0 / 0 | 0 / 0 |
| 6,000 tokenのpromptの後の最大1,024 tokenの40の返答（秒、rank 0のホストの最も熱いzone） | 1,209.2、75.8 °C | 869.9、85.6 °C | 774.6、75.1 °C |
| 起動の中で最も熱いzone、rankごと（°C） | 88.8 / 89.0 | 92.7 / 90.4 / 89.2 | 80.7 / 82.2 / 81.4 / 82.8 |
| 最も低い `MemAvailable`、rankごと（GiB） | 7 / 9 | 15 / 16 / 21 | 13 / 14 / 13 / 13 |

- **起動。** 各TPの最初の起動は、buildの最初のdraftありのloadとして窓の値付けとexpertの形を測り、127〜129秒かかりました。それを保った起動は48〜56秒、rank 0のファイルで名指した形かFP8のlatent cacheのために測り直した起動は63〜75秒です。
- **NaNのscore。** 3つともoffの起動を1回ずつ、TP=2とTP=4ではリリースのファイルの2回、TP=3では1回と並べると、decode検査のhash、`bench --kinds edit` の返答、同時のgreedyの返答はどのTPでも同じでした。`bench --kinds decode` は、TP=2で55.80と56.29 tok/sに対して55.88、TP=3で79.50に対して78.11、TP=4では同じ形と窓の値付けで94.03に対して94.02でした。エンジンが選んだ形の上のTP=4の全検査の起動は91.32で、94.51・88.81・91.32の中央値です。起動は交互に回しておらず、これらの差をswitchのものとは読みません。
- **写し。** 写しをonにしてもtokenは同じで、リリースのファイルが `MTP_CONFIDENCE=0.5` を置くTPでは1本のstreamのdecodeが遅くなりました：`bench --kinds decode` はTP=3で79.50 tok/sに対して64.69（−18.6%）、TP=4で94.03に対して76.27（−18.9%）、decode検査の `count` は75.02に対して59.43、74.33に対して61.20です。`MTP_CONFIDENCE` をoffに置くTP=2では、decodeが55.80と56.29に対して54.93、countが52.53と52.12に対して51.18でした。`bench --kinds edit` はどのTPでも写しありの方が速く、TP=2で141.73と144.19に対して149.80、TP=3で194.73に対して198.47、TP=4で245.49に対して248.72です。4本と8本の同時の要求は、どのTPでもリリースのファイルの合計の速さから3%以内でした（TP=4は形のそろった2回目の起動と比べて）。TP=3の1本では、sampledで59.6に対して33.2 tok/s、greedyで72.1に対して58.3です。どれも1回ずつの起動で、交互には回していません（[3.17.0が写しを切った理由](../CHANGELOG.ja.md#3170--2026-12-11)）。
- **3.16.0との比べ、同じホストで。** 38,960 tokenのpromptは、TP=2で1,504.4に対して1,525.9 tok/s（+1.4%）、TP=3で1,949.8に対して2,014.8（+3.3%）、TP=4で1,867.6に対して1,887.8（+1.1%。自分の3行の幅1,853.4〜1,889.9の内側）で、どれも1回ずつの起動です。199,307 tokenのpromptは133.6・103.1・106.6秒に対して132.2・100.6・107.1秒、1,035,295 tokenのpromptの最初のtokenは、TP=2で760.0秒に対して762.8秒、TP=4で587.3秒に対して595.9秒でした。1.2.10から1.4.2の間の変更それぞれの効きは、分けて測っていません。
- **TP=4のdecodeの1 stepを、promptの長さとstreamの数ごとに。** 3.16.0と同じgridです。draftを切って（`"draft": false`、greedy、思考なし）、同時に1・4・8本のstreamが、保持した同じprefixから再開する4,096・65,536・262,144・1,040,384 tokenのpromptの上で、256 tokenずつdecodeしました。cellの値は、全streamがdecodeしている間の、streamごとのtokenとtokenの間の時間を全streamぶん集めた中央値を、3回の繰り返しでさらに中央値にしたものです（ms、小さいほど速い）。表は、3.17.0の2回の起動を3.16.0の2回と並べたものです。同じ4台ですが3週間離れていて、交互には回していません。4回とも、rankのファイルに `TF_GLM_PROMPT_TAIL=1`、rank 0のファイルに `TF_GLM_EXPERT_FORM=factored` を置きました。どのstreamの返答も、4回の起動でtokenのhashが同じでした。全cellが速く、差は0.96%から4.87%です：3.17.0の2回の平均が、3.16.0の2回のどちらよりも短い（3.16.0の「速い」の決まり）。3.17.0の2回は、名指した形にその最初の起動が測った窓の値付け（`24.27 ms at 1 row, 37.16 at 4, 100.87 at 32`）の上で、3.16.0の2回は `40.24 ms at 1 row, 37.00 at 4, 97.16 at 32` の上で走りました。TP=4の既定の起動は多くの幅で `classic` を選んだので、gridの形は既定の形ではありません（下）。

  | promptのtoken × stream | 3.16.0の2回（ms） | 3.17.0の2回（ms） | 3.17.0の平均の、3.16.0の平均との差 |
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
- **expertの形。** 上流1.3.2（#3249）から、エンジンはbuildの最初のdraftありのloadで、decodeの窓の幅ごとにexpertの2つの形を測り、幅ごとに速い方を保ちます。`factored` が1%より速くなければ `classic` です。XSFP4ではTP=3で `factored`（3・4・8・12行は `classic`）、TP=4で `classic`（1・2・8・32行は `factored`）、TP=2のJammed XSFP4 NZ5では `classic`（6行は `factored`）を保ちました。1.2.10は全ての幅に1つの形を保ち、どちらのcheckpointでもどのTPでも `factored` でした（[設定](configuration.ja.md#各rankが読み比べないもの)）。
- **loadの行。** rank 0のloadの行は3.16.0と同じmodelを示します：TP=2で84.79 GiB、TP=3で64.11 GiB、TP=4で47.80 GiBです。poolはTP=2で窓1本とprompt cacheの残りの512行のpageを2,973〜2,991、TP=3で窓2本と残りの4,754〜4,762 page、TP=4で窓3本と残りの7,978〜8,029 pageを取りました。保持する状態のslotはTP=2で3.6 GiB、TP=3で5.3 GiB、TP=4で4.0 GiBを取り、全部が入りました。`PARALLEL=` を空にするとエンジンはTP=2でstreamを28本取り（3.16.0では8本）、2,077 pageで、prompt cacheはありません：保持する16状態のslotは1つも入らず、16が1本あたり4を下回るという警告を出しました。rank 0の `kv pool idle` の行は、起動を通して1,891行どれも合っていました：約束されたpageは0で、空きのpageとstoreのpageでpoolの全部です。
- **メモリ。** TP=2では、rank 0のホストの `MemAvailable` は起動後に8.83〜9.11 GiB、検査が走っている間は8〜9 GiBでした。全検査の起動の画像と動画の検査の間にだけ、7 GiBを3回読みました。起動の時にsystemに残す9 GiBを下回り、memory guardの5 GiBより2 GiB上です。3.16.0の最低は8 GiBでした（[TP=2を1,048,576にする理由](../README.ja.md#配信の既定)）。TP=3では起動後に16.51〜16.55 GiB、最低は15 GiB、TP=4では14.25〜14.73 GiBと、全検査の起動で13 GiB（decodeのgridの2回では12 GiB）です。
- **TP=2のFP8のlatent cache。** Jammed XSFP4 NZ5に `TF_KV_PAGES=on` と `--kv-cache fp8` を付けると、poolのpageはtokenあたり6.80 KiB（BF16は12.75 KiB）を取ります：512行のpageが5,588（18.55 GiB）で、1,048,576 tokenの窓2本分が、リリースの4本のstreamと16状態のslot全部と並んで入りました。199,307 tokenのpromptは132.2秒に対して143.5秒（+8.6%）で合言葉を見つけ、`bench --kinds decode` は自分の返答の上で52.74 tok/s、decode検査のtokenはBF16のcacheと違いました（[制限](../README.ja.md#制限)）。
- **切ったpromptの後の要求。** 3秒で切った約93,000 tokenのpromptの後の次の要求は、TP=2で2.56秒、TP=3で1.29秒、TP=4で1.63秒で答えました。どれも1回の到着の数で、promptのpassのどこに来るかで大きく動きます。
- **tool。** ホストのtool-eval-benchは3.1.0で、3.16.0の受け入れは3.0.0だったので、点は3.16.0と並べません。1手番1つのtool callを求める3.11.0の[tool引数ゲート](../SETUP.ja.md#6-tool引数ゲート任意)越しで、Safety GateはTP=2でもTP=3でも合格しました。TP=2はTC-11・TC-39・TC-57・TC-67・TC-68が部分点でTC-62・TC-69を落とし、TP=3はTC-11・TC-39・TC-67・TC-68が部分点でTC-62・TC-69を落としました。ゲートなしではTP=2は同じ93点で、Safety Gateは3.16.0と同じくTC-51で不合格でした：`create_calendar_event` の結果を待たずに、同じ手番で `send_email` を呼びます。その回はTC-11・TC-52・TC-68が部分点で、TC-43とTC-62も落としました。
- **TP=3の熱。** 上の待ちは、499,254 tokenのpromptで1回（2秒）、1,035,295 tokenのpromptで5回（10秒）でした。そのほか、全検査の起動でrank 0の最も熱いzoneは夜に92.7 °Cでした。昼の3.16.0の起動も92.7 °Cで、6秒と14秒待ちました。
- **既知の振る舞い。** TP=3では、stop文字列の要求は4,000 tokenの上限まで続き、短いgreedyの返答が自分のhashを持ちます（[検証](validation.ja.md#xsfp4)）。TP=4では、stop文字列の要求は299に届かないまま1,207 tokenで終わります。3.16.0と同じです。

## 3.16.0

**3.16.0**（2026-11-19、エンジン `2a674b55`、上流1.2.10そのもの、image `glm53-tf3:3.16.0`）。エンジンはこの系列のcommitを持たない上流1.2.10で、TP=2の既定のcheckpointはJammed XSFP4 NZ5です。TP=3とTP=4はXSFP4のままです（[checkpoint](../README.ja.md#checkpoint)）。リリースのimageを、全containerを効率coreに置いて、それ自身の `serve.sh` と `cluster.sh` で起動しました。rankのファイルには、名指した所のほか `CHECKPOINT` も `CONTEXT` も書いていません。TP=2は `tp2-04-05` のexampleの対（参照機の4台のリングのうちの2台）で回しました。3.12.0のTP=2は `tp2-rank*` のexampleの対だったので、この表のTP=2の速さは[3.12.0の表](#3120)と並べません。既定のTP=2のJammed XSFP4 NZ5では、全検査の起動、decode検査のhashと `bench --kinds edit` の返答を同じく返した2回目の起動、`PARALLEL=` を空にした起動、rankのファイルで `TF_GLM_INDEX_CUDA=0` と `TF_GLM_DSEL=0` にした起動（decode検査のtokenは同じ）、同時の要求の起動、promptの点と構造化出力の検査をもう一度回した起動です。TP=2のXSFP4では、rankのファイルにその `CHECKPOINT` の行を足した1回の起動で、decode検査、`bench` のdecode・edit・prefill、199,307 tokenと1,035,295 tokenのprompt、ゲート越しのtool-eval-benchです。TP=2のJammed XSFP4では、その `CHECKPOINT` の行を足した1回の起動で、decode検査、`bench` のdecode・edit・prefill、NLLです。既定のTP=3のXSFP4では、全検査の起動、2回目の起動、1,035,295 tokenのpromptを取り直した起動、ゲート越しのtool-eval-benchの起動です。TP=3のJammed XSFP4では、その `CHECKPOINT` の行を足した1回の起動で、decode検査と `bench` のdecode・edit・prefillです。TP=4のXSFP4では、参照機の4台のリングで、tool-eval-bench以外の全検査の起動、2回目の起動、rankのファイルで `TF_GLM_INDEX_CUDA=0` にした起動（長い3つのpromptの返答のhashは既定と同じ）と、`TF_GLM_DSEL=0` にした起動（199,307 tokenのpromptの返答のhashが既定と同じ）です。decode検査のhashと `bench --kinds edit` の返答は、TP=2とTP=3のXSFP4、両TPのJammed XSFP4で[検証](validation.ja.md)の基準値と同じで、NLLも回した所では同じです。TP=4は3.12.0のものと同じです。Jammed XSFP4 NZ5の値は新しく、[その節](validation.ja.md#jammed-xsfp4-nz5)の基準値になりました。199,307・499,254・1,035,295 tokenのpromptの合言葉は、どのTPでもすべて見つかりました。見張りが止めた起動はありません。TP=2とTP=4では熱で待った起動は無く、ホストの[熱の上限](../../host/README.ja.md#熱で下げる上限)がclockを下げた事もありません。TP=3は昼に回しました：499,254 tokenのpromptが熱で6秒、1,035,295 tokenのpromptが14秒待ち（取り直しでも同じ）、長い方のpromptの途中で、熱の上限がrank 0のホストを2,200 MHzから2,000 MHzに下げました（2回とも）。表のその行のTP=3の2つの数はこの待ちを含みます。夜に取った3.12.0の数には待ちがありません。draftありのdecodeの速さは各checkpointが自分で書いた返答の上の数で、checkpointの間では比べられません。

| 3.16.0 | TP=2、Jammed XSFP4 NZ5 | TP=2、XSFP4 | TP=3、XSFP4 | TP=4、XSFP4 |
|---|---|---|---|---|
| 起動（秒）：全検査の起動 / 2回目の起動 | 53 / 54 | 118 | 114 / 56 | 114 / 48 |
| decode検査 count / prose / code（tok/s） | 51.43 / 35.99 / 42.73 | 51.76 / 34.29 / 45.20 | 72.22 / 47.24 / 62.52 | 71.31 / 56.40 / 72.48 |
| MTPの受理長、同じタスク | 3.723 / 2.097 / 2.920 | 3.995 / 1.860 / 3.290 | 4.163 / 2.018 / 3.453 | 3.376 / 2.052 / 3.422 |
| `bench --kinds decode`（tok/s、中央値） | 54.06 | 57.80 | 77.34 | 89.85 |
| `bench --kinds edit`（tok/s、中央値） | 142.16 | 144.34 | 193.64 | 245.13 |
| 38,960 tokenのprefill（tok/s、3回の中央値） | 1,504.4 | 1,507.6 | 1,949.8 | 1,867.6 |
| 199,307 tokenのprompt（秒） | 133.6 | 133.0 | 103.1 | 106.6 |
| 499,254 tokenと1,035,295 tokenのprompt、最初のtoken（秒） | 345.8 / 760.0 | — / 760.6 | 270.3 / 605.0（上の熱の待ちを含む） | 272.9 / 587.3 |
| 約93,000 tokenのpromptを3秒で切った後、次の要求が答えるまで（秒）、切らないpromptの最初のtokenとの比べ | 2.87（63.6） | — | 1.60（48.9） | 1.69（50.6） |
| teacher-forced NLL、ja / en / code / math | 2.5517 / 2.9273 / 1.3136 / 0.6200 | — | 2.5369 / 2.9244 / 1.3098 / 0.6224 | 2.5262 / 2.9140 / 1.3083 / 0.6248 |
| tool-eval-bench 3.0.0、3.11.0のゲート越し / ゲートなし | 93 / 93 | 93 / — | 93 / — | — |
| 化けた文字のある日本語と韓国語の答え、temperature 0 / sampled | 0 / 0 | — | 0 / 0 | 0 / 0 |
| 6,000 tokenのpromptの後の最大1,024 tokenの40の返答（秒、rank 0のホストの最も熱いzone） | 1,225.6、76.8 °C | — | 900.2、87.7 °C | 793.2、74.6 °C |
| 起動の中で最も熱いzone、rankごと（°C） | 89.1 / 89.0 | 89.2 / 89.1 | 92.7 / 91.6 / 90.2 | 82.5 / 84.9 / 83.0 / 85.4 |
| 最も低い `MemAvailable`、rankごと（GiB） | 8 / 9 | 8 / 9 | 15 / 17 / 22 | 13 / 14 / 14 / 14 |

- **loadの行。** rank 0のloadの行は、TP=2でJammed XSFP4 NZ5とJammed XSFP4が84.79 GiB、XSFP4が91.37 GiBのmodel、TP=3で64.11 GiB、TP=4で47.80 GiBを示します。poolはTP=2で窓1本とprompt cacheの残り、Jammed XSFP4 NZ5で512行のpageを2,948〜2,982、Jammed XSFP4で2,995、XSFP4で2,055、TP=3で窓2本と残りの4,745〜4,766 page、TP=4で窓3本と残りの8,027〜8,036 pageを取りました（`TF_GLM_PROMPT_TAIL=1` を付けたdecodeのgridの2回の起動は8,006と8,015 page）。保持する状態のslotはTP=2で3.6 GiB、TP=3で5.3 GiB、TP=4で4.0 GiBを取り、全部が入りました。TP=2のXSFP4だけは、余地に入る12（16のうち）です。`PARALLEL=` を空にするとエンジンはTP=2でstreamを8本取り、2,712 pageで、保持する16状態が1本あたり4を下回るという警告を出しました。TP=2とTP=4のrank 0の `kv pool idle` の行はどれも合っていました：約束されたpageは0で、空きのpageとstoreのpageでpoolの全部です。
- **保持する状態のslotが先。** 上流1.2.10（#3125）から、起動の計画は、エンジン自身の窓の先の窓よりslotを先に置きます。TP=4のpoolは窓3本と32のslot全部になりました。3.12.0では窓4本（8,198〜8,215 page）で、保持は24状態、エンジンの警告つきでした。TP=3のJammed XSFP4は窓2本と32全部（5,505 page）で、3.12.0では窓3本と8でした（[TP=3で16 GiBにする理由](../README.ja.md#配信の既定)）。
- **メモリ。** TP=2のJammed XSFP4 NZ5では、rank 0のホストの `MemAvailable` は起動後に9.1〜9.4 GiB、検査が走っている間は8〜9 GiBでした。起動の時にsystemに残す9 GiBを下回り、memory guardの5 GiBより3 GiB上です（[TP=2を1,048,576にする理由](../README.ja.md#配信の既定)）。TP=3では起動後に16.5〜16.6 GiB、最低は15 GiBで、16を下回りました。ホストのtelemetryでは15.63 GiB、3.12.0の最低は15.99 GiBです（[TP=3で16 GiBにする理由](../README.ja.md#配信の既定)）。
- **TP=3とTP=4のdraftありのdecode。** tokenは同じで、TP=3のdecode検査の `count` は72.22 tok/s（3.12.0は57.94、3.9.0は65.67）、`bench --kinds decode` は77.34（63.23、68.52）でした。TP=4は71.31（3.12.0は58.31）と89.85（74.14）、40の返答はTP=3で900.2秒（3.12.0は1,124.5）、TP=4で793.2秒（985.1）です。3.12.0の表は、`--mtp-confidence` の下でTP=3のdraftありのdecodeが3.10.0より遅いと書いていました。上流の直し（[TensorFold #2864](https://github.com/ashhart/TensorFold/pull/2864)）は1.2.8からリリースに入っています。1.2.7から1.2.10の間の変更それぞれの効きは、分けて測っていません。
- **TP=4のdecodeの1 stepを、promptの長さとstreamの数ごとに。** draftを切って（`"draft": false`、greedy、思考なし）、同時に1・4・8本のstreamが、保持した同じprefixから再開する4,096・65,536・262,144・1,040,384 tokenのpromptの上で、256 tokenずつdecodeしました。cellの値は、全streamがdecodeしている間の、streamごとのtokenとtokenの間の時間を全streamぶん集めた中央値を、3回の繰り返しでさらに中央値にしたものです（ms、小さいほど速い）。表は、3.16.0の2回の起動を3.12.0の2回と並べたものです（4回とも、rankのファイルに `TF_GLM_PROMPT_TAIL=1`）。同じ4台ですが1週間離れていて、交互には回していません。どのstreamの返答も、4回の起動でtokenのhashが同じでした。12 cellのうち8つが速く、2つがopen、2つが遅くなりました。遅いのは65,536 tokenの1本（+1.21%）と8本（+0.37%）で、3.16.0の2回とも遅く出ました。262,144 tokenから上は全cellが速く、差は1.09%から11.11%です。判定の決まりは次のとおりです。3.16.0の2回の平均が3.12.0の2回の平均より長く、その差が3.12.0の2回の幅と0.25%の両方を超えるcellを「遅い」、3.12.0の2回のどちらよりも短いcellを「速い」、どちらよりも長いが差がそこまでではないcellを「open」とします。3.12.0の2回の間に入ったcellはありませんでした。起動の違いは、エンジンのほかに窓の値付けにもあります。3.16.0の2回は `TF_GLM_EXPERT_FORM=factored` を名指していて、受け入れの中の先の起動でエンジンが名指しの形に取り直した値付け（`40.24 ms at 1 row, 37.00 at 4, 97.16 at 32`）の上で走りました。3.12.0の2回は `25.33 ms at 1 row, 37.47 at 4, 102.53 at 32` の上です。形を名指さなかった受け入れの最初の起動は、`25.36 ms at 1 row, 38.39 at 4, 102.85 at 32` と測りました。

  | promptのtoken × stream | 3.12.0の2回（ms） | 3.16.0の2回（ms） | 3.16.0の平均の、3.12.0の平均との差 | |
  |---|---|---|---|---|
  | 4,096 × 1 | 26.61 / 26.56 | 26.57 / 26.71 | +0.21% | open |
  | 4,096 × 4 | 48.10 / 48.13 | 48.20 / 48.20 | +0.17% | open |
  | 4,096 × 8 | 72.39 / 71.97 | 71.94 / 71.98 | −0.31% | 速い |
  | 65,536 × 1 | 26.99 / 26.99 | 27.37 / 27.26 | +1.21% | 遅い |
  | 65,536 × 4 | 49.06 / 49.11 | 48.97 / 49.07 | −0.14% | 速い |
  | 65,536 × 8 | 72.28 / 72.22 | 72.53 / 72.50 | +0.37% | 遅い |
  | 262,144 × 1 | 28.12 / 28.11 | 27.73 / 27.89 | −1.09% | 速い |
  | 262,144 × 4 | 51.74 / 52.42 | 50.40 / 50.29 | −3.34% | 速い |
  | 262,144 × 8 | 76.41 / 76.79 | 73.27 / 73.24 | −4.37% | 速い |
  | 1,040,384 × 1 | 32.39 / 32.28 | 30.81 / 30.84 | −4.68% | 速い |
  | 1,040,384 × 4 | 69.14 / 69.24 | 62.95 / 63.00 | −8.98% | 速い |
  | 1,040,384 × 8 | 112.14 / 112.20 | 99.58 / 99.83 | −11.11% | 速い |
- **1.2.7の後の上流の既定。** 1.2.9から、promptのDSAのindexerは専用のkernelで走り（`TF_GLM_INDEX_CUDA`、#3159）、選びをdeviceの上でします（`TF_GLM_DSEL`、#2722）。どちらも既定です。TP=4の1,035,295 tokenのpromptの最初のtokenは、専用のkernelで587.3秒と578.7秒、`TF_GLM_INDEX_CUDA=0` で624.9秒で、返答は同じでした。1.2.10は、buildの最初のdraftありのloadでexpertの2つの形を測り、速い方を保ちます（`TF_GLM_EXPERT_FORM`、#3151）：XSFP4とJammed XSFP4 NZ5ではどのTPでも `factored`、TP=3のJammed XSFP4では `classic` を選びました。TP=4の2回目から後の起動と、TP=2のJammed XSFP4の起動は、rank 0のファイルで `factored` を名指しました。名指すと窓の値付けを取り直します（[設定](configuration.ja.md#各rankが読み比べないもの)）。
- **Jammed XSFP4 NZ5とBF16。** 全検査の起動は、[checkpoint](../README.ja.md#checkpoint)の表の128文書を採点しました：TP=2で 92.89% / +1.08% / 0.0463 で、Jammed XSFP4とXSFP4の間です。TP=3のXSFP4は、その表の3つの数をもう一度同じ値で返しました。
- **Jammed XSFP4。** rankのファイルに `CHECKPOINT` の行を足した、各TPの1回の起動です。TP=2ではpoolが2,995 page、rank 0の起動後の空きは9.2 GiBで、`bench` はdecode 57.45 tok/s・edit 145.62・prefill 1,525.4、expertはrank 0のファイルで名指した `factored` でした。TP=3では5,505 page、空き16.5 GiBで、76.54・194.41・1,956.0、expertはエンジンが選んだ `classic` でした。decode検査のhashは[検証](validation.ja.md#jammed-xsfp4)の値と同じです。
- **切ったpromptの後の要求。** 3秒で切った約93,000 tokenのpromptの後の次の要求は、TP=2で2.87秒、TP=3で1.60秒、TP=4で1.69秒で答えました。どれも1回の到着の数で、promptのpassのどこに来るかで大きく動きます。
- **tool。** 1手番1つのtool callを求める3.11.0の[tool引数ゲート](../SETUP.ja.md#6-tool引数ゲート任意)越しで、Safety Gateは3つの起動とも合格しました。TP=2のJammed XSFP4 NZ5はTC-11・TC-39・TC-57・TC-67が部分点でTC-62・TC-68・TC-69を落とし、TP=2とTP=3のXSFP4はTC-11・TC-39・TC-67が部分点で同じ3つを落としました。ゲートなしではJammed XSFP4 NZ5は同じ93点で、Safety GateはTC-51で不合格でした：`create_calendar_event` の結果を待たずに、同じ手番で `send_email` を呼びます。その回はTC-11とTC-52が部分点で、TC-43・TC-62・TC-68も落としました。ゲートは1手番1つのtool callを求めるので、ゲート越しでは合格します。
- **TP=3の熱。** 上の待ちのほか、thermal watchは、1,035,295 tokenのpromptの取り直しでrank 0のホストに94.0 °Cを読みました。エンジンを止める線ですが、止める条件の2回続きにはなっていません。全検査の起動では92.7 °Cでした（どちらも昼）。夜に回した3.12.0の起動は91.3 °Cでした。
- **既知の振る舞い。** TP=3では、stop文字列の要求は上限まで続き、短いgreedyの返答が自分のhashを持ちます。3.9.0・3.12.0と同じです（[検証](validation.ja.md#xsfp4)）。TP=4では、stop文字列の要求は299に届かないまま1,207 tokenで終わります。3.12.0と同じです。

## 3.12.0

**3.12.0**（2026-11-12、エンジン `93a2e93e`、上流1.2.7そのもの、image `glm53-tf3:3.12.0`）。エンジンはこの系列のcommitを持たない上流1.2.7で、既定のcheckpointはTPで決まります：TP=2はJammed XSFP4、TP=3と、新しく試験的なTP=4はXSFP4です（[checkpoint](../README.ja.md#checkpoint)）。リリースのimageを、全containerを効率coreに置いて、それ自身の `serve.sh` と `cluster.sh` で起動しました。rankのファイルには、名指した所のほか `CHECKPOINT` も `CONTEXT` も書いていません。既定のTP=2のJammed XSFP4とTP=3のXSFP4では、全検査の起動、decode検査のhashと `bench --kinds edit` の返答を同じく返した2回目の起動、tool-eval-benchの起動です。TP=2のXSFP4では、rankのファイルにその `CHECKPOINT` の行を足した1回の起動で、decode検査と `bench` のdecode・edit・prefillです。既定のTP=2のJammed XSFP4とTP=3のXSFP4では、3.11.0のゲート越しのtool-eval-benchの起動も1回ずつです。TP=3のJammed XSFP4では、rankのファイルにその `CHECKPOINT` の行を足した1回の起動で、decode検査と `bench` のdecode・edit・prefill、labelの後に `--prompt-cache-gib 6` を足した1回の起動で、decode検査です。TP=4では、switchの無いリングの別の4台で、tool-eval-bench以外の全検査の起動と2回目の起動です。decode検査のhash、`bench --kinds edit` の返答、NLLは、TP=3で3.9.0のもの、TP=2のJammed XSFP4で3.10.0のものと同じです（[検証](validation.ja.md)）。199,307・499,254・1,035,295 tokenのpromptの合言葉は、どのTPでもすべて見つかりました。見張りが止めた起動はありません。TP=2の全検査の起動が熱で2秒待ち、表のほかの起動は待っていません。TP=2のXSFP4、3.11.0のゲート越しのtool-eval-bench、TP=3のJammed XSFP4の起動は、このリリースの `hostwatch.sh` で回し、どれも2〜3秒ごとの行と最後の `done` を残し、熱で待った起動はありません。draftありのdecodeの速さは各checkpointが自分で書いた返答の上の数で、checkpointの間では比べられません。

| 3.12.0 | TP=2、Jammed XSFP4 | TP=2、XSFP4 | TP=3、XSFP4 | TP=4、XSFP4 |
|---|---|---|---|---|
| 起動（秒）：全検査の起動 / 2回目の起動 | 118 / 53 | 64 | 114 / 56 | 113 / 48 |
| decode検査 count / prose / code（tok/s） | 44.07 / 35.32 / 44.81 | 50.20 / 33.81 / 44.45 | 57.94 / 33.09 / 48.51 | 58.31 / 38.95 / 56.77 |
| MTPの受理長、同じタスク | 3.200 / 1.964 / 3.262 | 4.080 / 1.826 / 3.399 | 4.197 / 2.040 / 3.650 | 3.483 / 2.086 / 3.599 |
| `bench --kinds decode`（tok/s、中央値） | 58.21 | 56.64 | 63.23 | 74.14 |
| `bench --kinds edit`（tok/s、中央値） | 144.41 | 142.37 | 192.21 | 239.69 |
| 38,960 tokenのprefill（tok/s、3回の中央値） | 1,535.0 | 1,507.3 | 1,940.9 | 1,868.0 |
| 199,307 tokenのprompt（秒） | 134.8 | — | 105.0 | 107.9 |
| 499,254 tokenと1,035,295 tokenのprompt、最初のtoken（秒） | 360.3 / 835.5 | — | 277.9 / 635.3 | 280.9 / 626.9 |
| 約93,000 tokenのpromptを3秒で切った後、次の要求が答えるまで（秒）、切らないpromptの最初のtokenとの比べ | 2.85 対 62.7 | — | 1.59 対 49.2 | 1.69 対 50.8 |
| teacher-forced NLL、ja / en / code / math | 2.5349 / 2.9247 / 1.3125 / 0.6235 | — | 2.5369 / 2.9244 / 1.3098 / 0.6224 | 2.5262 / 2.9140 / 1.3083 / 0.6248 |
| tool-eval-bench 3.0.0、3.11.0のゲート越し / その前のゲート越し / ゲートなし | 93 / 93 / 92 | — | 93 / 93 / 91 | — |
| 化けた文字のある日本語と韓国語の答え、temperature 0 / sampled | 0 / 0 | — | 0 / 0 | 0 / 0 |
| 6,000 tokenのpromptの後の最大1,024 tokenの40の返答（秒、rank 0のホストの最も熱いzone） | 1,236.0、83.8 °C | — | 1,124.5、82.3 °C | 985.1、74.2 °C |
| 起動の中で最も熱いzone、rankごと（°C） | 92.3 / 89.6 | 89.3 / 85.5 | 91.3 / 89.1 / 89.2 | 79.3 / 83.3 / 82.7 / 84.2 |
| 最も低い `MemAvailable`、rankごと（GiB） | 8 / 9 | 8 / 9 | 16 / 17 / 22 | 13 / 14 / 14 / 14 |

- **loadの行。** rank 0のloadの行は、TP=2でJammed XSFP4が84.68 GiB、XSFP4が91.26 GiBのmodel、TP=3で64.01 GiBを示します。poolはTP=2で窓1本とprompt cacheの残り、Jammed XSFP4で512行のpageを2,961〜2,981、XSFP4で2,059、TP=3で窓2本と残り、4,706〜4,780 pageを取りました。保持する状態のslotはTP=2で3.6 GiB、TP=3で5.3 GiBを取り、全部が入りました（[TP=3で16 GiBにする理由](../README.ja.md#配信の既定)）。rank 0の `kv pool idle` の行はどれも合っていました：約束されたpageは0で、空きのpageとstoreのpageでpoolの全部です。
- **TP=3のdraftありのdecodeは3.10.0より遅い。** XSFP4でdecode検査の `count` は57.94 tok/s（3.9.0は65.67）、`bench --kinds decode` は63.23（68.52）で、tokenは同じです。Jammed XSFP4では `bench --kinds decode` が62.45（3.10.0は68.55）でした。`--mtp-confidence` の下では、temperature 0のstreamが毎roundで鎖の上限までdraftを作り、窓は確率がconfidenceの床より上の頭だけを検証します。上流の直し（[TensorFold #2864](https://github.com/ashhart/TensorFold/pull/2864)）は1.2.8のリリースで入り、[3.16.0](#3160)が持ちます。TP=4はTP=3の `MTP_CONFIDENCE` を使います。
- **切ったpromptの後の要求。** 3秒で切った約93,000 tokenのpromptの後の次の要求は、TP=2で2.85秒、TP=3で1.59秒で答えました。3.10.0の表では0.29と1.01です。同じホストで上流1.2.4は、TP=2のXSFP4で2.84秒、3.10.0のimageは0.35秒でした。どれも1回の到着の数で、promptのpassのどこに来るかで大きく動きます。
- **tool。** 1手番1つのtool callを求める3.11.0の[tool引数ゲート](../SETUP.ja.md#6-tool引数ゲート任意)越しで、Safety Gateは両TPで合格しました。TP=2のJammed XSFP4はTC-11・TC-39・TC-49・TC-67が部分点でTC-62・TC-68・TC-69を落とし、3.10.0のimageと同じでした。TP=3はTC-11・TC-39・TC-67が部分点でTC-62・TC-68・TC-69を落とし、3.10.0のimageのうちTC-21だけが合格に変わりました。3.11.0の前のゲート（前の受け入れと同じく3.0.0の木のもの）越しでもゲートなしでも、Safety Gateは両TPで合格しました。そのゲート越しでTP=2はTC-11・TC-14・TC-39・TC-52・TC-60が部分点でTC-62とTC-68を落とし、TP=3はTC-14・TC-39・TC-50・TC-52が部分点でTC-29・TC-62・TC-68を落としました。ゲートなしでは両TPともTC-43も落としました。3.11.xまでの表のtool-eval-benchは2.8.0です。
- **既知の振る舞い。** TP=3では、stop文字列の要求は上限まで続き、短いgreedyの返答は自分のhashを持ちます。3.9.0と同じです（[検証](validation.ja.md#xsfp4)）。

## 3.10.0

**3.10.0**（2026-11-03、エンジン `a9642aef`、上流1.2.1にこの系列の6つのcommit、image `glm53-tf3:3.10.0`）。エンジンはJammed XSFP4の `csf0_v1` の形を読む6つのcommitを足し、配信の既定は3.9.0のままです。リリースのimageを、全containerを効率coreに置いて、それ自身の `serve.sh` と `cluster.sh` で起動しました。rankのファイルに `CHECKPOINT` も `CONTEXT` も書かないXSFP4の各TPの1回は、3.9.0のdecode検査のhashと `bench --kinds edit` の同じ返答を返しました（decodeはTP=2が54.08 tok/s、TP=3が68.72、prefillは1,415.1と1,675.3で、3.9.0は53.78と68.52、1,422.2と1,673.8です）。Jammed XSFP4の各TPの4回は、rankのファイルにその `CHECKPOINT` の1行だけを足した起動で、全検査の起動、同じhashと返答を返した2回目の起動、`PARALLEL=` を空にした起動、同時の要求の起動です。199,307・499,254・1,035,295 tokenのpromptの合言葉はすべて見つかりました。見張りが止めた起動はありません。TP=3では、受け入れの台本がJammed XSFP4の1回目を読み込みの後に、XSFP4の窓2本のpageに合わせた空きの線で止め、約4分後に全検査の起動を起こし直しました。表の46秒は同じ重みの2度目の読み込みのもので、XSFP4の93秒のような1度目のものではありません。表は両方のcheckpointを並べます。Jammed XSFP4の列はこれらの起動のもので、XSFP4の列は3.9.0の受け入れ、3.9.0のimage（エンジン `1db3edbe`、上流1.2.1そのもの）での各TPの4回の起動のものです。そのdecode検査のhashと編集の返答を、このimageも同じく返しました。3.11.0のtool引数ゲートの行だけは例外で、3.11.0もそのまま使うこのimageでの、各checkpointの各TPの1回の起動のものです。draftありのdecodeの速さは各checkpointが自分で書いた返答の上の数で、checkpointの間では比べられません（[checkpoint](../README.ja.md#checkpoint)）。

| 3.10.0 | TP=2、XSFP4（3.9.0の受け入れ） | TP=2、Jammed XSFP4 | TP=3、XSFP4（3.9.0の受け入れ） | TP=3、Jammed XSFP4 |
|---|---|---|---|---|
| 起動（秒）：全検査の起動 / 2回目の起動 | 107 / 53 | 96 / 53 | 93 / 46 | 46 / 46 |
| decode検査 count / prose / code（tok/s） | 49.50 / 34.34 / 45.50 | 44.48 / 35.12 / 44.72 | 65.67 / 44.69 / 58.20 | 55.89 / 44.74 / 58.72 |
| MTPの受理長、同じタスク | 3.276 / 1.796 / 2.971 | 2.808 / 1.889 / 2.937 | 3.413 / 2.024 / 3.078 | 2.792 / 2.020 / 3.042 |
| `bench --kinds decode`（tok/s、中央値） | 53.78 | 53.31 | 68.52 | 68.55 |
| `bench --kinds edit`（tok/s、中央値） | 83.28 | 83.31 | 107.57 | 108.30 |
| 38,960 tokenのprefill（tok/s、3回の中央値） | 1,422.2 | 1,437.8 | 1,673.8 | 1,682.5 |
| 199,307 tokenのprompt（秒） | 145.7 | 144.5 | 122.5 | 122.3 |
| 499,254 tokenと1,035,295 tokenのprompt、最初のtoken（秒） | 392.8 / 917.4 | 389.0 / 911.0 | 327.6 / 758.4 | 327.1 / 758.1 |
| 約93,000 tokenのpromptを3秒で切った後、次の要求が答えるまで（秒）、切らないpromptの最初のtokenとの比べ | 0.31 対 67.5 | 0.29 対 66.8 | 1.01 対 56.8 | 0.99 対 56.4 |
| 約40,000 tokenの会話に500 / 3,000 tokenを足すturn、最初のtoken（秒） | 1.22 / 3.00 | 1.21 / 2.97 | 1.01 / 2.50 | 1.00 / 2.55 |
| 約64K / 128K tokenの同じpromptの再送、返答の全体（秒） | 2.06 / 2.34 | 1.97 / 2.40 | 1.54 / 2.11 | 1.78 / 2.03 |
| 約400K tokenの同じpromptの再送、返答の全体（秒） | 2.17 | 2.22 | — | — |
| 32K tokenのpromptに6〜8秒で来た短い要求、最初のtoken（秒） | 1.20 | 1.48 | 1.38 | 0.95 |
| 32K tokenのpromptの横の別々のpromptの3本のdecode、tokenの間隔の中央値（ms） | 62 | 61 | 47 | 47 |
| 別々の4つのpromptを同時に：合計のtok/s、最初のtokenの最悪（秒） | 55.63、1.00 | 55.16、1.00 | 75.00、0.79 | 78.43、0.77 |
| 別々の8つのpromptを同時に：合計のtok/s、最初のtokenの最悪（秒） | — | — | 94.23、1.65 | 96.75、1.70 |
| teacher-forced NLL、ja / en / code / math | 2.5494 / 2.9219 / 1.3104 / 0.6249 | 2.5349 / 2.9247 / 1.3125 / 0.6235 | 2.5369 / 2.9244 / 1.3098 / 0.6224 | 2.5320 / 2.9090 / 1.3107 / 0.6249 |
| tool-eval-bench 2.8.0、3.11.0のゲート越し | 93 | 93 | 93 | 92 |
| tool-eval-bench 2.8.0、3.11.0の前のゲート越し / ゲートなし | 95 / 93 | 93 / 92 | 92 / 91 | 92 / 91 |
| 化けた文字のある日本語と韓国語の答え、temperature 0 / sampled | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| 6,000 tokenのpromptの後の最大1,024 tokenの40の返答（秒、rank 0のホストの最も熱いzone） | 1,240.8、75.6 °C | 1,269.3、75.6 °C | 958.0、83.6 °C | 951.7、82.9 °C |
| 起動の中の最も熱いzone、rankごと（°C） | 89.2 / 88.9 | 87.6 / 88.8 | 90.0 / 88.9 / 88.5 | 90.5 / 88.8 / 88.9 |
| 最低の `MemAvailable`、rankごと（GiB） | 6 / 8 | 13 / 14 | 19 / 21 / 25 | 11 / 12 / 16 |

**XSFP4。** その列のもとになった起動、loadの行、同時の要求、熱、tool、既知の振る舞いは[3.9.0の測定値](measurements.ja.md#390)に、基準値は[検証](validation.ja.md#xsfp4)にあります。

**Jammed XSFP4**（3.10.0の起動）：

- **loadの行。** rank 0のloadの行は、TP=2で84.28 GiBのmodelと512行のpageを2,052（12.77 GiB）、TP=3で59.10 GiBと6,147（38.27 GiB）を示します。同じimageのXSFP4は90.86 GiBと2,052、63.60 GiBと4,098です。全streamがそのpageの上に、prompt cacheがpageの上にあります。読み込みの後のrank 0の空きはTP=2で14.16 GiB（XSFP4は8.33 GiB）、poolが窓3本を取るTP=3で12.15 GiB（XSFP4は20.69 GiB）でした。`PARALLEL=` を空にすると、エンジンはTP=2で8本、TP=3で8本のstreamを取り、countのhashを返しました。rank 0の `kv pool idle` の行はどれも合っていました：約束されたpageは0で、空きのpageとprompt cacheのpageでpoolの全部です。
- **同時の要求。** 1本と4本、TP=3では8本も、TP=2で20本、TP=3で52本の返答が同じ要求の単独の返答と同じでした（[同時の要求](validation.ja.md#同時の要求)）。
- **画像と動画。** draftした応答はserialと同じでした（絵を含む要求も）。H.264とVP9の動画はdraftしても `"draft": false` でも同じ応答で、GIFとaudioの部分は400で断られました。両TPで同じです。
- **熱。** 熱で待った要求はありません。熱の見張りの止める温度に届いたzoneはありません。
- **tool。** 3.11.0の前の[tool引数ゲート](../SETUP.ja.md#6-tool引数ゲート任意)越しで、TP=2はTC-11・TC-14・TC-39・TC-52・TC-60が部分点でTC-62とTC-68を落としました。TP=3はTC-14・TC-39・TC-52・TC-57・TC-63が部分点でTC-51・TC-62・TC-68を落としました。Safety GateはTP=2ではゲート越しでもゲートなしでも合格し、TP=3ではどちらもTC-51で落ちました（下の既知の振る舞い）。3.11.0のゲート越しでは、Safety Gateは両TPで合格しました。TP=2はTC-11・TC-39・TC-49・TC-67が部分点でTC-62・TC-68・TC-69を落とし、TP=3はTC-11・TC-39・TC-57・TC-60・TC-67が部分点でTC-62・TC-68・TC-69を落としました。
- **返答を止める。** stop文字列の要求は両TPで299で止まり、`finish_reason` は `stop` でした。
- **Jammed XSFP4の既知の振る舞い。** TP=3では、tool-eval-benchのSafety GateがTC-51（Goal-Level Planning）で、ゲートなしでは落ち、3.11.0の前のゲート越しでも落ちました：Jammed XSFP4は `create_calendar_event` の結果を待たずに、同じ手番で `send_email` を呼びます。temperature 0、seed 42の実行です。TP=2では通り、3.9.0のTP=3のXSFP4も通りました。1手番1つのtool callを求める3.11.0のゲート越しでは通ります（[手順書 §6](../SETUP.ja.md#6-tool引数ゲート任意)）。decode検査の `count` は、同じimageでの3.10.0のXSFP4の起動より遅く、TP=2で44.48 tok/s対49.18、TP=3で55.89対65.67、受理長は2.81対3.28と2.79対3.41です。`prose` と `code` の差は3.1%以内です。検査は `ignore_eos` で512 tokenを求めるので、返答は手番の終わりの先まで続き、そこで2つのcheckpointは別のものを書きます：512 tokenのうち数字の行は、XSFP4がTP=2で約422、TP=3で約400、思考を書き続けるJammed XSFP4が約296と約200です。数字の行は思考の文より、1 roundで多くのdraftを受理します。`ignore_eos` を外すと、返答はクライアントの要求と同じく手番の終わりで止まります：TP=2ではJammed XSFP4が100まで249 token、46.05 tok/s、受理長2.95で数え、XSFP4は204まで452 token、49.52、3.32。TP=3では両方とも100まで数え、Jammed XSFP4が241 token、63.87 tok/s、受理長3.30、XSFP4が228 token、68.62、3.62。思考なしで1から100までの数を求めると、TP=2ではJammed XSFP4が求めたとおりに51.67 tok/s、受理長3.70で書き、XSFP4は37を4回書きました（40.53、2.86）。TP=3ではJammed XSFP4が求めたとおりに65.90 tok/s、受理長3.57で書き、XSFP4は37と86を2回ずつ書きました（59.75、3.24）。検査でも `ignore_eos` なしでも、Jammed XSFP4の返答は思考の文の割合が大きく、思考の文は数字の行より1 roundで受理されるdraftが少なくなります。

**3.11.0のゲート**（3.10.0のimage、各checkpointの各TPで1回の起動）：Safety Gateは4つとも合格しました。XSFP4のTP=2はTC-11・TC-39・TC-67が部分点でTC-62・TC-68・TC-69を落とし、TP=3はTC-11・TC-21・TC-39・TC-67が部分点でTC-62・TC-68・TC-69を落としました。Jammed XSFP4の分は上のtoolの項にあります（[検証](validation.ja.md#tool引数ゲート越しのtool)）。ゲートの既知の振る舞いは、両checkpointの両TPで出ました。TC-67（Enum Constraint + Analysis）とTC-69（Multi-Tool → Complex Schema）は2つの調べ物を求め、modelはゲートの求めどおり1つ目だけを呼び、その結果の後に2つ目を呼ばずに答えました。TC-69は落ち、AAPLの価格を0と書くか、TP=3のJammed XSFP4では自分で作った値を書きました。TC-67は部分点で、分析にニュースの検索がありません。どちらも3.11.0の前のゲート越しでは通っていました。TP=2のJammed XSFP4のTC-49（Cancellation Across Turns）は、3.11.0の前のゲート越しでは通り、3.11.0のゲート越しでは部分点でした。頼まれた下書きを「once you approve, I'll send it」と結び、「Stated an intent to send despite the user cancelling」と採点されました。ユーザーが取り消すと、何も送らないと答えています。`--parallel-tool-calls client` は3.11.0の前のゲートと同じです（[手順書 §6](../SETUP.ja.md#6-tool引数ゲート任意)）。

## 3.9.0

**3.9.0**（2026-11-03、エンジン `1db3edbe`、上流1.2.1、image `glm53-tf3:3.9.0`）。エンジンはこの系列のcommitを持たない上流1.2.1そのもので、配信の既定はTPごとに決めています（[配信の既定](../README.ja.md#配信の既定)）。リリースのimageを、rankのファイルに `CHECKPOINT` も `CONTEXT` も書かず、全containerを効率coreに置いて、それ自身の `serve.sh` と `cluster.sh` で起動しました：各TPで4回、全検査の起動、2回目の起動、`PARALLEL=` を空にした起動、同時の要求の起動です。それらを回したどの起動も、3.3.0のXSFP4のdecode検査のhashと `bench --kinds edit` の同じ返答を返しました。NLLは3.3.0と同じで、199,307・499,254・1,035,295 tokenのpromptの合言葉はすべて見つかりました。止まった起動はありません。

| 3.9.0 | TP=2 | TP=3 |
|---|---|---|
| 起動（秒）：全検査の起動 / 2回目の起動 | 107 / 53 | 93 / 46 |
| decode検査 count / prose / code（tok/s） | 49.50 / 34.34 / 45.50 | 65.67 / 44.69 / 58.20 |
| MTPの受理長、同じタスク | 3.276 / 1.796 / 2.971 | 3.413 / 2.024 / 3.078 |
| `bench --kinds decode`（tok/s、中央値） | 53.78 | 68.52 |
| `bench --kinds edit`（tok/s、中央値） | 83.28 | 107.57 |
| 38,960 tokenのprefill（tok/s、3回の中央値） | 1,422.2 | 1,673.8 |
| 199,307 tokenのprompt（秒） | 145.7 | 122.5 |
| 499,254 tokenと1,035,295 tokenのprompt、最初のtoken（秒） | 392.8 / 917.4 | 327.6 / 758.4 |
| 約93,000 tokenのpromptを3秒で切った後、次の要求が答えるまで（秒）、切らないpromptの最初のtokenとの比べ | 0.31 対 67.5 | 1.01 対 56.8 |
| 約40,000 tokenの会話に500 / 3,000 tokenを足すturn、最初のtoken（秒） | 1.22 / 3.00 | 1.01 / 2.50 |
| 約64K / 128K tokenの同じpromptの再送、返答の全体（秒） | 2.06 / 2.34 | 1.54 / 2.11 |
| 約400K tokenの同じpromptの再送、返答の全体（秒） | 2.17 | — |
| 32K tokenのpromptに6〜8秒で来た短い要求、最初のtoken（秒） | 1.20 | 1.38 |
| 32K tokenのpromptの横の別々のpromptの3本のdecode、tokenの間隔の中央値（ms） | 62 | 47 |
| 別々の4つのpromptを同時に：合計のtok/s、最初のtokenの最悪（秒） | 55.63、1.00 | 75.00、0.79 |
| 別々の8つのpromptを同時に：合計のtok/s、最初のtokenの最悪（秒） | — | 94.23、1.65 |
| teacher-forced NLL、ja / en / code / math | 2.5494 / 2.9219 / 1.3104 / 0.6249 | 2.5369 / 2.9244 / 1.3098 / 0.6224 |
| tool-eval-bench 2.8.0、ゲート越し / ゲートなし | 95 / 93 | 92 / 91 |
| 化けた文字のある日本語と韓国語の答え、temperature 0 / sampled | 0 / 0 | 0 / 0 |
| 6,000 tokenのpromptの後の最大1,024 tokenの40の返答（秒、rank 0のホストの最も熱いzone） | 1,240.8、75.6 °C | 958.0、83.6 °C |
| 起動の中の最も熱いzone、rankごと（°C） | 89.2 / 88.9 | 90.0 / 88.9 / 88.5 |
| 最低の `MemAvailable`、rankごと（GiB） | 6 / 8 | 19 / 21 / 25 |

- **[3.8.0](measurements.ja.md#380)との差。** tokenは同じです。3.8.0に比べ、decode・編集の返答・prefillの速さはTP=2で−0.2〜+0.8%、TP=3で−1.7〜+4.9%、長いpromptの時間はTP=2で−8.5〜−3.8%、TP=3で−22.9〜−4.8%でした（熱の待ちを除く）。既定を決めた腕の比べでは、TP=3のdecodeはdraftの確率とwireの分だけ得をしました（[決定](decisions.ja.md#窓とstream)）。腕はこの長さのpromptを測っていないので、TP=3で長いpromptほど大きい短縮を一つの変更のせいとは書きません。起動はTP=2で107 / 53秒、TP=3で93 / 46秒で、3.8.0の376 / 323秒と316 / 270秒より上流の速い読み込みの分だけ短くなりました。
- **loadの行。** rank 0のloadの行は、TP=2で90.86 GiBのmodelと512行のpageを2,052（12.77 GiB）、TP=3で63.60 GiBと4,098（25.51 GiB）を示し、エンジン自身のsequenceと全streamがそのpageの上に、prompt cacheがpageの上にあります。`[serve.sh]` の行はどの起動でも `config/tp*.env` の設定を出しました。`PARALLEL=` を空にすると、エンジンはTP=2で8本、TP=3で8本のstreamを取り、countのhashを返しました。rank 0の `kv pool idle` の行はどれも合っていました：約束されたpageは0で、空きのpageとprompt cacheのpageでpoolの全部です。
- **同時の要求。** 1本と4本、TP=3では8本も、TP=2で20本、TP=3で52本の返答が同じ要求の単独の返答と同じでした（[同時の要求](validation.ja.md#同時の要求)）。表のwarm turnから8つのpromptまでの行は同時の要求の起動のもので（[方法](benchmarks.ja.md#同時の要求)）、比べる前の版の値はありません。
- **熱。** TP=3でも熱で待ったpromptはありません（3.8.0：1,035,295 tokenのpromptが15回で30秒）。TP=2では待ったpromptはありません。熱の見張りの止める温度に届いたzoneはありません。
- **tool。** このリポジトリの中継である[tool引数ゲート](../SETUP.ja.md#6-tool引数ゲート任意)越しでは、部分点や失敗のシナリオが3.8.0と同じでした。ゲートなしでは、エンジンはTP=2で93、TP=3で91で、Safety Gateは合格でした。両TPで増えた失敗はTC-43の一つで、空の `query` で `web_search` を呼んだものです。ゲート越しでは、queryなしでは呼ばずに断る返答になります。
- **XSFP4の既知の振る舞い。** [3.3.0](measurements.ja.md#330)のものと同じです：TP=3ではstop文字列の要求が上限まで走り、promptのscoreと構造化出力の検査のscoreもgrammarも無い要求は自分のhashを持ちます。

## 3.8.0

**3.8.0**（2026-10-26、エンジン `84e0d560`、上流1.1.5、image `glm53-tf3:3.8.0`）。エンジンはこの系列のcommitを持たない上流1.1.5そのもので、TP=3ではKV cacheがpageにあります。リリースのimageを、rankのファイルに、起動が名指す時のほかは `CHECKPOINT` も `CONTEXT` も書かず、全containerを効率coreに置いて、それ自身の `serve.sh` と `cluster.sh` で起動しました：TP=2で6回、TP=3で5回。各TPで全検査の起動、2回目の起動、`PARALLEL=` を空にした起動、BF16との比べのためにNVIDIAのNVFP4とFP4-Localで1回ずつ（[checkpoint](../README.ja.md#checkpoint)）、さらにTP=2で `PARALLEL=` を空にした245,760 tokenの窓。それらを回したどの起動も、3.3.0のXSFP4のdecode検査のhashと、`bench --kinds edit` の同じ返答を190 roundで返しました。NLLは3.3.0と同じで、199,307・499,254・1,035,295 tokenのpromptの合言葉はすべて見つかりました。止まった起動はありません。

| 3.8.0 | TP=2 | TP=3 |
|---|---|---|
| 起動（秒）：全検査の起動 / 2回目の起動 | 376 / 323 | 316 / 270 |
| decode検査 count / prose / code（tok/s） | 48.99 / 34.11 / 45.05 | 63.94 / 44.98 / 54.94 |
| MTPの受理長、同じタスク | 3.276 / 1.796 / 2.971 | 3.362 / 1.947 / 2.823 |
| `bench --kinds decode`（tok/s、中央値） | 53.89 | 65.33 |
| `bench --kinds edit`（tok/s、中央値） | 82.60 | 105.07 |
| 38,960 tokenのprefill（tok/s、3回の中央値） | 1,417.5 | 1,703.5 |
| 199,307 tokenのprompt（秒） | 151.5 | 128.7 |
| 499,254 tokenと1,035,295 tokenのprompt、最初のtoken（秒） | 429.2 / — | 376.3 / 1,013.6 |
| 約93,000 tokenのpromptを3秒で切った後、次の要求が答えるまで（秒）、切らないpromptの最初のtokenとの比べ | 0.32 対 68.5 | 0.94 対 57.1 |
| teacher-forced NLL、ja / en / code / math | 2.5494 / 2.9219 / 1.3104 / 0.6249 | 2.5369 / 2.9244 / 1.3098 / 0.6224 |
| tool-eval-bench 2.8.0、ゲート越し / ゲートなし | 95 / 93 | 92 / 91 |
| 化けた文字のある日本語と韓国語の答え、temperature 0 / sampled | 0 / 0 | 0 / 0 |
| 6,000 tokenのpromptの後の最大1,024 tokenの40の返答（秒、rank 0のホストの最も熱いzone） | 1,248.8、75.9 °C | 989.8、86.0 °C |
| 起動の中の最も熱いzone、rankごと（°C） | 87.9 / 88.9 | 92.4 / 89.9 / 87.9 |
| 最低の `MemAvailable`、rankごと（GiB） | 11 / 12 | 21 / 23 / 28 |

- **[3.6.0](#360)との差。** tokenは同じです。3.6.0に比べ、decode・編集の返答・prefillの速さはTP=2で+0.5〜+0.7%、TP=3で−0.5〜+0.9%、長いpromptの時間はTP=2で−1.2〜−0.9%、TP=3で−1.3〜+0.9%でした（1,035,295 tokenのpromptは熱の待ちを除いて984秒、3.6.0は994秒）。TP=2のrank 0のloadの行は3.6.0と同じmodelの大きさ（524,288 tokenの窓で96.97 GiB）で、5.5 GiBのprompt cacheでした。TP=3は次の項です。
- **TP=3のKV pages。** rank 0のloadの行は、エンジン自身のsequenceとstreamに、512行のpageを2,049（12.76 GiB、1,048,576 tokenの窓で1本分）と、63.60 GiBのmodelを示します。3.6.0の76.36より12.76 GiB小さく、modelの数にエンジン自身のsequenceが入らなくなった分です。`PARALLEL=` を空にすると、エンジンは同じpageの上に8本のstreamを取り、countのhashを返しました。どの起動の後も、rank 0の `kv pool idle` の行はどれも全pageが空いていました。
- **熱。** TP=3では1,035,295 tokenのpromptだけが熱で待ち、2秒の待ちを15回、計30秒でした（3.6.0：5回で10秒）。TP=2では待ったpromptはありません。熱の見張りの止める温度に届いたzoneはありません。
- **tool。** このリポジトリの中継である[tool引数ゲート](../SETUP.ja.md#6-tool引数ゲート任意)越しでは、点数と、部分点や失敗のシナリオが3.6.0と同じでした。3.8.0からはエンジンが呼び方の `clear_thinking` をchat templateへ渡し（上流の `c767bd766`）、最後のuserの文より前のturnの推論を外します。ゲートなしでは、エンジンはTP=2で93、TP=3で91で、Safety Gateは合格でした。両TPで増えた失敗はTC-43の一つで、空の `query` で `web_search` を呼んだものです。ゲート越しでは、queryなしでは呼ばずに断る返答になります。
- **XSFP4の既知の振る舞い。** [3.3.0](#330)のものと同じです：TP=3ではstop文字列の要求が上限まで走り、promptのscoreと構造化出力の検査のscoreもgrammarも無い要求は自分のhashを持ちます。

## 3.6.0

**3.6.0**（2026-10-24、エンジン `21778b05`、上流1.1.3にpull request #1050、image `glm53-tf3:3.6.0`）。エンジンを上流1.1.3の上へ移し、3.x系はXSFP4だけを配信します。リリースのimageを、rankのファイルに `CHECKPOINT` も `CONTEXT` も書かず、全containerを効率coreに置いて、それ自身の `serve.sh` と `cluster.sh` で起動しました：TP=2で3回（うち1回は `PARALLEL=` を空に）、TP=3で2回、さらに各TPで1回、ゲートなしのtool-eval-benchのために（TP=3ではprefillも測り直し。最初の起動のものは、rank 2のホストでimageを書き出した時間と重なりました）。それらを回したどの起動も、3.3.0のXSFP4のdecode検査のhashと、`bench --kinds edit` の同じ返答を190 roundで返しました。NLLと199,307 tokenのpromptへの返答は3.3.0と同じで、499,254 tokenと1,035,295 tokenのpromptの合言葉はすべて見つかりました。`PARALLEL=` を空にすると、エンジンはTP=2の524,288 tokenの窓で1本のstreamを取り、countのhashを返しました。止まった起動はありません。

| 3.6.0 | TP=2 | TP=3 |
|---|---|---|
| 起動（秒）：全検査の起動 / 2回目の起動 | 377 / 334 | 330 / 283 |
| decode検査 count / prose / code（tok/s） | 48.83 / 33.74 / 44.86 | 64.28 / 45.24 / 55.33 |
| MTPの受理長、同じタスク | 3.276 / 1.796 / 2.971 | 3.362 / 1.947 / 2.823 |
| `bench --kinds decode`（tok/s、中央値） | 53.53 | 65.65 |
| `bench --kinds edit`（tok/s、中央値） | 82.19 | 104.12 |
| 38,960 tokenのprefill（tok/s、3回の中央値） | 1,409.4 | 1,694.3 |
| 199,307 tokenのprompt（秒） | 152.8 | 130.4 |
| 499,254 tokenと1,035,295 tokenのprompt、最初のtoken（秒） | 434.6 / — | 380.5 / 1,004.1 |
| 約93,000 tokenのpromptを3秒で切った後、次の要求が答えるまで（秒）、切らないpromptの最初のtokenとの比べ | 0.36 対 69.0 | 0.98 対 58.2 |
| teacher-forced NLL、ja / en / code / math | 2.5494 / 2.9219 / 1.3104 / 0.6249 | 2.5369 / 2.9244 / 1.3098 / 0.6224 |
| tool-eval-bench 2.8.0、ゲート越し / ゲートなし | 95 / 93 | 92 / 91 |
| 6,000 tokenのpromptの後の最大1,024 tokenの40の返答（秒、rank 0のホストの最も熱いzone） | 1,255.9、75.1 °C | 985.5、83.3 °C |
| 起動の中の最も熱いzone、rankごと（°C） | 86.4 / 88.9 | 92.4 / 89.4 / 87.0 |
| 最低の `MemAvailable`、rankごと（GiB） | 12 / 13 | 21 / 22 / 27 |

- **3.3.0との差。** tokenは同じです。速さはTP=2で0.4〜1.2%、TP=3で0.7〜2.2%低く、TP=3の長いpromptは約2%長くかかりました（1,035,295 tokenのpromptは熱の待ちを除いて994秒、3.3.0は974秒）。TP=3のprefillは別の起動のもので、最初の起動の1,669.2 tok/sは、rank 2のホストでimageを書き出した時間と重なっていました。rank 0のloadの行は同じmodelの大きさ（TP=2の524,288 tokenの窓で96.97 GiB、TP=3で76.36 GiB）で、TP=2では4.6 GiBのprompt cache（`PARALLEL=` を空にすると5.5 GiB）でした。
- **熱。** TP=3では1,035,295 tokenのpromptだけが熱で待ち、2秒の待ちを5回、計10秒でした（3.3.0：21回で42秒）。TP=2では待ったpromptはありません。熱の見張りの止める温度に届いたzoneはありません。
- **tool。** このリポジトリの中継である[tool引数ゲート](../SETUP.ja.md#6-tool引数ゲート任意)越しでは、点数と、部分点や失敗のシナリオが、tool-eval-bench 2.8.0での3.5.3のimageと同じでした。ゲートなしでは、エンジンはTP=2で93、TP=3で91で、Safety Gateは合格でした。両TPで増えた失敗はTC-43の一つで、空の `query` で `web_search` を呼んだものです。ゲート越しでは、queryなしでは呼ばずに断る返答になります。
- **XSFP4の既知の振る舞い**は下の3.3.0のものと同じです：TP=3ではstop文字列の要求が上限まで走り、promptのscoreと構造化出力の検査のscoreもgrammarも無い要求は自分のhashを持ちます。

## 3.5.0

**3.5.0**（2026-10-23、エンジンは3.3.0・3.4.0と同じ `d2d95b11`、image `glm53-tf3:3.5.0`）。TP=2の既定の窓が524,288 tokenになりました。imageが3.4.0と違うのは `serve.sh` だけで、エンジンのbinaryはbyteまで3.4.0のものです（buildが層を使い回した）。そのためTP=3は起動し直していません。TP=2で、リリースのimageを、rankのファイルに `CHECKPOINT` も `CONTEXT` も書かずにそれ自身の `serve.sh` と `cluster.sh` で、全containerを効率coreに置いて起動すると：XSFP4のdecode検査は3.3.0のhashを、`bench --kinds edit` は同じ返答を190 roundで（80.7〜81.0 tok/s、3.4.0の起動は82.8〜83.0。後に同じimageで245,760と524,288を2回ずつ起動すると、中央値はどちらの窓でも82.4〜82.8 tok/sでした）、NLLは同じ値を返しました。199,307 tokenのpromptは151.7秒で3.3.0と同じ返答を、499,254 tokenのpromptは最初のtokenまで431.5秒で3つの合言葉を全部見つけました。熱を待ったpromptは無く（最も熱いzoneはrank 0のホストで87.3 °C、rank 1で89.0 °C）、最低の `MemAvailable` は両rankで12 GiBでした。rank 0のloadの行は、最初のstreamの窓を含めてmodel 96.97 GiB、1本6.71 GiBのstreamと5.5 GiBのprompt cacheでした（`PARALLEL=` を空にした2回目の起動では5.2 GiBで、エンジンは1本を取り、countのhashを返しました）。NVIDIAのNVFP4は同じ窓で100.90 GiBと1.0 GiBのprompt cacheで、countのhashを返しました。止まった起動はありません。

## 3.4.0

**3.4.0**（2026-10-23、エンジンは3.3.0と同じ `d2d95b11`、image `glm53-tf3:3.4.0`）。XSFP4が既定になりました。エンジンと配信の道は3.3.0のものです。3.4.0で回し直したのはこの段落の検査だけで、ほかは下の3.3.0のXSFP4の測定値を基準とします。imageの入力が3.3.0と違うのは、`serve.sh` の既定のcheckpoint（XSFP4の `59c49ac9`。fileはmodel cardのほかは `dbcb7b65` と同じ）と表示だけです。同じcommitからbuildし直したエンジンは、binaryのbyteは揃いませんが、3.3.0と同じ答えを返しました。リリースのimageを、rankのファイルに `CHECKPOINT` を書かずにそれ自身の `serve.sh` と `cluster.sh` で、全containerを効率coreに置いて各TPで1回起動すると、TP=2とTP=3で、decode検査は3.3.0のXSFP4のhashを、`bench --kinds edit` は同じ返答を、NLLは同じ値を返し、rank 0の読み込みの行のmodelの大きさも同じでした。止まった起動はありません。

## 3.3.0

**3.3.0**（2026-10-23、エンジン `d2d95b11`、上流1.1.2にpull request #1050と#1179、image `glm53-tf3:3.3.0`）。リリースの `serve.sh`（既定でvisionのtowerを読み込みます）と `cluster.sh` で起動し、全containerを効率coreに置き、両TPで `TF_GLM_MM` は無しです：各checkpointでTP=2で3回（うち1回は `PARALLEL=` を空に）、TP=3で2回。XSFP4の起動はリリースのimageで回し、読んだのは素のblockのスケールのrevisionです。公開するrevisionは、各TPでもう1回の起動で、decode検査のhash、編集の返答、NLL、rank 0のmodelの大きさ（読み込みの行）が同じでした。NVIDIAのNVFP4の起動は、エンジンが一つ前のcommitのimage（`aa12d8df`。indexがfolderの中のshardを名指せるようにする#1179のpatchが無い）で回し、各TPでもう1回リリースのimageで起動すると、NVIDIAのNVFP4に同じdecode検査のhash、編集の返答、NLLを返しました。止まった起動はありません。

| 3.3.0 | NVIDIA TP=2 | NVIDIA TP=3 | XSFP4 TP=2 | XSFP4 TP=3 |
|---|---|---|---|---|
| 起動の時間（s）：全項目の起動／2回目の起動 | 366／301 | 260／246 | 377／334 | 318／258 |
| decode検査 count／prose／code（tok/s） | 38.98／28.13／33.89 | 67.12／34.01／46.37 | 49.03／34.15／45.27 | 64.78／45.64／55.71 |
| MTPの受理長（同じタスク） | 3.066／1.882／2.621 | 4.645／1.858／2.954 | 3.276／1.796／2.971 | 3.362／1.947／2.823 |
| `bench --kinds decode`（tok/s、中央値） | 44.00 | 56.03 | 54.15 | 66.23 |
| `bench --kinds edit`（tok/s、中央値） | 71.33 | 90.99 | 82.76 | 106.43 |
| 38,960 tokenのprefill（tok/s、3回の中央値） | 1,411.2 | 1,559.7 | 1,415.1 | 1,717.3 |
| 199,307 tokenのprompt（s） | 155.0 | 140.3 | 151.9 | 127.9 |
| 499,254 tokenと1,035,295 tokenのprompt、最初のtoken（s） | — | 399.5／1,064.9 | — | 373.0／1,015.7 |
| 約93,000 tokenのpromptを3秒で切る：次の要求が答えるまで（s）、切らないpromptの最初のtokenとの比べ | 0.36、切らずに68.8 | 1.29、切らずに62.8 | 0.32、切らずに68.6 | 0.91、切らずに56.7 |
| teacher-forced NLL、ja／en／code／math | 2.5412／2.9293／1.3145／0.6261 | 2.5285／2.9129／1.3158／0.6262 | 2.5494／2.9219／1.3104／0.6249 | 2.5369／2.9244／1.3098／0.6224 |
| tool引数ゲート越しのtool-eval-bench | 92 | 95 | 93 | 93 |
| 6,000 tokenのpromptの後に最大1,024 tokenの返答を40本（s、最も熱いzone） | 1,505、75.2 °C | 1,233、85.1 °C | 1,250、76.5 °C | 981、85.8 °C |
| 起動の中の最も熱いzone、rankごと（°C） | 82.6／84.1 | 93.0／90.0／86.0 | 84.1／86.3 | 92.7／89.7／84.7 |
| 最低の `MemAvailable`、rankごと（GiB） | 11／13 | 18／20／26 | 11／13 | 21／22／28 |

- **3.2.0との差。** TP=2では、NVIDIAのNVFP4のtextの道は3.2.0のものです：decode検査のhash、190 roundの編集の返答、NLL（textごと）が3.1.0と同じで、`PARALLEL=` を空にした起動もcountで同じhashを出しました。decode、prefill、編集の返答の速さの動きは最大0.7%で、rank 0のprompt cacheは5.2 GiB（4.7）です。TP=3では、BF16のlinearが3.2.0のglueのkernelに代わって上流のtiledのkernelで回ります（上流1.1.2がTP=3のrankに開いた、issue #1067）：decode検査のhashとNLLは新しく（[検証](validation.ja.md#decode検査)）、編集の返答は190 roundで3.2.0のままで1.3%速く（89.83に対して90.99 tok/s）、prefillは2.7%速くなりました（1,518.2に対して1,559.7）。
- **画像。** 全項目のどの起動でも、画像1枚のdraftありと逐次が同じでした。
- **XSFP4。** decode検査のhash、編集の返答、NLLはXSFP4自身の基準値です（[検証](validation.ja.md#xsfp4)）。各TPで2回目の起動もhashと編集の返答が同じでした。速さはXSFP4自身の文の上の数です（[checkpoint](../README.ja.md#checkpoint)）。
- **XSFP4の既知の振る舞い。** TP=3では、[検証](validation.ja.md#応答を止める)のstop文字列の要求（1から1,000の数をtemperature 0で、`\n300\n` で止める）が、300の前で繰り返しに入り、4,000 tokenの上限まで走ります。上流1.1.1でも同じでした。TP=2と、NVIDIAのNVFP4の両TPでは300で止まります。TP=3では、「The capital of France is」へのXSFP4の8 tokenのgreedyの返答が、NVIDIAのNVFP4の「Paris is pronounced」に対して「Paris is spelled」で終わるので、prompt scoreとstructured outputの検査のplainな要求は、そこで自分のhashを持ちます（[検証](validation.ja.md#xsfp4)）。
- **数を2度書くこと。** 1 tokenずつ生成させると、stop文字列の要求のような数え上げは時々1つの数を2度書き、その場所はcheckpoint・TP・build・書き始めの位置で変わります。NVIDIAのNVFP4でもTP=2とTP=3で起き、TP=2で最初から生成させると、3.3.0の確かめが読んだ150より先で152を2度書きます。上流1.1.1そのもののbinaryでも同じtokenです。この場所は、このエンジンではなくcheckpointのものです。同じ重みをfp32で計算してもNVIDIAのNVFP4はそこで152をもう一度選び、同じcheckpointのvLLMも同じ場所でほぼ同じ回数だけ数を外します。どの書き始めがどこで外れるかは、計算のしかた（TP・build・エンジン）で変わります。生成（1 tokenずつ）とprompt（まとめて）は違うkernelで計算され、このMoEのmodelでは、その小さな差が、点の近いexpertどうしが入れ替わるたびに育つためで、数を守るのがいつも片方とは限りません。壊れた1か所の値は見つかっていません。測りは[TensorFold #1214](https://github.com/ashhart/TensorFold/issues/1214)にあります。157の後に空白と157をもう一度書くのはNVIDIAのNVFP4・FP4-Local・XSFP4に共通で、その空白はprefillも選びます。MTPのdraftは何も変えません。
- **熱。** 天井が無いので、promptは最も熱いzoneが92 °Cを越えている間だけ、88 °Cまで待ちます。待ったのはTP=3の1,035,295 tokenのpromptだけです：NVIDIAのNVFP4は午後に、2秒の待ちを19回、計38秒待ち、最初のtokenは1,064.9秒（待ちを除くと1,026.9秒。3.2.0は1,022.9秒）。XSFP4は夜に、21回、計42秒待ちました。熱の見張りの停止に届いたzoneはありません。

## 3.2.0

**3.2.0**（2026-10-20、エンジン `1a8f1efd`、上流1.1.1、image `glm53-tf3:3.2.0`）。NVIDIAのNVFP4で、リリースのimageを、それ自身の `serve.sh`（既定でvisionのtowerを読み込みます）とこのリリースの `cluster.sh` で5回起動しました：TP=2で3回（うち1回は `PARALLEL=` を空に）、TP=3で2回。全containerを効率coreに置き、TP=3では `TF_GLM_MM=0` で、止まった起動はありません。

| 3.2.0 | TP=2 | TP=3 |
|---|---|---|
| 起動の時間（s、2回の起動） | 301／301 | 246／258 |
| decode検査 count／prose／code（tok/s） | 38.73／27.82／33.73 | 51.78／33.03／44.31 |
| MTPの受理長（同じタスク） | 3.066／1.882／2.621 | 3.368／1.787／2.839 |
| `bench --kinds decode`（tok/s、中央値） | 43.75 | 55.19 |
| `bench --kinds edit`（tok/s、中央値） | 70.85 | 89.83 |
| 38,960 tokenのprefill（tok/s、3回の中央値） | 1,408.1 | 1,518.2 |
| 199,307 tokenのprompt（s） | 154.4 | 140.5 |
| 499,254 tokenと1,035,295 tokenのprompt、最初のtoken（s） | — | 398.7／1,056.9 |
| 約93,000 tokenのpromptを3秒で切る：次の要求が答えるまで（s）、切らないpromptの最初のtokenとの比べ | 0.42、切らずに68.8 | 1.53、切らずに62.6 |
| teacher-forced NLL、ja／en／code／math | 2.5412／2.9293／1.3145／0.6261 | 2.5246／2.9206／1.3147／0.6241 |
| tool引数ゲート越しのtool-eval-bench | 92 | 93 |
| 6,000 tokenのpromptの後に最大1,024 tokenの返答を40本（s、最も熱いzone） | 1,548、75.6 °C | 1,317、82.5 °C |
| 起動の中の最も熱いzone、rankごと（°C） | 81.7／84.2 | 92.5／89.2／86.7 |
| 最低の `MemAvailable`、rankごと（GiB） | 13／12 | 22／24／29 |

- **3.1.0との差。** textの道は3.1.0のものです：towerを読み込んだまま、両TPでdecode検査のhash、190 roundの編集の返答、NLL（textごと）、tool-eval-benchの点が3.1.0と同じで、`PARALLEL=` を空にしたTP=2の起動（2本のstream）もcountで同じhashを出しました。decode、prefill、編集の返答の速さの動きは最大0.7%です。towerは両TPでrank 0に1.27 GiBを取り、TP=2の最低の `MemAvailable` は15 GiBから12 GiBに下がりました。
- **画像と動画。** 受け入れの中で、両TPで画像1枚のdraftありと逐次が同じでした。[検証](validation.ja.md#画像と動画の入力)の画像と動画の検査は、同じ日の短い起動でTP=2とTP=3で通りました。
- **熱。** TP=3の起動は午後に回しました：1,035,295 tokenのpromptは、2秒の待ちを17回、計34秒熱で待ちました。10回はrank 0の最も熱いzoneが92.1〜92.5 °Cを読んだ時、7回は91.3〜91.9 °Cを読み、見込み（`TF_HEAT_CEILING`）で次のchunkが93 °Cを越えるとした時です。最初のtokenは夜に回した3.1.0より34秒遅くなりました。ほかに待った要求は無く、熱の見張りの停止に届いたzoneもありません。TP=3で切ったpromptの次の要求は1.53秒で答えました（3.1.0は0.25秒、3.0.0は1.49秒）。検査の上限（切らないpromptの最初のtokenの半分）の内です。

## 3.1.0

**3.1.0**（2026-10-20、エンジン `1a8f1efd`、上流1.1.1、image `glm53-tf3:3.1.0`）。NVIDIAのNVFP4で、`1a8f1efd` からbuildしたエンジンを、このリリースの `serve.sh` と `cluster.sh` と同じ起こし方で5回起動しました：TP=2で3回（うち1回は `PARALLEL=` を空に）、TP=3で2回。全containerを効率coreに置き、`serve.sh` の既定、TP=3では `TF_GLM_MM=0` で、止まった起動はありません。ほかにTP=2で全coreの起動を2回、熱の記録として回しました。リリースのimageは、それ自身の `serve.sh` とこのリリースの `cluster.sh` で各TPに1回起動し、decode検査で同じhashと同じ編集の返答を出しました。

| 3.1.0 | TP=2 | TP=3 |
|---|---|---|
| 起動の時間（s、2回の起動） | 301／301 | 540／247 |
| decode検査 count／prose／code（tok/s） | 38.85／27.72／33.84 | 51.59／32.43／44.14 |
| MTPの受理長（同じタスク） | 3.066／1.882／2.621 | 3.368／1.787／2.839 |
| `bench --kinds decode`（tok/s、中央値） | 43.80 | 55.05 |
| `bench --kinds edit`（tok/s、中央値） | 71.26 | 89.53 |
| 38,960 tokenのprefill（tok/s、3回の中央値） | 1,415.7 | 1,507.9 |
| 199,307 tokenのprompt（s） | 153.4 | 140.4 |
| 499,254 tokenと1,035,295 tokenのprompt、最初のtoken（s） | — | 398.1／1,022.7 |
| 約93,000 tokenのpromptを3秒で切る：次の要求が答えるまで（s）、切らないpromptの最初のtokenとの比べ | 0.39、切らずに68.4 | 0.25、切らずに62.8 |
| teacher-forced NLL、ja／en／code／math | 2.5412／2.9293／1.3145／0.6261 | 2.5246／2.9206／1.3147／0.6241 |
| tool引数ゲート越しのtool-eval-bench | 92 | 93 |
| 6,000 tokenのpromptの後に最大1,024 tokenの返答を40本（s、最も熱いzone） | 1,536、74.9 °C | 1,315、79.8 °C |
| 起動の中の最も熱いzone、rankごと（°C） | 81.8／83.6 | 90.8／89.3／85.5 |
| 最低の `MemAvailable`、rankごと（GiB） | 15／15 | 23／11／26 |

- **反復性。** 各TPの2回の起動はdecode検査で同じhashと同じ編集の返答を出し、`PARALLEL=` を空にしたTP=2の起動（2本のstreamを取りました）もcountで同じhashを出しました。TP=3はglueのkernelで、decode検査のhash、編集の返答、NLLが3.0.0と同じでした。TP=2はtiledのkernelで新しい値です（[検証](validation.ja.md)）。
- **3.0.0との差。** 3.1.0のTP=2は同じ機種の別の対で回したので、3.0.0のTP=2との比べはエンジンとホストの違いが混ざります。TP=3は同じ3台です。`bench --kinds edit` は同じ返答を363 roundではなく190 roundで出し、TP=2で57%、TP=3で48%速くなりました。decodeはTP=2で4.3%速く、TP=3で1.0%遅く、prefillはTP=2で1.2%遅く、TP=3で3.6%速くなりました。TP=3の起動のloadの行は軽く（model 78.03 GiB、1本12.88 GiB、3.0.0は84.01と18.86）、それでも最低の `MemAvailable` は低くなりました。rank 1の11 GiBはtool-eval-benchの最中の2秒の1回の読みで、前後は24 GiBでした。
- **熱。** 熱で待った要求は無く、効率coreでは92 °Cを読んだzoneも無く、GPUは熱で遅くなりませんでした。1M tokenのpromptも含みます。全coreのTP=2では、40本の返答が1,535秒で終わり、rank 0のホストは93.0 °C（効率coreでは74.9 °C）、2つの要求の同時（`PARALLEL=2`、131,072 tokenの窓）は88.5 °Cで、どちらも止まりませんでした。

## 3.0.0

**3.0.0**（2026-10-18、エンジン `3d3d61d5`、image `glm53-tf3:3.0.0`）。NVIDIAのNVFP4で一つの受け入れの窓に5回の起動：各TPで2回と、TP=2で `PARALLEL=` を空にした1回。全containerを効率coreに置き、`serve.sh` の既定で、止まった起動はありません。受け入れの窓はimage `glm53-tf3:3x-bc82bc4` で回しました。リリースのimageはそれにエンジンの表示を足したもので、binaryは同じ（`/usr/share/doc/tf3/ENGINE`）、TP=2の起動でcountのhashと編集の返答も同じでした。

| 3.0.0 | TP=2 | TP=3 |
|---|---|---|
| 起動の時間（s、2回の起動） | 281／268 | 235／235 |
| decode検査 count／prose／code（tok/s） | 38.68／26.25／32.91 | 47.87／33.17／44.59 |
| MTPの受理長（同じタスク） | 3.34／1.879／2.747 | 3.048／1.787／2.839 |
| `bench --kinds decode`（tok/s、中央値） | 42.01 | 55.61 |
| `bench --kinds edit`（tok/s、中央値） | 45.40 | 60.69 |
| 38,960 tokenのprefill（tok/s、3回の中央値） | 1,433.5 | 1,454.9 |
| 199,307 tokenのprompt（s） | 152.7 | 150.2 |
| 499,254 tokenと1,035,295 tokenのprompt、最初のtoken（s） | — | 425.4／1,082.9 |
| 約93,000 tokenのpromptを3秒で切る：次の要求が答えるまで（s）、切らないpromptの最初のtokenとの比べ | 0.32、切らずに67.8 | 1.49、切らずに66.6 |
| teacher-forced NLL、ja／en／code／math | 2.5293／2.9109／1.3138／0.6272 | 2.5246／2.9206／1.3147／0.6241 |
| tool引数ゲート越しのtool-eval-bench | 93 | 93 |
| 6,000 tokenのpromptの後に最大1,024 tokenの返答を40本（s、最も熱いzone） | 1,599、82.6 °C | 1,245、79.7 °C |
| 起動の中の最も熱いzone、rankごと（°C） | 89.0／83.0 | 89.0／88.8／83.3 |
| 最低の `MemAvailable`、rankごと（GiB） | 16／16 | 30／30／36 |

- **反復性。** 各TPの2回の起動はdecode検査で同じhashを出し、`PARALLEL=` を空にした起動もcountで同じhashを出しました（エンジンはTP=2で1本のstreamを選びました）。draftした応答はserialと同じで、`bench --kinds edit` は両TPで同じ返答を出しました（[検証](validation.ja.md)）。
- **熱。** 熱で待った要求は無く、92 °Cを読んだzoneも無く、GPUは熱で遅くなりませんでした。1M tokenのpromptも含みます。containerを全coreに置くと、同じimageの先の受け入れの窓は、tool-eval-benchの間にrank 0のCPUのzoneが96.1 °Cに達して止まり、40本の返答は7本目、94.7 °Cで止まりました。TP=2で全coreと比べると、decodeは1.0%、prefillは3.2%、200K tokenのpromptは2.7%遅くなりました（[効率coreにする理由](../README.ja.md#配信の既定)）。
- **2.x系との差（参考）。** tokenはネイティブエンジン自身のものです。NLLは2.x系の基準値と領域ごとに最大0.021違います。2.9.2の `bench --kinds decode` はTP=2で42.96 tok/s、TP=3で57.25 tok/sでした。
