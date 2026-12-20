# 設定（3.x）

[English](configuration.md) · [3.x系の概要](../README.ja.md) · [配備の手順書](../SETUP.ja.md) · [運用](operations.ja.md)

3.x系の配信が決める設定と、この系列が名指すか測ったエンジンの設定です：どこで決め、既定は何で、何をし、どのrankが読むか。エンジンはこれより多く（他の `TF_GLM_*` など）を読みますが、この系列は決めても測ってもいません。固定したcommitのsourceにあります。リリースが配信する値とその理由はREADMEの[配信の既定](../README.ja.md#配信の既定)にあり、この頁はその裏の目録です。エンジンの設定は、imageが固定するcommit（[`config/engine.lock.json`](../config/engine.lock.json)）のsourceから読んだものです。containerの中の `tensorfold-native serve --help` がflagを挙げます。

3.x系の受け入れは、ここの設定を全て既定のまま回しました。行が別の値を名指すところは、リリースの受け入れか記録した試しがその値も回しました（[リリースでの測定値](../README.ja.md#リリースでの測定値)、[前の版](measurements.ja.md)、[制限](../README.ja.md#制限)）。それ以外の値は受け入れの範囲の外で、行がsourceから読んだだけと書くことも同じです。

## 設定の置き場

| 場所 | 読むもの | 効くとき |
|---|---|---|
| [`config/tp2.env`・`config/tp3.env`・`config/tp4.env`](../config/) | `serve.sh`。rankのファイルより先に、全変数をexportしながら読む | 新しいimageで |
| rankのファイル、各ホストの `/work/rank.env`（[例](../examples/)） | `serve.sh`。全変数をexportしながら読むので、そこに書いた変数はどれもエンジンに届き、リリースのファイルの値に勝つ | そのrankの次の起動 |
| `serve.sh` の `TP RANK RANK_ENV` の後の引数。`cluster.sh` からはlabelの後の引数 | `tensorfold-native serve`。`serve.sh` 自身の引数の後ろに付く | 次の起動、全rankで |
| clusterのファイル、制御機の `state/cluster.env` | `cluster.sh` | 次のコマンド |
| `create_container.sh` の環境 | `create_container.sh` と `cpuset.sh` | containerを作るとき（coreは後から `docker update` で変えられる） |
| 道具のoptionと環境 | `v3/` から実行する `python -m glm53_tf <command>` | 実行のとき |
| [`config/`](../config/) | imageのbuildと道具 | 次のbuildか実行 |

`cluster.sh` はcheckoutのではなくimageの `serve.sh`（`/opt/glm53-tf3/serve.sh`）を走らせます：[`scripts/serve.sh`](../scripts/serve.sh) と、imageがその隣に持つ `config/tp2.env`・`config/tp3.env`・`config/tp4.env` の変更は、新しいimageでだけrankに届きます。

## rankのファイル

| 設定 | 既定 | 意味 | rank |
|---|---|---|---|
| `MASTER` | なし（必須） | ホストの間のリンク上のrank 0のアドレス。`serve.sh` がエンジンに `--master MASTER` と `NCCL_COMM_ID=MASTER:NCCL_PORT` を渡す | 全rankで同じ |
| `NCCL_PORT` | `29583` | `NCCL_COMM_ID` と `--master-port` のrank 0のport。rank 0のNCCLのbootstrapがここで待ち受ける。rankどうしの生存の線はその次のportを使う | 同じ |
| `TF_RANK_SECRET_FILE` | `/work/rank.key`。空の値は既定になる | rankどうしが共有する鍵（上流1.3.8、#3041）。複数のホストにまたがるrankは、他のどのbyteより先にこれを互いに示し、鍵の無いrankが他のホストにつなぐと起動を断る。ファイルが無いか、groupかotherのpermissionのbitが一つでもあると、`serve.sh` がエンジンの前で止まる（`chmod 600`。`0400` も通る）。エンジンは32 byte未満か4 KiBを超えるものも断る。1回作って全ホストに写す（[手順書 §4](../SETUP.ja.md#4-各ホストのcontainerとrankのファイル)）。`cluster.sh start` は、rankのファイルが別のファイルを名指さない全ホストで先に `WORK/rank.key` を確かめ、名指されたファイルは `serve.sh` に任せる | 全rank、全ホストで同じ中身 |
| `CONTEXT` | `1048576`。空の値は既定になる | 窓（`--context`） | 同じ。起動時に比べる |
| `PARALLEL` | TP=2で `4`、TP=3とTP=4で `8` | 同時にdecodeする要求（`--parallel`）。空の値は何も渡さず、エンジンは起動時の空きメモリが許すだけのstreamを取る（TP=2とTP=3で受け入れ済み。3.17.0と3.20.0の受け入れではTP=2で28本で、保持する状態の場所は3.17.0では残らず、3.20.0では1つ残った）。入らない数は起動時に断られる | rank 0。全rankのstreamを、rankのうち最も小さい余裕に合わせて決める |
| `TF_KV_SHARE` | TP=2で `16`、TP=3とTP=4で `32` | KVのpoolのpageの上のprompt cache：保持するpromptをpageのまま持ち、その先のstateをこの数まで、起動の計画のslotに1つずつ持つ。rank 0の読み込みの行がslotの数を言い、入る数が少ない時は、入る数と、`--prompt-cache-gib` で全部入るかを言う。1 streamあたり4 stateを下回ると、動いているstreamどうしが追い出し合うとエンジンが警告する。64を越える値は起動を止める。空の値か `0` はコピーのprompt cache（`--prompt-cache-gib`）に戻す。3.11.xまでは `TF_GLM_KV_SHARE` で、上流1.2.4のエンジンは起動時にこれを断る（#2211）。上流1.4.3から、終わったstreamのpromptの状態は、slotが使い直されるまでslotに残り、入らなければ入る一番大きい前の切れ目を残す（`TF_GLM_KEPT_SLOT`、#5682、既定でon。`0` か `1`、空の値は既定）。この設定があれば効くので、ここではどのTPでもon | 同じ |
| `TENSORFOLD_PREFILL_SHARE` | `0.7` | 他のstreamがdecodeしている間の、長いpromptの時間の取り分（[rank 0のserver](#rank-0のserver)）。空の値はエンジンの `1` のまま | rank 0 |
| `TF_GLM_CHUNK_SOLO` | 空 | `4096` は、他のstreamがdecodeしていない間、promptのpassを4,096行にする。そのpassの途中で来た要求はpassの終わりを待ち、全rankが広いprompt bufferを持つ。空の値か `2048` は2,048行のpassのまま。`--drafter` とは組めない | 同じ。起動時に比べる |
| `MTP_CONFIDENCE` | TP=2で空、TP=3とTP=4で `0.5` | MTPのdraftの列を止める所（`--mtp-confidence`、0から1）：draftの確率がこの値を下回ると列が終わる。空の値は何も渡さない | 同じ |
| `TF_GLM_ROCE_MULTI` | TP=2とTP=4で `0`、TP=3で `1` | wire：3 rankで、主streamの小さいall-gatherをNCCLの横でエンジンのmultirank RoCEに通す。`serve.sh` が次の行を渡す。4台のリングでは上流の試験的なrelay（`TF_TP_ROCE_RELAY=1`、#2352）を通ることになり、受け入れの外。`0` はNCCLのまま。他の値は、空も含めて `serve.sh` が起動時に断る | 同じ。起動時に比べる |
| `TF_GLM_INDEX_NAN` | 3.17.0から `1`（エンジン自身の既定はoff） | GLM-Flashの索引のscoreのkernelが、NaNの内積を0にせず（`fmaxf(x, 0)`）NaNのまま残す。有限のscoreは同じ式を同じ順で計算するので、bitが同じ。`0` はエンジンの元のkernelのまま。他の値は、空の値を含めて、起動時に `serve.sh` を止める | 同じ。起動時に比べる |
| `TF_GLM_COPIES` | 3.20.0から `1`、リリースのファイルに書く（エンジン自身の既定はoff。3.17.0〜3.19.0は `0`） | 確かめる根と文脈の写しをdraftにする：laneが費用で値付けする履歴からの写しで、4 tokenで一致を取り、draftと同じくtargetが確かめる。draftがoff（`--no-drafts`）なら写しも無い。onの間は、`MTP_CONFIDENCE` が残すheadのdraftが窓の取る最大になり、費用がそれより少なく選ぶこともあり、共有のMTPのroundのdraft 3本の上限は効かない（上流のrecipe）。上流1.4.2では `MTP_CONFIDENCE=0.5` のTP=3とTP=4でonにすると、1本のstreamのdecodeが19〜20%遅くなった（#7527、1.4.3の#7667で直った）。3.20.0のエンジンでは、1本のstreamのdecodeが、`bench` では腕ごとの起動の平均、sparkDashでは腕ごとの全roundの中央値で、TP=3では `bench` でoffより2.2%遅く（2回目のoffの起動とだけ比べると0.4%）、sparkDashのbenchmarkでoffより1.1%遅い〜6.2%速い範囲で、TP=4でoffの1.1%以内、`MTP_CONFIDENCE` を切るTP=2で0.7%遅かった（[決定](decisions.ja.md#エンジン)）。`0` はエンジンのdraftを前のままにし、`MTP_CONFIDENCE` がある時は、sampleしたMTPのdraftを深さごとに見た一致で値付けする（上流1.4.6、#7897、この系列のもの）。他の値は、空の値を含めて、起動時に `serve.sh` を止める | 同じ。起動時に比べない |
| `TF_GLM_COPY_SHARE` | 3.20.0から `1`、リリースのファイルに書く（エンジン自身の既定はoff。3.17.0〜3.19.0は `0`） | `TF_GLM_COPIES=1` と一緒に、共有のroundの写しが、単独の時の伸び方で、そのstreamのroundの行の取り分まで伸びる（上流#3333、この系列のもの）。`TF_GLM_COPIES=1` が無いとエンジンが起動時に断るので、写しを切るrankのファイルは両方を `0` と書く。`0` は共有のroundの写しを前のままにする。他の値は、空の値を含めて、起動時に `serve.sh` を止める | 同じ。起動時に比べない |
| `TENSORFOLD_MEMORY_RESERVE_GIB` | TP=2で `9`、TP=3で `16`、TP=4で `14` | エンジンがシステムに残すメモリ。TP=2ではpoolのpageを増やす：既定のJammed XSFP4 NZ5は3.16.0の受け入れで2,948〜2,982 page、Jammed XSFP4は3.12.0の受け入れで2,961〜2,981 page（エンジン自身の12.3 GiB〔[下](#各rankが読み比べないもの)〕では2,451 page）で、どれも1,048,576 tokenの窓が入る。XSFP4ではその窓の余地を作り、エンジン自身のreserveではそれが残らない。この値はエンジンの計画が起動の時に残す量で、床ではない：要求が走っている間、rank 0の `MemAvailable` はどちらの受け入れでも8〜9 GiBで、memory guardの5 GiBの上だった。3.17.0の受け入れでは、絵と動画の検査の間に最低7 GiBを読み（[3.17.0の測定値](measurements.ja.md#3170)）、3.20.0の受け入れでも最低は7 GiBだった（[リリースでの測定値](../README.ja.md#リリースでの測定値)）。TP=3ではXSFP4のKVのpoolを窓2本とprompt cacheの残りのpageに保つ：余裕は3本目の窓が取る大きさに近い。Jammed XSFP4はmodelが小さく、3.10.0の受け入れでは14 GiBで3本目が入り、起動の計画が余地に入る窓を全部、保持する状態のslotより先に置いた3.12.0の受け入れでは16 GiBでも入った。3.16.0のエンジン（上流1.2.10、#3125）からはslotが先で、その受け入れのJammed XSFP4は16 GiBで窓2本と32のslot全部だった（[checkpoint](../README.ja.md#checkpoint)）。その受け入れで要求が走っている間、XSFP4でのrank 0の `MemAvailable` の最低は15 GiBで、16を下回った（ホストのtelemetryでは15.63 GiB、3.12.0は15.99 GiB）：TP=2と同じくこの値は床ではなく、5 GiBを下回るとmemory guardがエンジンを止める。TP=4では参照機の4台のリングを配信した値で、そこでは詰めていない。空の値はエンジン自身の値 | 同じ |
| `TF_TP_MASTER`・`TF_TP_PORT`・`TF_TP_PLAN_TIMEOUT`・`TF_TP_KERNEL_IMAGE`・`TF_TP_ROCE_FALLBACK` | `MASTER`、`29640`（と7つ上の `29647`）、`900`（秒）、imageの `/opt/glm53-tf3/tp_mailbox.fatbin`、`error` | `TF_GLM_ROCE_MULTI` がonの間に `serve.sh` がwireに渡す値：rank 0のアドレス、rankが落ち合うport、互いを待つ時間、mailboxのkernel、準備か確認に失敗した時の動き。`error` は起動を止め、`nccl` はwireなしで起動する | 同じ |
| `VISION` | `1` | 画像と動画の入力（`--vision`）。rank 0でcheckpointのvision towerが読む。`0` でtextだけ。他の値は、空も含めて `serve.sh` が起動時に断る | 同じ。起動時に比べる |
| `MODEL_NAME`・`HOST`・`PORT` | `glm-tf`・`127.0.0.1`・`8095` | rank 0のmodel idと待ち受け（`--name`・`--host`・`--port`）。上流1.4.5から、loopbackの外のhostはkeyが要る（[APIのkey](#apiのkey)） | rank 0 |
| `REASONING_EFFORT` | `high` | effortを指定しない要求のeffort（`--reasoning-effort`）：`low`・`medium`・`high`・`xhigh`。他の値は `max` も含めて起動時に全rankを止める。空の値は何も渡さず、chat templateに任せる。要求そのものは `none`・`minimal`・`low`・`medium`・`high`・`xhigh`・`max` を指定できる。思考を切った要求（`chat_template_kwargs.enable_thinking: false`）にはこの値は届かない：chat templateは自分の既定のMaxの頭を描き、3.16.0からは要求が別のeffortを指定できる（`enable_thinking: false` と一緒に `reasoning_effort: "high"`）。templateが受け取ったeffortは、返事の `tensorfold.reasoning_effort` に出る | rank 0 |
| `API_KEY_FILE` | なし | loopbackの外で配信するときのrank 0のkeyのファイル（`--api-key-file`、[APIのkey](#apiのkey)） | rank 0 |
| `CHECKPOINT` | リリースのファイルの値：3.16.0から、TP=2では `/hub` の下のJammed XSFP4 NZ5のsnapshot（3.12.0〜3.15.0はJammed XSFP4）、TP=3とTP=4ではXSFP4のsnapshot（どれもlockのrevision）。空の値は既定 | container内のcheckpointのfolder。3.x系が受け入れるのはXSFP4・Jammed XSFP4・Jammed XSFP4 NZ5で、TPの既定と違うものは、そのlockのrevisionでこの行を全rankのファイルに書く（[checkpoint](../README.ja.md#checkpoint)）。ホストに無いfolderは、起動時に `serve.sh` を止め、取得の仕方を名指す：TPの既定のものなら `download --tp`、rankのファイルが名指したものならその名の `download --checkpoint` | 同じ。起動時にdigestで比べる |
| `TF_HEAT_HIGH`・`TF_HEAT_LOW` | `92`・`88`（°C） | prefillの熱の待ちの帯（[rankの間で比べるもの](#rankの間で比べるもの)）。`serve.sh` は空のものをそのまま渡し、エンジンは片方だけを断るので、待たないときは両方を空にする | 同じ。起動時に比べる |
| 他の変数 | なし | エンジンにexportされる：[エンジンの環境変数](#エンジンの環境変数)（`TF_GLM_*`・`TF_ROCE*` など）と[NCCLの設定](#nccl) | それぞれによる |

例のファイルは参照機の値を持ち、既定を変える行はcommentにしてあります。ファイルは `bash` が読むので行末のcommentが書け、`docker --env-file` では読めません。`serve.sh` はファイルを読んだ後に引数からエンジンにrankの位置（`--tp`・`--rank`）を渡すので、ファイルではこれを変えられません。上流1.4.0からエンジンは `TF_GLM_WORLD` と `TF_GLM_RANK` を断ります。3.16.xまでは `serve.sh` がこれらを設定していました。ファイルがこれらを設定すると起動が止まります。

## serve.shが固定するもの

- `--max-tokens 32768`：`max_tokens` を指定しない要求の応答の上限、推論を含む（エンジン自身の既定は4,096）。
- `--no-update-check`：このエンジンはflagを受け取り、何もしません。
- `--tp`・`--rank`・`--master`・`--master-port` と `NCCL_COMM_ID` を、引数とrankのファイルの `MASTER` と `NCCL_PORT` から。
- 窓・effort・stream・vision tower・checkpoint・wireの設定を、上のとおりリリースのファイルとrankのファイルから。2・3・4以外のTP、その外のrank、`CHECKPOINT` の無いリリースのファイル、ホストに無いcheckpointのfolder、無いか他の利用者に開いたrankの鍵は、エンジンが起動する前に `serve.sh` を止めます。

`TP RANK RANK_ENV` の後の引数（`cluster.sh` からはlabelの後）はこれらの後ろに付くので、もう一度与えた値のflagは後の値になり（`CONTEXT` より `--context 131072`）、`--api-key` と `--alias` は一覧に加わります。`cluster.sh` はそれらを一つずつSSHと `bash -c` に向けてquoteするので、空白やquoteを含む引数も一つのまま届きます。

## エンジンのflag

labelの後に付けられるflagと、エンジンの既定です。「比べる」と書いたものは起動時にrankの間で比べ、違えば全rankが止まります。

| flag | 既定 | 意味 |
|---|---|---|
| `--kv-cache fp8` | `bf16` | FP8のlatent cache。GiBあたり約2倍の窓。比べる。3.17.0の受け入れでTP=2のKVのpage（`TF_KV_PAGES=on`）の上で測り、その前にstreamごとの窓で一度試した（[制限](../README.ja.md#制限)） |
| `--prompt-cache-gib N` | 無し：16 GiB、ただしstreamの残りまで | 保持するpromptの状態の予算。`0` で保持しない。リリースの `TF_KV_SHARE` では、promptはKVのpoolのpageの上に残り、stateはこの予算の中のslotに入り、残りはpoolのpageになる（[rankのファイル](#rankのファイル)） |
| `--vision-max-images N` | `4`（1〜64） | 要求が持てる画像。送るmessageの全ての画像を数える。比べる |
| `--vision-image-tokens N` | `4096`（16〜262144） | 要求の画像が分け合うtoken。比べる |
| `--vision-max-videos N` | `2`（1〜16） | 要求が持てる動画。比べる |
| `--vision-video-tokens N` | `16384`（64〜262144） | 要求の動画が分け合うtoken。比べる |
| `--vision-urls` | 無効 | data URLに加えてHTTPSの画像のURL。`--vision` が要る。検証していない |
| `--no-drafts` | draftあり | MTP headのdraftなしで1 roundに1 token。比べる |
| `--drafter DIR`・`--drafter-bits N` | なし・`4` | MTP headの代わりにDFlash2のdrafter、その重みを4 bit（`4`）かBF16（`0`）で。draftが要る。比べる。その重み（`incoai/GLM-5.3-Flash-DFlash2`）はCC BY-NC-ND 4.0で非商用。3.x系では回していない |
| `--temperature`・`--top-p`・`--top-k`・`--min-p` | checkpointの `generation_config.json` | 指定しない要求のsampling |
| `--prompt-seed` | 無効 | seedの無い要求に、乱数ではなくpromptと `TENSORFOLD_SEED_SALT` からseedを与える |
| `--no-thinking`・`--thinking-budget`・`--thinking-reserve`・`--loop-guard` | 推論あり・`0`・`0`・無効 | 推論の切り替えと予算、loop guard。3.x系では回していない |
| `--keep-warm S` | `900` | 最後の要求が終わってから、待機中のkeepaliveを回す秒数。`0` で止める |
| `--chat-template FILE` | checkpointのもの | 別のchat template |
| `--alias NAME`・`--api-key KEY` | なし | 別のmodel id、別のkey（[APIのkey](#apiのkey)）。どちらも繰り返せる |
| `--allowed-host`・`--allowed-origin` | なし | browserが使えるhostとorigin。繰り返せ、それぞれ64まで |
| `--metrics-open` | 無効 | keyなしの `/metrics` |

エンジンの他のflag（`--record`・`--compact-*`・`--recall*`・`--cortheon`・`--dashboard` と `--help` の残り）は、3.x系では回していません。

このbuildが扱わないflagは、parserが起動時に全rankを止めます：`--speed-up`・`--checkpoint-slots`・`--kv-dtype`・`--prefill-fp8`・`--spill-gib`・`--lane-kernels`・`--vision-offload` と、Pythonのエンジンの他のflagです。CUDAのGLMは起動時に、`--mtp-drafts`（MTPのheadはlaneの深さまでdraftし、その連なりを止めるのは `--mtp-confidence`）、`--drafter` と一緒の `--mtp-confidence`、`--policy`・`--precision`・`--prompt-cache-over-cap`・`--slide`、`--learn` と `--learn-conversations`、1より大きい `--segments`、モデルの窓を越える `--context`（`0` はモデル自身の窓を求める）を断ります。`--snapshot-dir` と `--max-snapshots` は `none` と `0` だけを受けます。

## APIのkey

- **keyのファイル**（`API_KEY_FILE`、`--api-key-file`）：1行に1つ、`label: key` かkeyだけ。エンジンは、通常のファイルでないもの、他のuserが読み書きできるもの（groupかotherの読み書きのbitがどれか立っている：`0600` と `0400` は通る）、1 MiBより大きいものを断ります。
- **読み直し。** エンジンは `SIGHUP` を受けたときと、ファイルが変わった後の要求のとき（多くて1秒に1回）にファイルを読み直します。読み直しに失敗すると（ファイルが無い、別のmode、壊れた行）、keyの要る経路は、ファイルがまた読めるまで全て閉じます。`SIGHUP` の受け手はkeyがあるときだけ置きます。sourceから読んだだけです。
- **他のkey。** rank 0の環境（rankのファイル）の `TENSORFOLD_API_KEY` はcommaで区切ったkeyを持ち、ファイルと同じく認証を有効にします。`--api-key` はflag 1つで1つ加えます。
- **要求。** keyがあると、`/health` 以外の全ての経路に `Authorization: Bearer <key>` か `x-api-key: <key>` が要り、`/health` は `{"status": "ok"}` だけを返します。keyが無いと、上流1.4.5からエンジンはloopbackの外の待ち受けを断り、起動時にexit 2で止まります（1.4.2は警告をlogに出して開いたまま配信しました）。loopbackではkey無しで配信し、起動時にそう書き（`Auth: loopback-open`）、`--require-api-key` でloopbackでもkeyを求めます。
- **この系列の道具**は、実行する場所の `TENSORFOLD_API_KEY` を `Authorization: Bearer` として送り、tool引数ゲートは要求のkeyをそのまま渡します。

## エンジンの環境変数

### rankの間で比べるもの

エンジンはこれらを起動時、重みを読む前に比べ、違えば全rankが止まります（`REFUSE rank settings: …`）。

| 変数 | 既定 | 値 |
|---|---|---|
| `TF_HEAT_HIGH`・`TF_HEAT_LOW` | 無し：待たない（`serve.sh` は `92` と `88` を設定） | prefillの熱の待ち：prompt chunkの前ごとに、どれかのrankの最も熱いzoneが高い方の値を超えている間、全rankが2秒ずつ休み、全てが低い方の値以下になるまで待つ。両方か無しか、低い方は高い方以下 |
| `TF_GLM_MM` | `1` | `0` はBF16のlinearをtiledのkernelではなくエンジンのglueのkernelで回し、別のtokenを返す（[検証](validation.ja.md)）。3.1.0と3.2.0のTP=3で受け入れ済み |
| `TF_GLM_PREFILL_REDUCE` | `split` | prompt chunkの行の交換の仕方：`split` は各rankの行を他の全rankへ送り、起動時に全てのrankの組が交換できることを確かめる。`ring` はリングに沿って隣へ渡す（隣にしか届かないrankがあるfabric向け）。`gather` は全rankの部分和をall-gatherし、全rankが全ての行をglueする。4台のリングでは `split` が起動しない（3.16.0のエンジンからは、rankが起動時の交換で断り、`gather` を名指す）ので、TP=4のexampleがこれを名指す |
| `TF_GLM_OVERLAP_PIECES` | `3` | 1〜8：prompt chunkの交換を、この数の行の片に分ける |
| `TF_GLM_PROMPT_PAIR` | `1` | `0` は対のstepを切る：decodeするstreamが無い間、promptの1 stepが2つのchunkを取り、それぞれの交換をもう一方の計算の下で回す。soloのpass（`TF_GLM_CHUNK_SOLO=4096`）がこれに代わる。ほかの値は、空も含めて起動を止める（`serve.sh`） |
| `TF_GLM_KDA_DECODE_WIDE` | `1` | `0` はdecodeの窓をKDAの3つのkernelの鎖なしで回す |
| `TF_GLM_L2PF` | unset：GB10の2 rank以上でon | decodeの窓の次の重みを脇のstreamでL2へ読む：`1` はどのGPUでもon、`0` はoff、ほかの値は空も含めて起動を止める（`serve.sh`）。`TF_GLM_L2PF_MB`（`12`、siteごとのMiB）・`TF_GLM_L2PF_CTAS`（`2`）・`TF_GLM_L2PF_PACE_GBPS`（`150`、`0` で速さを抑えない）で調整し、これらも比べる |
| `TF_GLM_PROMPT_K` | `one` | `shape`：promptに固定のKのslice、試しのもの。`TF_GLM_MM=1` が要る |
| `TF_GLM_DENSE_BITS`・`TF_GLM_HEAD_BITS` | `16` | `4`・`6`・`8`：denseのlinear、またはheadを、読み込み時にそのbit数へ詰める |
| `TF_GLM_LAYERS` | 全ての層 | 最初のN層だけ。GPU 1台で確かめるための細いモデル |
| `TF_KV_PAGES` | unset：`auto` と同じ | streamのKV cacheの置き場：`auto` は2 rank以上で全streamのcacheとエンジン自身のsequenceを1つのpoolのpageに置く。`off` か `0` はどのTPでも窓（空の `TF_KV_SHARE=` と一緒に。pageの上に残すpromptを、エンジンはpageなしでは断る）。`on`・`1`・`all` はどのTPでもpageで、空の値は `auto`。上流1.4.2からは、他の語は全rankの起動を止める（`TF_KV_PAGES: give auto, on (or 1, all) or off (or 0)`）。`--kv-cache fp8` では `auto` と `off` は窓のままで、上流1.4.2（#6250）からは `on` か `all` でpageに載る（3.16.xのエンジンでは起動を止めた） |

rankはほかに、worldと各rank、`--kv-cache`、draftと `--drafter`、`--vision` とその4つの上限、窓、checkpointの `config.json`、エンジンのbinary、checkpointのdigestも比べます。digestはmetadataと全shardのbyteのもので、containerの中のcacheに残るので、新しいcontainerの最初の起動はcheckpointを全部読みます。

### 各rankが読み、比べないもの

これらはrankごとに違っても断られません。

| 変数 | 既定 | 意味 |
|---|---|---|
| `TF_ROCE` | 有効 | TP=2：小さいall-gather（rankあたり `TF_ROCE_MAX_KB` まで）を、NCCLではなくエンジン自身の経路のRoCEの書き込みで送る。`0` ではNCCLのまま。どちらかのrankがこの経路を立てられない組でもNCCLのまま |
| `TF_ROCE_HCA` | `NCCL_IB_HCA` | その経路が分けて使うデバイス、2つまで。`=` の接頭辞と `:port` の接尾辞は外す |
| `TF_ROCE_GID_INDEX` | 各デバイスのRoCE v2のIPv4のGID | その経路が使うGIDのindex |
| `TF_ROCE_MAX_KB` | `4096` | rankがその経路で送る最も大きいgather、KiB単位。空の値・`0`・数でない語は起動を止める |
| `TF_GLM_INDEX_CUDA` | 3.16.0から有効（上流の既定は1.2.9から） | promptのchunkのDSAの索引器の採点とpoolを、専用の2つのkernelで回す（#1449）。`0` は前のkernel（`tf_glm_scores`）のまま、`scores` は採点のkernelだけ（切り分け用）で、ほかの語は起動を止める。使えないrankはlogに `the indexer kernels are not used` と書き、`0` と同じに進む。これと `TF_GLM_DSEL` をrankのファイルで `0` にした3.16.0の受け入れのTP=2の起動は、両方が有効の起動と同じdecode検査のtokenを出した（[検証](validation.ja.md#jammed-xsfp4-nz5)） |
| `TF_GLM_DSEL` | 3.16.0から有効（上流の既定は1.2.9から） | decodeの窓のDSAのselectが、行ごとに多くのblockへ広がる（#2722）。`0` は1行1blockのままで、rankのlogにそう出る |
| `TF_GLM_PDL` | 有効 | `0` はdependent launch（前のkernelが終わる間に行列積の重みを流し込む）を止める |
| `TF_NVFP4_DECODE_WARPS` | `4` | NVFP4のexpertのdecodeのkernelのwarp、`1` か `4`。他の値は空も含めて読み込みを失敗させる |
| `TF_QMMF_HALF_BELOW` | `96` | decodeのMXFP8とBF16のmatmulは、64列のblockがこの数より少ないとき半分のtileを使う。和は同じ。`0` は使わない。空の値は既定で、整数でない値は読み込みを失敗させる |
| `TF_GLM_PROMPT_STEPS` | 有効 | rank 0だけ：`0` はpromptの処理を丸ごと回し、chunkの合間に他のstreamのroundを挟まない |
| `TF_GLM_SHARED` | 有効 | rank 0だけ：`0` は各streamのdraftの窓に、他のstreamと共有するforwardではなく専用のforwardを与える |
| `TF_GLM_EXPERT_FORM` | unset：エンジンが選ぶ | rank 0だけ、3.16.0から（上流1.2.10、#3151）：`classic` か `factored` が、decodeの窓でexpertが取る形を全rankの分として名指す（どちらでも同じbit）。unsetか空なら、buildのdraftつきの最初の読み込みが、測るdecodeの窓の幅ごとに2つを測って速い方を残し（`factored` が1%より大きく速くなければ `classic`）、窓はそれを収める最も狭い測った幅の形を取り（上流1.3.2、#3249、この系列のもの）、何も測らない読み込みは `classic` を取る。rank 0の `glm: windows` の行がどちらかを書く。ほかの語は起動を止める |
| `TF_GLM_LINK_WAIT` | 無効 | `1` は他のrankへの各stepをuploadして待つ。以前のエンジンの振る舞い |
| `TF_GLM_PROF` | 無効 | logにprofilingの行 |
| `TF_GLM_DRAFT_CONFIDENCE`・`TF_GLM_DFLASH2_LOG`・`TF_GLM_DFLASH2_PROF` | `0.7`・無効・無効 | DFlash2のdrafter（`--drafter`）だけ |
| `TF_HEAT_ROOT` | `/sys/class/thermal` | thermal zoneを読む場所。空の値は既定になる |
| `TF_CUDA_DEVICE`（`--device`） | `0` | GPU |
| `TF_CUDA_SEGMENTS`（`--segments`） | `1` | GLMは1だけ |
| `TF_CUDA_MEMORY_RECEIPTS` | 無効 | `1` は読み込みと後片付けのときに `TF_MEMORY` のJSONの行を出す |
| `TENSORFOLD_MEMORY_RESERVE_GIB` | 統合メモリでは、4 GiBとメモリの10分の1の大きい方 | エンジンがsystemに残すメモリ。設定する値は2以上 |
| `TENSORFOLD_CUDA_MEMORY_LIMIT_GB` | なし | エンジンが確保する量の上限 |
| `TENSORFOLD_LIBTURBOJPEG`・`TENSORFOLD_LIBWEBP` | imageのもの、`/usr/local/lib` の | JPEGとWebPのdecoderのファイル |

`TF_GLM_PDL`・`TF_GLM_PROMPT_STEPS`・`TF_GLM_SHARED`・`TF_GLM_LINK_WAIT`・`TF_GLM_PROF` は `0` か `1` だけ、`TF_GLM_DFLASH2_LOG` は整数、`TF_GLM_DRAFT_CONFIDENCE` は0から1の有限の数を取ります。他の値は、全rankで、読み込みがrank・NCCL・重みを読む前に起動を止め、変数の名と取る値を挙げた行を出します（3.12.0のエンジンから。上流には1.2.6から入った#2578）。

エンジンは `NCCL_RUNTIME_CONNECT`・`NCCL_CUMEM_HOST_ENABLE`・`NCCL_CUMEM_ENABLE` が無ければ `0` を設定します：全ての接続をメモリが空いている起動時に登録し、負荷の下でGB10のdriverのpoolを使い果たしたNCCLのcuMemのhost bufferを止めたままにします。rankのファイルで別の値にもでき、TP=4のexamplesは `NCCL_RUNTIME_CONNECT` と `NCCL_CUMEM_ENABLE` をそうしています。

### rank 0のserver

| 変数 | 既定 | 意味 |
|---|---|---|
| `TENSORFOLD_API_KEY` | なし | commaで区切ったAPIのkey（[APIのkey](#apiのkey)） |
| `TF_DRAIN_S` | `20` | 止まるserverが流し切る秒数：新しい要求は `Retry-After` 付きの503を受け、`/health` は `draining` を返す |
| `TF_SSE_KEEPALIVE_S` | `15` | streamのkeepaliveの間隔（秒） |
| `TENSORFOLD_PREFILL_SHARE` | `1`（`serve.sh` は `0.7` を渡す） | 他のstreamがdecodeしている間の、長いpromptのstepの時間の取り分。`0.01` から `1`（他の値は既定）：tかかったstepは、decodeするstreamがt ×（1 − 取り分）/ 取り分のroundを回すまで次を待つ。残りが512行以下のpromptは待たず、変わるのは丸ごとのstepの順だけ。`1` はstepとroundを1つずつ交互に |
| `TF_GLM_CLEAR_THINKING` | `0` | `1` でGLM-5.3のchat templateに `clear_thinking` をtrueで渡し、最新のuser messageより前のturnの推論を落とす。`0`・空・未設定はfalseで、それを残す。他の値は読み込みを断る。要求の `chat_template_kwargs.clear_thinking` が、その要求ではこれに優先する（3.8.0のエンジン、上流1.1.5から） |
| `TF_GLM_PROMPT_TAIL` | unset：off | `1` は履歴を名指さないprompt（`/v1/completions` の要求のもの）を、最後のchunkの始まりに保持する。chatの状態と分け合うprompt cacheの予算から取る（上流#2226）。`0`・`1` 以外の値は全rankが断る。リリースのファイルは付けない。TP=4のdecodeのgridがrankのファイルで付けた（[リリースでの測定値](../README.ja.md#リリースでの測定値)） |
| `TENSORFOLD_REQUEST_LOG` | なし | 全てのchatとcompletionの要求の本文を、1行のJSONとして受けるファイル。画像のURLは伏せ、textは残る |
| `TENSORFOLD_SEED_SALT` | `0` | `--prompt-seed` がpromptから作るseedに混ぜる整数 |
| `TENSORFOLD_NO_LIVE`・`COLUMNS` | 無効・端末のもの | `1` で実況の表示を止める。その幅 |
| `TENSORFOLD_VIDEO_TOKENS` | `16384` | rank 0が動画のframeを合わせるtoken数。rankの間で比べない。sourceから読んだだけ |
| `HF_HUB_CACHE`・`HF_HOME` | Hugging Faceのもの | 名前で与えたモデルを探す場所。`serve.sh` はfolderを与える |
| `BRAVE_SEARCH_API_KEY` | なし | `--cortheon` のweb検索だけ |

GLMを配信する経路は、binaryが挙げる `TENSORFOLD_NO_UPDATE_CHECK` と `HF_HUB_OFFLINE`、`TENSORFOLD_CUDA_KERNELS`（取り込んだkernelの組で、GLMは使わない）、`TF_GRAPH_CACHE`（他のfamilyのもの）、`TF_HEAT_CEILING`（3.3.0のエンジンから無い）、2.x系の `TF_GLM_HEAT_*`・`TF_GLM_CACHE_*`・`TF_GLM_KV`・`TF_GLM_COPY_DRAFTS`・`TF_GLM_B16_DECODE_TABLE`・`TF_GLM_LOOP_GUARD` を読みません。

**空の値。** rankのファイルの `NAME=` という行はエンジンに空の値を渡します。3.12.0のエンジン（上流1.2.6）からは、エンジンは空か空白だけの値を、ほとんどの設定でunsetと読みます。GLMの起動の設定（`TF_GLM_MM`・`TF_GLM_PREFILL_REDUCE`・`TF_GLM_OVERLAP_PIECES`・`TF_GLM_KDA_DECODE_WIDE`・`TF_GLM_PROMPT_K`・`TF_GLM_DENSE_BITS`・`TF_GLM_HEAD_BITS`・`TF_GLM_LAYERS`・`TF_GLM_CHUNK_SOLO` など）、`TF_GLM_PDL`・`TF_GLM_PROMPT_STEPS`・`TF_GLM_SHARED`・`TF_GLM_LINK_WAIT`・`TF_QMMF_HALF_BELOW`・`TF_ROCE`・`TF_KV_SHARE`・`TENSORFOLD_PREFILL_SHARE`・`TENSORFOLD_MEMORY_RESERVE_GIB` は既定になり、空の `TF_KV_PAGES` は `auto` です。空の `TF_HEAT_HIGH` と `TF_HEAT_LOW` を両方そろえると熱の待ちは無くなります（`serve.sh` の92と88は、rankのファイルが書かない名にだけ効きます）。二つは揃って要るので、片方だけ空なら起動を止めます。空の値を今も断るのは `TF_ROCE_MAX_KB` と `TF_NVFP4_DECODE_WARPS` です。`serve.sh` は空の値をそのまま渡します。on/offの設定の `VISION`・`TF_GLM_ROCE_MULTI`・`TF_GLM_PROMPT_PAIR`・`TF_GLM_L2PF`・`TF_GLM_INDEX_NAN`・`TF_GLM_COPIES`・`TF_GLM_COPY_SHARE` は `1` か `0` だけを取り、空の値は `serve.sh` が起動時に断ります。

## NCCL

rankのファイルのNCCLの行です。rank 0のアドレスとportは、`serve.sh` が組み立てる `NCCL_COMM_ID` としてNCCLに届きます。rank 0はそこでNCCLのidを作り、他のrankはそのidをrankどうしの生存の線で受け取ります（#1178からの上流のbootstrap）。ファイルが `NCCL_SOCKET_IFNAME` を名指すrank 0以外のrankは（例のファイルはどれも名指します）、NCCLの最初の呼び出しの前に `NCCL_COMM_ID` を外すので、そのNCCLのbootstrapはそのinterfaceを使います。TP=3ではそれが要ります：`NCCL_COMM_ID` があると、NCCLのbootstrapはそのアドレスのsubnetに入る自分のinterfaceを探し、リングの `/32` のアドレスではそれを持つのがrank 0のホストだけだからです。`~/.nccl.conf` や `/etc/nccl.conf` の `NCCL_COMM_ID` の行は、その呼び出しで戻ってきます。

| 変数 | TP=2の例 | TP=3の例 | 意味 |
|---|---|---|---|
| `NCCL_IB_HCA` | リンク上のそのrankの2つのデバイス | `=` と4つのデバイス、port 1 | RDMAのデバイス、両rail。このホストのもの |
| `NCCL_IB_GID_INDEX` | `3` | `3` | portのRoCE v2の項目。このホストのもので、リンクが落ちた後に動くことがある（[GID indexが動く](../../docs/nccl-validation.ja.md#gid-indexが動く)） |
| `NCCL_SOCKET_IFNAME` | リンクのinterface | `=` とホストの `/32` のinterface | NCCLのbootstrapのinterface、管理用のWi-Fiは使わない。rank 0以外のrankでは、エンジンが `NCCL_COMM_ID` を外す合図にもなる。このホストのもの |
| `NCCL_SOCKET_FAMILY`・`NCCL_IB_ADDR_FAMILY` | `AF_INET` | `AF_INET` | IPv4 |
| `NCCL_NET`・`NCCL_IB_DISABLE`・`NCCL_IB_ROCE_VERSION_NUM` | `IB`・`0`・`2` | `IB`・`0`・`2` | RoCE v2の上のNCCLのIBのtransportを明示 |
| `NCCL_NET_PLUGIN` | 無し | `none` | imageのpluginではなくNCCL自身のIBのtransport |
| `NCCL_IB_SUBNET_AWARE_ROUTING` | 無し | `1` | 各peerへ、その `/30` が届くportで |
| `NCCL_MIN_NCHANNELS`・`NCCL_MAX_NCHANNELS` | `4` | `4` | 4 channel |
| `NCCL_DEBUG`・`NCCL_DEBUG_SUBSYS` | `INFO`・`INIT,NET` | `INFO`・`INIT,NET` | 各接続のtransportを起動時に一度だけlogに書き、[手順書 §5](../SETUP.ja.md#5-起動)がそれを読む |

TP=4のexample（参照機の4台のリング、3.12.0から試験的）は、TP=3の行にrank 0の `tp4host0` の `/32` を使い、次を足します：

| 変数 | TP=4の例 | 意味 |
|---|---|---|
| `NCCL_ALGO` | `Ring` | リングだけ |
| `NCCL_GRAPH_FILE` | `/work/graph.xml`、rankの `examples/tp4-rank*.graph.xml` | rankの4 channel：前のrankへ向くportで受け、次のrankへ向くportで送る |
| `NCCL_IB_MERGE_NICS` | `0` | portの各デバイスを、graphが名指すとおり別々に保つ |
| `NCCL_RUNTIME_CONNECT` | `1` | 初めて使う時につなぐ：NCCL 2.30.7はinitで、線の無い対角を通るtreeもつなごうとする |
| `NCCL_CUMEM_ENABLE` | `1` | NCCL 2.30.7が初めて使う時につなぐのはcuMemがある時だけで、エンジンはrankのファイルが書かなければcuMemを切る |
| `TF_CUDA_PEER_RING` | `1`、3.20.0から | 全rankで同じ値：上流1.4.4からどの起動もpeer fabricを確かめ、このリングではpoint to pointが隣より先のrankへ届かない。`1`（上流1.4.6、#9775）は、switchの無い1 GPUのホストのリングを集団通信のechoだけで通し、完全性の確かめは残る。これが無いとrankは起動で止まる（3.20.0の受け入れでは `peer-fabric: rank 1/4: PeerFabricCopy; startup refused`） |

各ホスト自身の値以外は、測った2.x系から来ています。3.x系が測り直したものは[決定](decisions.ja.md#fabric)にあり、3.x系のどの起動も、全ての接続が `NET/IB` でした。エンジンのTP=2のRoCEの経路（[上](#各rankが読み比べないもの)）も `NCCL_IB_HCA` を読みます。

## clusterのファイル

| 設定 | 既定 | 意味 |
|---|---|---|
| `TP` | なし（必須） | 2・3・4。`cluster.sh` はTP=3のrankをまとめて、他のTPを大きいrankから起動し、`serve.sh` はこれら以外のTPを断る |
| `HOSTS` | なし（必須） | rank順のホストのSSH名、`TP` の数だけ。rank 0がHTTPを配信する |
| `CHECKOUT` | なし（必須） | 各ホストのこのリポジトリ、そこで展開される。メモリの見張りはここから走る |
| `SSH` | `ssh -o ConnectTimeout=20` | ホストに入るコマンド |
| `CONTAINER` | `glm53-tf3` | 各ホストのcontainer |
| `WORK` | `$HOME/glm53-tf3`、ホストで展開される | `/work` に見せるホストのdirectory |

`cluster.sh` は時間を固定しています：TP=2とTP=4ではrankを3秒おきに大きい番号から起動し、TP=3では一緒に起動してrank 0を最後にします。`start` はrank 0の `serving` の行を15分待ちます。`stop` は各rankを60秒まで待ち、残ったrankにもう一度 `TERM` を送って、さらに30秒待ちます。

## container

| 設定 | 既定 | 意味 |
|---|---|---|
| `IMAGE WORK_DIR`（引数） | なし（必須） | imageと、`/work` に見せるホストのdirectory：rankのファイルとlog |
| `CONTAINER` | `glm53-tf3` | containerの名前 |
| `HF_HUB` | `~/.cache/huggingface/hub` | Hugging Faceのcache、`/hub` に読み取り専用で |
| `HUB_RW` | `0` | `1` はcacheを書き込めるように見せる。そこへ書くbuild用のホスト向け |
| `RDMA_DEVICES` | `/dev/infiniband` | containerに渡すRDMAデバイス（`--device`）。無いホストは断る（NCCLがsocketに落ちるため） |
| `CPUSET` | 無しか `auto`：最大周波数の最も低いcore（GB10では `0-4,10-14`）。全coreが同じ最大を示すか、どれも示さないときは全core | containerのcore（[理由](../README.ja.md#配信の既定)）。空なら全core（3.0.0と3.1.0の熱の測定の起動がそうだった）、またはdockerの `--cpuset-cpus` に渡すリスト |

`create_container.sh` に固定のもの：hostのnetworkとIPC、全てのGPU、`IPC_LOCK` と無制限のlocked memory、64 MiBの `/dev/shm`、作業directoryの `/work`、restart policyなし。containerは、rankが中で起動するまで眠ります。既にあるcontainerのcoreは `docker update --cpuset-cpus` で動かせます（[containerを作り直す](operations.ja.md#containerを作り直す)）。

## メモリの見張り

`cluster.sh` が各ホストで起動する `hostwatch.sh LOG [CONTAINER]` は、起動の5秒後から2秒ごとに `MemAvailable` を読み、5 GiB（GiBの整数）を切るとcontainerの中の `pkill -9` でエンジンを止めます。エンジンがいなくなるか、containerが動いていなくなると、見張りも終わります。確かめが失敗したか、1回の2秒の内に返らなかった回（メモリが足りないと `docker exec` が失敗したり遅れたりしえます）は `check-failed` と書き、見張りを続けます。しきい値と間隔は台本に固定です。

## エンジンに固定のもの

これらを変える設定はありません（sourceから読んだもの）：

- **rankどうしの生存の線。** rank 0は他の各rankの線を300秒待ち、他のrankは300秒の間つなぎ直します。全rankの準備の記録は15分以内に届かなければならず、消えたホストは約20秒で分かります。
- **NCCLのid。** 他のrankは、rank 0のidを線で15分まで待ちます。
- **media。** 画像・要求のmedia・動画のbyte数と動画のframeには、flagの無い上限があります（[制限](../README.ja.md#制限)）。

## 道具

`v3/` から実行する `python -m glm53_tf` のコマンドです。各検査が何をするかは[検証](validation.ja.md)と[測定の方法](benchmarks.ja.md)にあります。

| コマンド | option（既定） | 環境 |
|---|---|---|
| `download` | `--tp`（`2`・`3`・`4`。そのTPが配信するcheckpoint）か `--checkpoint`（`xsfp4`・`jammed`・`nz5` のどれか）のどちらかが必須。`--background`（Linux。logと状態は `state/<checkpoint>/` の下。戻る前にjobの状態を書くので `verify-download --wait` をすぐ続けられ、別のdownloadがフォルダを持つ間は断る） | 無ければ `HF_XET_NUM_CONCURRENT_RANGE_GETS=4` と `HF_HUB_DOWNLOAD_TIMEOUT=120` を設定し、Hugging Face自身の変数を読む。`HF_HUB_CACHE` でcacheを動かしたら、`create_container.sh` の `HF_HUB` もそこへ |
| `verify-download` | `--hf`（`hf` のclient）と `--output` は必須。`--tp` か `--checkpoint` のどちらかも、`download` と同じく必須。`--wait`（30秒ごとに見る。downloadが一時停止の間は2で終わる） | なし |
| `tool-gate` | `--port`（8896）、`--upstream`（`http://127.0.0.1:8095`、loopbackのHTTPのoriginだけ）、`--log`（stderr）、`--timeout`（エンジンへの1回の呼び出しに2400秒）、`--parallel-tool-calls`（既定は `one`：toolのある要求はエンジンに1手番1つの呼び出しを求め、system messageでそう伝える。3.20.0からその注は、下書き・用意の頼みは本文を、送る頼みは動作を求める、とも言う。`client`：clientが送ったとおり） | 127.0.0.1でだけ待ち受け、64 MiBを越える要求の本文は413で断り、要求のkeyはそのまま渡す |
| `decode-check` | なし | `BASE`（`http://127.0.0.1:8095`）、`MODEL`（`glm-tf`）、`PROMPT_KIND`（`count`・`prose`・`code`）、`SAMPLES`（3）、`MAX_TOKENS`（512）、`PROMPT_TOKENS`（2048）、`TOKENS_OUT`（completionを書くファイル）、`TENSORFOLD_API_KEY` |
| `decode-divergence` | 2つの `TOKENS_OUT` のファイル | なし |
| `score-nll` | `--url`・`--tokenizer`・`--out` は必須。`--set`（`config/nll_set.json`）、`--model`（serverの最初のもの）、`--seed`（42） | `TENSORFOLD_API_KEY`。tokenizerかtextが集合のものでなければ2、serverが `prompt_logprobs` を断れば3、集合が失敗すれば1で終わる |
| `bench` | `--kinds`（`prefill,decode`。`edit` は求めたとき）、`--runs`（3）、`--lines`（3200、prefillの行数）、`--warmup`（1）、`--out` | `BASE`・`MODEL`・`TENSORFOLD_API_KEY` |
| `long-input` | `--passphrases`（1か3）と、`--lines` か `--tokens` は必須。`--effort`（`low`。`none` でthinkingを切る）、`--out` | `BASE`・`MODEL`・`TENSORFOLD_API_KEY`。合言葉を見落とすと1で終わる |
| `mojibake` | `--out` は必須。`--repeats`（1言語に3本）、`--temperature`・`--top-p`・`--seed` は3つともか、どれも付けないか（sampled。i本目はseedにiを足して引く）、`--max-tokens`（32768、`serve.sh` のもの） | `BASE`・`MODEL`・`TENSORFOLD_API_KEY`。化けた文字のある答えがあれば1、なくてinconclusiveの答えがあれば2で終わる |
| `agent-turns` | `--out` | `BASE`・`MODEL`・`TENSORFOLD_API_KEY`。初めの返事がtoolを呼ばない、返事が役の印を字で持つ、長さで切れる、のどれかで1で終わる |

## lock

| ファイル | 固定するもの | 読むもの |
|---|---|---|
| [`config/xsfp4.lock.json`](../config/xsfp4.lock.json) | XSFP4のrepositoryとrevision | `download` と `verify-download` に `--tp 3`・`--tp 4`・`--checkpoint xsfp4`。`config/tp3.env`・`config/tp4.env` の `CHECKPOINT` が同じrevisionを名指し、試験がそれらを一致させる |
| [`config/jammed.lock.json`](../config/jammed.lock.json) | Jammed XSFP4のrepositoryとrevision | `download` と `verify-download` に `--checkpoint jammed`。3.16.0からはどのリリースのファイルも名指さないので、rankのファイルの `CHECKPOINT` の行が名指す（[checkpoint](../README.ja.md#checkpoint)） |
| [`config/nz5.lock.json`](../config/nz5.lock.json) | Jammed XSFP4 NZ5のrepositoryとrevision | `download` と `verify-download` に `--tp 2` か `--checkpoint nz5`。`config/tp2.env` の `CHECKPOINT` が同じrevisionを名指し、試験がそれらを一致させる |
| [`config/engine.lock.json`](../config/engine.lock.json) | エンジンのfork・release branch・commit、その下の上流のrelease、Zigのcompiler（URLとSHA-256）、xgrammar、mediaのlibraryのrelease（SHA-256）、buildのflag | imageのbuild：[`docker/Dockerfile`](../docker/Dockerfile) の引数で、試験がlockと一致させる |
| [`config/nll_set.json`](../config/nll_set.json) | NLLの集合のtextと、それを切ったtokenizer（SHA-256で） | `score-nll` |
| [`requirements/huggingface.lock.txt`](../requirements/huggingface.lock.txt) | Hugging Faceのclient | 道具の仮想環境（[手順書 §2](../SETUP.ja.md#2-checkoutとcheckpoint)） |

imageの `/usr/share/doc/tf3/ENGINE` は、buildしたエンジンのcommitと全binaryのSHA-256を名指します。
