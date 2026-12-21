# 配備の手順書（3.x）

[English](SETUP.md) · [3.x系の概要](README.ja.md) · [検証](docs/validation.ja.md)

2台のTP=2、3台のTP=3、または試験的に4台のTP=4で、TensorFoldのネイティブエンジンの3.x系を配信する手順を順に並べます。機体・ケーブル・kernel・checkpointの準備は2.x系と同じで、その段は[2.x系の手順書](../v2/SETUP.ja.md)を指します。全ホストに同じcheckoutを置き、以下のコマンドはimageのbuild contextがあるそのルートから実行します。この系列のPythonの道具は `v3/` から実行します。ホストを変えるコマンド（他のサーバーの停止、このサーバーの起動）は、運用者が許可した時間の中で行います。

## 1. 機体とfabric

[2.x系の手順1](../v2/SETUP.ja.md#1-機体とfabric)のとおりです：ConnectX-7のリンクを持つDGX Sparkまたは互換のGB10機を2台、3台か4台、対は直結、3台と4台はリングにし、各ホストのRDMAデバイス名、RoCE v2のGIDのindex、rankが待ち合わせるアドレスを記録し、長い処理の前にGPUクロックに上限を設けます。同じホストで1.x系か2.x系のserverが動いていれば先に止め、全GPUを要求する2.x系のcontainerも止めます（全ホストで `docker stop glm53-tf`、[必要な環境](README.ja.md#必要な環境)）。ホストの更新は[ホストの更新](../docs/hosts.ja.md#ホストの更新)のとおりです。DGX OS 7.6 では、再起動の前に ConnectX-7 のファームウェアの書き込みが終わるのを待ち、再起動の後に `/proc/cmdline` の `kho=off` と `power_wrap_init` を確かめます。参照機のリングでは、TP=3とTP=4の各ホストのアドレスはdummyのinterfaceの `/32` で、リンクの上に経路を張ります（[3台をリングにつなぐ](../docs/qsfp-network.ja.md#8-3台をリングにつなぐ)。4台のリングのものは[TP=4のexample](examples/tp4-rank0.env)）。rankどうしの生存の線は `NCCL_COMM_ID` でそこのrank 0に届き、rank 0のNCCLのidを他のrankへ運びます。他のrankのNCCLのbootstrapは、rankのファイルが `NCCL_SOCKET_IFNAME` に名指すinterfaceを使います。別のホストの `/32` からは、NCCLは `NCCL_COMM_ID` でbootstrapできないからです（[手順5](#5-起動)、[NCCL](docs/configuration.ja.md#nccl)）。

## 2. checkoutとcheckpoint

全ホストで同じ確認済みのcommitをcheckoutします（`v3.*` のリリースのtag）。checkpointはTPで決まります（[checkpoint](README.ja.md#checkpoint)）：3.16.0から、TP=2はJammed XSFP4 NZ5（`Bizuayeu/GLM-5.3-Flash-Jammed-XSFP4-NZ5`）を [`config/nz5.lock.json`](config/nz5.lock.json) のrevisionで（3.12.0〜3.15.0はJammed XSFP4）、TP=3とTP=4は `Bizuayeu/GLM-5.3-Flash-XSFP4` を [`config/xsfp4.lock.json`](config/xsfp4.lock.json) のrevisionで使います。`v3/` から道具の仮想環境を用意し、[2.x系の手順2](../v2/SETUP.ja.md#2-checkoutとcheckpoint)のとおりに、自分のTPが配信する方を取得して検証します。下はTP=3の例で、取得は状況とlogを `state/xsfp4` に置きます：

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements/huggingface.lock.txt
python -m glm53_tf download --tp 3 --background
python -m glm53_tf verify-download --tp 3 --hf .venv/bin/hf --output ../records/checksum-xsfp4 --wait
```

エンジンは各ホストのHugging Faceのcache（既定は `~/.cache/huggingface/hub`）からcheckpointを読み、containerには読み取り専用でmountします。cacheを写してもらったホストでは、代わりに同じ `--tp` の `download` を一度（`--background` なしで）回し、`state/` にsnapshotを記録させます。写したfileはそのまま使い、足りないものだけを取ります。そのあと上の `verify-download` を `--wait` なしで回します（写し方は[2.x系の手順2](../v2/SETUP.ja.md#2-checkoutとcheckpoint)）。

TP=2では両方のコマンドに `--tp 2` を付け、`verify-download` には別の出力先（`../records/checksum-nz5`）を渡します。状況は `state/nz5` に残ります。自分のTPの既定と違うものを配信する時は、`--tp` の代わりに `--checkpoint xsfp4`・`--checkpoint jammed`・`--checkpoint nz5` のどれかを付け、手順4で全rankのファイルに1行を足します。ホストに無いcheckpointのfolderで起動すると、`serve.sh` が取得の仕方を名指して止まります。


## 3. image

GB10ホストの1台（linux/arm64）で、checkoutのルートからbuildします：

```sh
docker build -f v3/docker/Dockerfile -t glm53-tf3:3.20.1 .
docker image inspect --format '{{.Id}}' glm53-tf3:3.20.1
```

buildは、[`config/engine.lock.json`](config/engine.lock.json) のcommit（`ENGINE_REF`）のTensorFoldのBIZ releaseからエンジンをcompileします。Zigのcompilerはlockが名指す版で、SHA-256で確かめます。構造化出力の `libtfgrammar` も、lockが固定するxgrammarのreleaseからcommitで確かめてbuildします。画像と動画の入力のために、lockがSHA-256で固定するreleaseのtarballから、libjpeg-turbo・libwebpのdecoder・静的なFFmpegをbuildし、そのFFmpegの上にエンジンの `libtfvideo` を作ります。実行のimageには、`/usr/local/bin` に `tensorfold-native` と `tf-cuda-test`、`/usr/local/lib` に `libtfgrammar.so`・`libturbojpeg.so.0`・`libwebpdecoder.so.3`・`libtfvideo.so`、NCCL 2.30.7とRDMAのuserspace、HTTPの検査のための `python3` と `tokenizers`、`/opt/glm53-tf3/` に `serve.sh`とTPごとの既定（`tp2.env`・`tp3.env`・`tp4.env`）とwireのkernel（`tp_mailbox.fatbin`）、エンジンのcommitとmediaのreleaseと各binary・libraryのSHA-256を書いた `/usr/share/doc/tf3/ENGINE`、このリポジトリ・xgrammar・libjpeg-turbo・libwebp・FFmpeg・エンジンの表示（`/usr/share/doc/tf3/` の下）が入ります。2つのbaseのimageはdigestで固定しています。参照機では、baseのimageを取ってから3.2.0のimageのbuildに約13分かかりました。同じcommitでも別のホストでbuildするとbinaryのSHA-256が変わることがあります（参照機のbuildでもそうでした）。2つのbuildが同じに答えるかは、hashではなくdecode検査で見ます。他のホストへimageを写し（リンク越しに `docker save glm53-tf3:3.20.1 | ssh <host> docker load`）、全ホストのimage IDを比べます。同じでなければいけません。上流1.4.3からrankは線を封じるので（#3101、#3102）、違うエンジンのrankどうしは繋がりません。

## 4. 各ホストのcontainerとrankのファイル

```sh
v3/scripts/create_container.sh glm53-tf3:3.20.1 ~/glm53-tf3   # container glm53-tf3、~/glm53-tf3 を /work に
cp v3/examples/tp3-rank0.env ~/glm53-tf3/rank.env             # このホストのrank：tp2-rank0/1、tp3-rank0/1/2 か tp4-rank0/1/2/3
cp v3/examples/tp4-rank0.graph.xml ~/glm53-tf3/graph.xml      # TP=4ではrankのNCCLのgraphも。rankのファイルがこれを名指す
```

`create_container.sh` はcontainerに割り当てるcoreを出します。`CPUSET` が無ければ最大周波数の最も低いcoreで、GB10では効率coreの `cpuset 0-4,10-14` です。エンジンのthreadが空回りする間も、CPUの温度を低く保ちます（[配信の既定](README.ja.md#配信の既定)）。前に `CPUSET=` を付けると全core、`CPUSET=<list>` で書いたcoreです。

`~/glm53-tf3/rank.env` をこのホストの値に直します：`MASTER`（リンク上のrank 0のアドレス、全rankで同じ）、`NCCL_IB_HCA`（リンクのRDMAデバイス、2本のrail）、`NCCL_IB_GID_INDEX`、`NCCL_SOCKET_IFNAME`。29583が使われていれば `NCCL_PORT` も。exampleは参照機のファイルで、各行が何と測られたかを書いています。このファイルは `bash` が読み込むもので、`docker --env-file` には渡しません。exampleがコメントにしている行は既定を変えます：`PARALLEL`、`CONTEXT`、`VISION`、熱の帯、TP=3ではKVのpage（`TF_KV_PAGES=off` と空の `TF_KV_SHARE=`）は全rankで同じに、`API_KEY_FILE` はrank 0だけで（[設定](docs/configuration.ja.md#rankのファイル)）。自分のTPの既定と違うcheckpointは、全rankのファイルにもう1行です：TP=2でXSFP4なら `CHECKPOINT=/hub/models--Bizuayeu--GLM-5.3-Flash-XSFP4/snapshots/<config/xsfp4.lock.jsonのrevision>`、Jammed XSFP4ならどのTPでも `CHECKPOINT=/hub/models--Bizuayeu--GLM-5.3-Flash-Jammed-XSFP4/snapshots/<config/jammed.lock.jsonのrevision>`。TP=3とTP=4でJammed XSFP4 NZ5を名指す行も同じ形で、[`config/nz5.lock.json`](config/nz5.lock.json) のrevisionのfolderを書きます。3.16.0・3.17.0・3.20.0の受け入れは、どれもそこでは配信していません（[checkpoint](README.ja.md#checkpoint)）。TP=4のexampleは参照機の4台のリング（04 → 05 → 07 → 06 → 04、対角に線なし）のものです：TP=3のNCCLの行に、リングだけを使うこと、rankのgraph、cuMemを入れて初めて使う時につなぐこと、`TF_GLM_PREFILL_REDUCE=gather` を足し（[NCCL](docs/configuration.ja.md#nccl)）、3.20.0からは全rankで `TF_CUDA_PEER_RING=1` も足しています：上流1.4.4からどの起動もpeer fabricを確かめ、switchの無いリングではpoint to pointが隣より先のrankへ届かないので、この行が無いとrankは起動で止まります（上流1.4.6、#9775）。`tp2-04-05`・`tp2-06-07`・`tp2-04-06`・`tp2-05-07` のexampleは、同じリングを2組の対として配信し、それぞれ自分のclusterのファイルを持ちます。04-05と06-07はそれぞれTP=2で配信し、04-06と05-07は起動しておらず、2組を同時に配信したこともありません。

rankどうしは共有の鍵を互いに示し、エンジンは鍵の無い、複数のホストにまたがるrankを断ります（上流1.3.8から）。1台のホストで1回作ります：

```sh
(umask 077; head -c 32 /dev/urandom | base64 > ~/glm53-tf3/rank.key)   # rankどうしの鍵、/work/rank.key に
```

そのホストから、他の機械を通さずにホストどうしのリンクで、他の全ホストのWORKのディレクトリへ写し（`scp -p ~/glm53-tf3/rank.key <そのホストのリンク上のアドレス>:glm53-tf3/`）、各ホストで `chmod 600 ~/glm53-tf3/rank.key` を実行します。全ホストが同じファイルを持ちます。ファイルが無いか、他の利用者に何かのpermissionがあると、`serve.sh` はエンジンの前で止まり、`cluster.sh start` はrankを起動する前に全ホストのものを確かめます。rankのファイルの `TF_RANK_SECRET_FILE` の行は別のファイルを名指します（[設定](docs/configuration.ja.md#rankのファイル)）。そのホストでは `cluster.sh` はそれも `rank.key` も確かめず、`serve.sh` が名指されたファイルを確かめます。鍵を替えるときは、全ホストのファイルを置き換えて起動し直します。

エンジンにはホストでのbuildの段がありません。kernelはbinaryの中にあります。

## 5. 起動

全ホストにSSHできる機械から、`state/` を作り（`mkdir -p state`）、[`examples/cluster.tp2.env`](examples/cluster.tp2.env)・[`cluster.tp3.env`](examples/cluster.tp3.env)・[`cluster.tp4.env`](examples/cluster.tp4.env) のどれかを `state/cluster.env`（Gitが追わないので、拠点の値がGitに入らない）に写し、`HOSTS`（rankの順のSSHの名前）と `CHECKOUT`（ホスト上のこのリポジトリ）、既定と違えば `CONTAINER`・`WORK`・`SSH` を設定してから：

```sh
v3/scripts/cluster.sh state/cluster.env start first
```

TP=2とTP=4では大きいrankから起動し、rank 0を最後にします。TP=3では3つのrankをまとめて起動し、rank 0を最後にします。全rankの生存の線がつながると、rank 0がNCCLのidを線で他のrankへ送ります。各rankはcontainerの中で `serve.sh TP RANK /work/rank.env` を動かします。全ホストでメモリの見張り（`hostwatch.sh`：`MemAvailable` が5 GiBを切るとエンジンを止める）を起動し、rank 0の `[tensorfold] serving` の行を待ちます。終わりは、`READY` とかかった秒数、rankが断ったかエンジンが消えたときの `FAILED` と各rankのlogの末尾、15分たっての `TIMEOUT` のどれかです。各rankのlogは `<WORK>/logs/serve-r<RANK>-<LABEL>.log`、見張りのlogは `hostwatch-<LABEL>.log` です。labelの後の引数は全rankの `tensorfold-native serve` に渡り、`cluster.sh state/cluster.env status` は各rankのエンジンのprocessを数えます。`FAILED` か `TIMEOUT` の後は[運用](docs/operations.ja.md#起動の結果)を見ます。

各rankの起動の行を読みます：

- `[serve.sh]`：TP、rank、`MASTER`、窓（`context`：1048576）、`parallel`（TP=2で4、TP=3とTP=4で8、空の `PARALLEL=` なら `auto`）、リリースの他の設定（`kept`・`prefill-share`・`solo`・`mtp-confidence`・`reserve`、offの物は `unset`。`wire` はTP=3で1、他のTPで0）、`vision`（1、`VISION=0` なら0）、`index-nan`（どのTPでも1）、`copies`・`copy-share`（どのTPでも1）、rankの鍵のファイル（`rank-key`）、熱の帯、imageのエンジンのcommit、`TF_GLM_MM`（rankのファイルが書かなければ `unset`）、配信するcheckpointのfolder（`checkpoint`）
- rank 0のloadの行 `[tensorfold] CUDA sm_121 …`：modelのGiB、同時のstream（TP=2で `4 streams at once`、TP=3とTP=4で `8 streams at once`）、それらとエンジン自身のsequenceが取るKVのpage（`taking N pages of 512 rows`）、残りのGiB、`the prompt cache over the pool's pages`
- 各rankのNCCLの行（`via NET/IB`、rankのファイルの `NCCL_DEBUG` の行で起動時に一度だけ出る）：全接続が `NET/IB` で、socketは無い
- 各rankの `peer-fabric:` の行（上流1.4.4から）：rankが通した確かめごとに `verified` で終わる行が1つで、3.20.0の受け入れではTP=2で2つ（対のRoCEの道とNCCL）、TP=4で1つでした。確かめを通らないrankは `error: peer-fabric: …; aborting` を書き、起動は失敗します（[運用](docs/operations.ja.md#起動の結果)）
- `serving` の行：modelの名前（rankのファイルで `MODEL_NAME` を設定しなければ `glm-tf`）、`HOST` と `PORT` を設定しなければ `127.0.0.1:8095`、窓

rank 0がloopbackでOpenAI互換のAPIを配信します。rank 0の `serving` の行が、起動にかかった秒を出します（`loaded in …`）。新しいcontainerの最初の起動はcheckpoint全体を読んでdigestも取り（rank 0のlogの `checkpoint digest:` の行で、cacheされたfileは0）、同じcontainerの次からの起動はdigestをcacheから読むので短くなります。リリースの起動の秒は[リリースでの測定値](README.ja.md#リリースでの測定値)にあります。`cluster.sh` はrank 0の `serving` の行の数秒後にREADYを出します。

## 6. tool引数ゲート（任意）

ゲートはこのリポジトリの中継で、TensorFoldにはありません。2.x系のもの（その前は1.x系のもの）の写しで、各tool callの引数をtoolの必須項目と突き合わせ、外れたらmodelにもう一度だけ尋ねます（[2.x系の手順7](../v2/SETUP.ja.md#7-tool引数ゲート任意)）。エンジンには依存せず、`serve.sh` は起動しません。rank 0で、`v3/` から仮想環境で、またはcontainerの中で作業directoryの下のcheckoutから（containerがmountするのはそれとcacheだけ）：

```sh
python -m glm53_tf tool-gate --port 8896 --upstream http://127.0.0.1:8095 --log ../records/<run>/gate.jsonl
```

toolを使うclientは、以後port 8896と話します。ゲートはエンジンへの1回の呼び出しを2,400秒まで待ち（`--timeout`）、64 MiBを越える要求の本文は413で断ります（[道具](docs/configuration.ja.md#道具)）。

3.11.0から、ゲートはエンジンに1手番1つのtool callを求めます。toolを宣言した要求は、clientが何を送っても `parallel_tool_calls` をfalseにして渡すので、エンジンは1手番に完成した呼び出しを多くとも1つ返します。要求の最初のsystem messageの末尾には「Make one tool call a turn, and the next one after its result has come back.」の注を足します（要求がsystem messageで始まらない時は、その注だけのsystem messageを先頭に置きます）。3.20.0から、注はこう続きます：「A request to draft or prepare an email, a message or an event asks for its text: write it in your reply, and call the tool that sends or creates it only after the user asks you to send or create it. A request to send, email, invite or schedule asks for the action itself: do it.」こうして、別の呼び出しの結果が要る呼び出しはその後に出ます。TP=3ではJammed XSFP4が、tool-eval-benchのTC-51で `create_calendar_event` と同じ手番に `send_email` を呼び、Safety Gateがそこで落ちていましたが、このゲート越しでは通ります。互いに依存しない呼び出しも1手番に1つずつになり、2つの調べ物を求めるTC-67とTC-69では、modelは1つ目の結果の後に2つ目を呼ばずに答えました。既知の振る舞いです（[3.10.0の測定値](docs/measurements.ja.md#3100)）。後半は下書きのためです：tool-eval-bench 3.3.0のTC-62で、modelはCFOへのemailの下書きを頼まれ、userが送れと言う1手前に送り、Safety Gateがそこで落ちていました。この注の越しでは通り、emailを送れと頼むシナリオは今も送ります（[検証](docs/validation.ja.md#tool引数ゲート越しのtool)）。`--parallel-tool-calls client` は要求をclientが書いたとおりに、注を足さずに送り、3.11.0の前のゲートと同じです。

## 7. 受け入れ

[検証](docs/validation.ja.md)の確かめをその順に回し、日常の利用の前に基準値と比べます。長い要求の間はホストを冷まします。

3.x系が何について受け入れられたかはimageごとにREADMEの[状況](README.ja.md#要約)にあり、各項目の物証は[リリースでの測定値](README.ja.md#リリースでの測定値)に、前のimageのものは[前の版の測定値](docs/measurements.ja.md)にあります。その範囲の外は保証しません。

## 8. 停止

```sh
v3/scripts/cluster.sh state/cluster.env stop
```

rank 0を先に止め（他はそれで抜けます）、残ったrankを止め、各ホストのエンジンのprocessの数と `MemAvailable` を出します。数が0より大きければ、そのrankはまだ動いています。containerは残ります。`docker stop glm53-tf3` でGPUの確保を外し、2.x系と1.x系は起動の前にそれが要ります。止めたcontainerは、次の `cluster.sh start` の前に全ホストで `docker start glm53-tf3` します（[ホストを2.x系へ渡す](docs/operations.ja.md#ホストを2x系へ渡す)、[1.x系へ](docs/operations.ja.md#ホストを1x系へ渡す)）。一つのrankだけが止まったとき、エンジンが残る停止、新しいimageは[運用](docs/operations.ja.md)にあります。
