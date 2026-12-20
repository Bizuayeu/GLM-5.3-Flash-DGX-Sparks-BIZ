# 決定（3.x）

[English](decisions.md) · [3.x系の概要](../README.ja.md) · [設定](configuration.ja.md) · [検証](validation.ja.md)

3.x系が何を選び、何を選ばなかったか、いつ、測った効き目と、何が起きれば見直すかです：[2.x系の決定](../../v2/docs/decisions.ja.md)の3.x系版です。配信の既定の理由はREADMEの「…にする理由」の段落（[配信の既定](../README.ja.md#配信の既定)）が持ち、行はそれを写さずにリンクします。効き目はGPUのclockの上限の下の参照機で、行が名指すbuildで測りました。リリースの値は[リリースでの測定値](../README.ja.md#リリースでの測定値)と[前の版の測定値](measurements.ja.md)にあります。「—」は記録が無いことを表します：測った効き目が無いか、決定を見直させるものが無いかです。

## エンジン

| 決定 | 日付 | 測った効き目 | 見直すとき |
|---|---|---|---|
| TensorFoldのネイティブエンジン（ZigとCUDA、kernelはbinaryの中）で配信し、Pythonのエンジンの2.x系と並べる | 2026-10-18（3.0.0） | 上流はPythonのエンジンを凍結し（issue #286）、GLMをネイティブの方で配信します。tokenはネイティブエンジン自身のもの（別のkernel、BF16のKV）なので、二つの系列はNLLで比べます：3.0.0のNLLは、2.x系の基準値と領域ごとに0.021以内でした（[2.x系との違い](../README.ja.md#2x系との違い)） | — |
| 上流のリリースに付いていく。他の利用者にも役立つものは上流へpull requestで出し、残りをrelease branchが持つ | 3.0.0〜3.20.0 | 上流1.0.12（3.0.0）、1.1.1（3.1.0）、1.1.2（3.3.0）、1.1.3（3.6.0）、1.1.5（3.8.0）、1.2.1（3.9.0〜3.11.x）、1.2.7（3.12.0〜3.15.0）、1.2.10（3.16.x）、1.4.2（3.17.0〜3.19.0）、1.4.7（3.20.0）。この系列の#1016・#1017・#1018は1.1.1で上流自身のものになり、#1179のpatchは3.3.0〜3.5.xが持って1.1.3から上流自身のものです。#1050（FP4-Localの読み込み）は3.6.0のrelease branchが持ち、#1163・#1211・#1178と共に1.1.5から上流自身のものなので、3.8.0のrelease branchはtagそのもので、3.9.0も同じです。#1352・#1404・#1424は1.1.9で、#1516・#1524・#1616・#1636は1.2.0で、#1823は1.2.1で上流自身のものになりました。3.10.0のものは1.2.1に `csf0_v1` の6つのcommitを足したもので、上流は2026-11-04にこれらをmainに取り込み（#2041）、1.2.3からのリリースが持っています。3.12.0のものはこの系列のcommitを持たず、1.2.7そのものです。3.16.0のものは1.2.10そのもので、Jammed XSFP4 NZ5の `NVFP4_NZ5` の形を読む上流の最初のリリースです（#2894）。#3249（測る窓の幅ごとに選ぶexpertの形）は1.3.2で、#3543（`NVFP4_NZ5` のkernelの契約の+5の試験）は1.3.3で、#3333（`TF_GLM_COPY_SHARE`）は1.4.2で上流自身のものになり、3.17.0のものは1.4.2そのもので、3.18.0と3.19.0もそれを使います。3.20.0のものは1.4.7そのもので、この系列の#7897（写しoffの時、sampleしたMTPのdraftを深さごとに見た一致で値付けする。1.4.6から上流自身のもの）を持ち、#7829（`TF_GLM_LINK_GRAPHS`）は上流でまだopenです | — |
| 上流が既定でonにしたswitchを、そのまま受ける（リリースのファイルはどちらも設定しない）：prompt chunkの索引器を専用のkernelに載せること（`TF_GLM_INDEX_CUDA`、#3159）と、decodeの窓のDSAの選びを多くのblockでまとめること（`TF_GLM_DSEL`、#2722）。どちらも上流1.2.9から既定でon | 2026-11-19（3.16.0） | 両方を `0` にしても、TP=2のdecode検査のtokenは同じでした。TP=4では、1つずつ別の起動で、`TF_GLM_INDEX_CUDA=0` は199,307・499,254・1,035,295 tokenのprompt、`TF_GLM_DSEL=0` は199,307 tokenのpromptで、返答が同じでした。`TF_GLM_INDEX_CUDA=0` では1,035,295 tokenのpromptの最初のtokenが624.9秒（専用のkernelでは587.3秒と578.7秒）、499,254 tokenのpromptが280.4秒（272.9秒と270.0秒）でした。TP=3ではswitchを切った起動を取っていません。3.12.0は索引器のkernelを次のリリースへ回していました（[設定](configuration.ja.md#各rankが読み比べないもの)） | これらをonにした起動でtokenが変わるか、遅くなるリリース |
| 全てのリリースのファイルで `TF_GLM_INDEX_NAN=1`、上流の既定はoff（上流1.4.2）：GLM-Flashの索引のscoreのkernelが、NaNの内積を0にせずNaNのまま残し、有限のscoreは同じbitのまま（同じ式を同じ順で） | 2026-12-10（3.17.0） | 3.17.0の受け入れで、3つともoffの起動と1回ずつ、交互ではなく：TP=2・TP=3・TP=4のどれでも、decode検査のhash、`bench --kinds edit` の返答、同時のgreedyの返答は同じでした。`bench --kinds decode` はどのTPでも全てoffの2%以内で、TP=4ではexpertの形と窓の値付けが同じでした（[3.17.0の測定値](measurements.ja.md#3170)） | onにした起動が `0` より遅くなるか、NaNのscoreで説明できないtokenの違いが `0` と出るとき |
| 3.20.0から全てのリリースのファイルで、確かめる写しのdraftをonに。`TF_GLM_COPIES=1` と `TF_GLM_COPY_SHARE=1`、上流自身の値はoff（3.17.0〜3.19.0は両方を `0` と書いた）：根と文脈の写しをtargetが確かめ、`TF_GLM_COPY_SHARE=1` は共有のroundの写しが、単独の時の伸び方で、そのstreamのroundの行の取り分まで伸びる（この系列の#3333、上流1.4.2） | 2026-12-10（3.17.0、off）、2026-12-19（3.20.0、on） | 3.17.0の初めの受け入れは写しをonで回しました：上流1.4.2で `MTP_CONFIDENCE=0.5` のとき、1本のstreamのdecodeがTP=3で19〜20%（78.72に対して63.29 tok/s）、TP=4で（94.28に対して76.12、どちらもclassicのexpertを名指した起動）遅くなり、tokenは同じで、TP=3では `TF_GLM_COPIES` だけでそうなりました：`MTP_CONFIDENCE` がある時、写しはMTP headに毎roundで15段のdraftを引かせます（[TensorFold #7527](https://github.com/ashhart/TensorFold/issues/7527)）。それで3.17.0は、上流と同じく写しをoffと書きました（#1910）。上流は1.4.3で#7527を直しました（#7667）。3.20.0のエンジンでは、tokenは同じまま：TP=3ではoff・on・on・offの順に、`bench --kinds decode` がoff 83.41に対してon 81.56 tok/s（2回目のoffだけでは81.89）、`bench --kinds edit` が199.40に対して205.24、TP=4ではoff・on・on・offで、93.73と96.04に対して93.37と94.32（平均で1.1%遅い）、247.97と248.29に対して258.59と258.59、`MTP_CONFIDENCE` を切るTP=2ではon・off・onで、56.44に対して55.68と56.46（平均で0.7%遅い）、143.73に対して150.17と149.80でした。TP=3のsparkDashのdecodeのbenchmarkは、腕ごとに2回の起動の全roundの中央値で、写しありに1本でoffの速さの0.989〜1.062倍、JSONの4本と8本でoffの合計の速さの1.110倍と1.136倍、ほかで0.977〜1.010倍を出しました。リリースのファイルは、どのTPでも写しをonにします。1本の `bench --kinds decode` の増減はどのTPでも同じ設定の起動どうしのばらつきの内で、編集はどのTPでもroundが65から63に減り、JSONの4本と8本ははっきり速くなったからです（[NaNのscoreと写しを使う理由](../README.ja.md#配信の既定)） | リリースの受け入れで、写しのonがgreedyのtokenを変えた時、またはoffに対する1本のstreamの遅れが3.20.0より大きい時（TP=3は `bench` で2.2%、2回目のoffとだけ比べると0.4%で、sparkDashではcodeで1.1%、他の種では速い。TP=4で1.1%、TP=2で0.7%） |
| TP=3をswitchの無いリングで、bootstrapは管理用のWi-Fiに載せずに：rank 0のNCCLのidをrankどうしの生存の線で。この系列の#1178からの上流のもの | 2026-10-18（3.0.0）。上流のbootstrapは3.8.0から | `NCCL_COMM_ID` があると、NCCLのbootstrapはrank 0のsubnetに入るinterfaceを探し、リングの点と点の `/32` のアドレスではそれを持つのがrank 0のホストだけです。bootstrapは管理用のWi-Fiに載せません（`/32` を置く前は、Wi-Fiがそれを運んで不安定でした：[3台をリングにつなぐ](../../docs/qsfp-network.ja.md#8-3台をリングにつなぐ)）。3.0.0〜3.7.0はidをファイルで渡し（`TF_GLM_NCCL_ID_FILE`、この系列のcommit）、線がつながると各rankが `NCCL_COMM_ID` をNCCLの環境から外しました。上流が2026-10-25に#1178を取り込んだので、他のrankはidを線で受け取り、`NCCL_SOCKET_IFNAME` を名指すとNCCLの最初の呼び出しの前に `NCCL_COMM_ID` を外します | — |

## checkpoint

| 決定 | 日付 | 測った効き目 | 見直すとき |
|---|---|---|---|
| XSFP4（このリポジトリのmaintainerによるNVIDIAのFP4-Localの派生）：3.3.0で二つ目の選択、3.4.0から既定。精度を第一とする上流の隣で、この系列が目指すのは、量子化に何ができるか、FP4-Localのメモリの大きさとdecodeの速さを含めて調べること | 2026-10-23（3.3.0、3.4.0） | このエンジンで同じ文書について、XSFP4はtop-1の一致・NLL・KLのどれでもNVIDIAのNVFP4よりBF16に近く、どちらのTPでもそうで、rank 0で約3.9 GiB軽い（[checkpoint](../README.ja.md#checkpoint)） | — |
| XSFP4だけ：NVIDIAのNVFP4と、その組み直しで3.x系では受け入れていない公開したAXLの重みは、3.x系の選択から外れる。1.x系と2.x系は持ち続ける | 2026-10-24（3.6.0）、3.9.xまで | FP4-Localが出て、この系列でNVIDIAのNVFP4を使う人は少ないと判断しました。受け入れは毎回一つのcheckpointになります。rankのファイルの `CHECKPOINT` は今も別のfolderを名指せますが、受け入れの外です | — |
| XSFP4の横にJammed XSFP4を、`CHECKPOINT` の1行で：3〜44層のrouted expertを入力32個ごとのblockのスケールにし、fileでもGPUでも行に1つのbaseとblockごとの4 bitのoffset（`csf0_v1`）で持ち、この系列のrelease branchの5つのkernelで読む。XSFP4は既定のまま：この形を読むのはこの系列のエンジンだけで、返答も違う | 2026-11-03（3.10.0）、既定は3.11.xまで | 同じimageでTP=2の各ホストで6.58 GiB、TP=3のrank 0で4.50 GiB軽く、BF16への近さを代価にする（[checkpoint](../README.ja.md#checkpoint)）。TP=3では同じreserveでpoolが窓3本を取る。2本に保つにはrankのファイルにもう1行要る（3.16.0のエンジンからは、起動の計画が保持する状態のslotを先に置くので、何も足さずに2本のまま：上流1.2.10、#3125）。draftなし、1本のstream、40,960 tokenの窓で、これらのcommitのbuildと3.8.0の他の設定：TP=2では同じ値をblock 16で持つ形に比べてdecodeが0〜+0.4%、prefillの時間が1.2〜1.4%短く、TP=3では3.8.0のエンジンのXSFP4に比べてdecodeが−0.3〜−0.2%、prefillの時間が0.6〜1.5%短い | 3.12.0のTPごとの既定（下）で閉じた：上流のリリースは1.2.3からcommitを持つ（#2041） |
| TPごとの既定：TP=2はJammed XSFP4、TP=3とTP=4はXSFP4。各リリースのファイルがlockのrevisionでfolderを名指し、`download`・`verify-download` は `--tp` か `--checkpoint` のどちらかを要し（どのTPにも合うcheckpointは無い）、`CHECKPOINT` の1行でもう一方を配信する | 2026-11-07、3.12.0 | 上流のリリースは1.2.3から `csf0_v1` を読み、TP=2ではJammed XSFP4のrouted expertが各ホストで6.58 GiB少ない（[checkpoint](../README.ja.md#checkpoint)）。3.12.0からTP=2の受け入れはJammed XSFP4のもの（[受け入れ](validation.ja.md)） | TP=2は3.16.0の既定（下の行） |
| TP=2の既定をJammed XSFP4 NZ5に：Jammed XSFP4の並びのまま、code `0b1000` を+5と読み、それを使うようにexpertを合わせ直したもの。TP=3とTP=4はXSFP4のまま、TP=2でも `CHECKPOINT` の1行でJammed XSFP4かXSFP4を配信する | 2026-11-13、3.16.0 | 上流のリリースが1.2.10から `NVFP4_NZ5` を読むので（#2894）、エンジンは上流そのもののまま。fileの大きさはJammed XSFP4と同じで、TP=2のrank 0のmodelも同じ84.79 GiB。Jammed XSFP4よりBF16に近い：このエンジンのTP=2では、[checkpoint](../README.ja.md#checkpoint)の128文書で、NLLの上がりが+1.08%対+1.35%、KLの下限が0.0463対0.0482で、どちらの差も文書ごとの95%区間が0より下。エンジンの外（PyTorch、全語彙）でもKLが0.0440対0.0470（[モデルカード](https://huggingface.co/Bizuayeu/GLM-5.3-Flash-Jammed-XSFP4-NZ5)）。エンジンの上のTP=2では、同じimageでそれぞれ1回の起動：promptが1,504.4 tok/s対1,525.4、NLLの検査の16文が 2.5517 / 2.9273 / 1.3136 / 0.6200 対 2.5349 / 2.9247 / 1.3125 / 0.6235（8文で高く8文で低い）。tool引数ゲートなしのtool-eval-benchは、93でSafety GateをTC-51で落とす（Jammed XSFP4は92で合格。40,960 tokenの窓、1本のstream、visionなし）。3.11.0のゲート越しでは合格（[受け入れ](validation.ja.md#jammed-xsfp4-nz5)） | — |

## 窓とstream

3.9.0の行は、既定を選んだ腕の比べを示します。GLMのファイルが1.2.1と同じ上流のmain `9e8c368b0` の上で、腕を1つ前に積み上げて各2回起動し、TP=3はリングで、TP=2はその2台で測りました。リリース自身の値は受け入れのものです。

| 決定 | 日付 | 測った効き目 | 見直すとき |
|---|---|---|---|
| TP=2の窓は3.4.0まで245,760 token、3.5.0から524,288、3.9.0から1,048,576 | 2026-10-18（3.0.0）、2026-10-23（3.5.0）、2026-11-02（3.9.0） | [TP=2を1,048,576にする理由](../README.ja.md#配信の既定)：245,760はBF16のKVでNVIDIAのNVFP4の隣に1本のstreamが収まるほぼ最大でした。XSFP4では524,288が1本のstreamとprompt cacheを収め、499,254 tokenのpromptが入りました。3.9.0から窓はKVのpoolのpageで、systemに9 GiBを残すとモデルの上限の1,048,576 token全部が入ります。エンジン自身の12.2 GiBでは余地が12.0 GiBで、そのpageの12.77 GiBに足りません。3.5.0のimageでのA/Bは、どちらの窓でもeditの速さが同じでした（[3.5.0の測定値](measurements.ja.md#350)） | エンジンが、Pythonのエンジンのfamilyのように、起動時の空きメモリからGLMの窓を決める → それに任せる |
| TP=3の窓は1,048,576 token | 2026-10-18（3.0.0） | 2.x系と同じく、モデルの上限 | — |
| エンジン自身の選択ではなく、一度に一要求（`PARALLEL=1`） | 2026-10-18（3.0.0）、3.8.xまで | `--parallel` を設定しないと、streamとprompt cacheは起動ごとに変わりました。TP=3では、ある起動が2本のstreamと0.1 GiBのprompt cacheを取り、1本なら16 GiBを保ちました | 3.9.0の既定（下）で閉じた |
| 配信の既定をTPごとに、`serve.sh` がrankのファイルの前に読むTPごとのファイルに置く：TP=2は1人がagentと続ける長い会話、TP=3は複数の人の同時利用。rankのファイルは運用者が写すので、新しいimageで既定が動くようにそこには書かない | 2026-11-02（3.9.0） | TPごとに違う設定は[配信の既定](../README.ja.md#配信の既定)にあります。`serve.sh` は解決した値を出し、受け入れはその行をファイルと照らします | — |
| TP=2で4本、TP=3で8本のstream（`PARALLEL`） | 2026-11-02（3.9.0） | [TP=2で4本、TP=3で8本にする理由](../README.ja.md#配信の既定)。TP=2の1本から4本：32K tokenのpromptに6〜8秒で来た短い要求 16.05 → 1.31秒、別々の4つのpromptの同時 36.86 → 54.36 tok/s、decode −0.4%。TP=3の4本から8本：別々の8つのprompt 79.59 → 93.25 tok/s、その最初のtokenの最悪 17.24 → 1.77秒、rank 0の起動後の空き 9.31 → 7.98 GiB。3.9.0のimageで、32K tokenのpromptに6〜8秒で来た短い要求の最初のtokenはTP=2で1.20秒、TP=3で1.38秒でした | 長い会話が同時に並び、この大きさが残すより多くのpoolを求める → その負荷を測る |
| prompt cacheをKVのpoolのpageに：`TF_GLM_KV_SHARE` をTP=2で16、TP=3で32（3.12.0から `TF_KV_SHARE`、#2211） | 2026-11-02（3.9.0） | [prompt cacheをpoolのpageに置く理由](../README.ja.md#配信の既定)。TP=2で400K tokenのpromptの再送 310.41 → 2.22秒、rank 0の起動後の空き 11.81 → 13.73 GiB。TP=3で64K tokenのprompt 36.52 → 1.75秒、128K tokenのprompt 72.4 → 2.08秒、起動後の空き 11.53 → 10.08 GiB。stream 1本に4状態はエンジン自身の線で、その下では動いているstreamが互いの状態を追い出すと警告します。3.12.0のエンジン（上流1.2.5、#2358）からは、保持する状態が起動の計画のslotに1つずつ入り、cacheの残りはpoolのpageになります：3.12.0の受け入れでは、既定のcheckpointで、TP=2で16のslot（3.6 GiB）、TP=3で32のslot（5.3 GiB）が全部入りました。TP=2のXSFP4は余地に入る12、TP=3のJammed XSFP4は8で、`--prompt-cache-gib 6` なら32全部が入ります。3.16.0のエンジン（上流1.2.10、#3125）からは、エンジン自身の窓の先の窓よりslotが先です：3.16.0の受け入れでは、TP=3のJammed XSFP4が `--prompt-cache-gib` なしで32全部、既定のcheckpointはTP=2・TP=3とも前と同じく全部、TP=2のXSFP4は12でした | — |
| streamがdecodeしている間のpromptの取り分を0.7に（`TENSORFOLD_PREFILL_SHARE`） | 2026-11-02（3.9.0） | [promptの取り分を0.7にする理由](../README.ja.md#配信の既定)。32K tokenのpromptの横のdecodeのtokenの間隔の中央値はTP=2で1,484 → 46 ms、TP=3で1,221 → 37 ms（同じpromptの3本。0.7で別々のpromptの3本では62 msと47 ms、3.11.4）。そのpromptは23.9 → 32.8秒、19.8 → 27.3秒で、払うのは何かが横でdecodeしている間だけです | — |
| 広いpromptのpass（`TF_GLM_CHUNK_SOLO`）をどちらのTPでも使わない | 2026-11-02（3.9.0） | [TP=2を1,048,576にする理由](../README.ja.md#配信の既定)。TP=2の524,288 tokenで、8Kから128K tokenのcoldのpromptが6.1〜7.5%早く、32K tokenのpromptの途中の短い要求 1.31 → 2.45秒、rank 0の起動後の空き 13.46 → 11.87 GiBで、窓全体に要る余地を取ります。TP=3では他のstreamがdecodeしている時間が長く、coldのpromptの得はwireの上で3.2〜3.4%、wireなしで7.3〜8.4%です。wireの余分な時間は脇のstreamのやり取りにあり、passが倍になると延びます。後の上流の測り（TP=3の既定、v1.2.1のbits、#1994、2026-11-04）では、全rankの `TF_GLM_OVERLAP_PIECES=8` で、wireの上のsoloの得が既定の3 pieceの1.7〜3.6%から6.1〜7.8%になりました（比べる相手は3 pieceでsoloなしのwire、返るtokenは同じ）。soloなしの8 pieceは3 pieceから1%以内でした | 短い窓なら余地ができる → 全rankのファイルに `TF_GLM_CHUNK_SOLO=4096`、その時に測る。上流が#1423を取り込む。その組はこれと1つのserverに同居しない → 測って選ぶ。8 pieceと一緒のsoloをTP=3で複数の人の負荷のもとで測る → それでTP=3のpassを決める |
| TP=3で `--mtp-confidence 0.5`、TP=2ではしない | 2026-11-02（3.9.0） | [TP=3でwireとdraftの確率を使う理由](../README.ja.md#配信の既定)。TP=3でdecode 51.13 → 53.65 tok/s、別々の4つのprompt 70.39 → 74.77 tok/s、sampledの1本は変わらず、悪くなった行はありません。TP=2では、その使い方であるsampledの1本は同じdraftを取り、4本のgreedyのcodeは遅くなりました | — |
| TP=3でwire（`TF_GLM_ROCE_MULTI=1`）。上流の既定はoff | 2026-11-02（3.9.0） | [TP=3でwireとdraftの確率を使う理由](../README.ja.md#配信の既定)。decode 53.65 → 55.11 tok/s、sampledの1本は2.1〜2.3%速く、別々の4つのprompt +1.3%、coldのpromptは1.8〜2.0%遅くなります。wireなしの広いpassとの比べでは、decode 55.31対53.89 tok/s、coldの128K tokenのprompt 81.61対73.66秒で、maintainerはdecodeを選びました。準備に失敗すると起動が止まるので、起動が気づかれずに戻ることはありません | — |
| systemにTP=2で9 GiB、TP=3で3.11.xまで14 GiB・3.12.0から16 GiBを残す（`TENSORFOLD_MEMORY_RESERVE_GIB`） | 2026-11-02（3.9.0）、2026-11-08（3.12.0） | 9 GiBは[TP=2を1,048,576にする理由](../README.ja.md#配信の既定)で、rank 0の起動後の空きは8.03 GiBです。 [TP=3で16 GiBにする理由](../README.ja.md#配信の既定)。エンジンの12.2に対して13 GiBの腕：pool 6,017 → 4,098 page、rank 0の起動後の空き 7.98 → 20.07 GiB、速さは同じか最大1.0%上。3本目の窓に要る余地に対して13 GiBは0.15 GiB下、14 GiBは1.25 GiB下で、起動ごとの揺れより離れます。2026-11-07からホストはメモリを1.50 GiB多く報告します：14 GiBでは余地が39.3〜39.5 GiBと3本目の窓に要る38.85を超え、poolは5,989〜6,017 page、rank 0の空きは約10.3 GiBでした。16 GiBでは37.2〜37.5 GiB、4,098 page、空きは22.1〜22.5 GiBです。poolがcacheの残りも取る3.12.0の受け入れでは、TP=3の16 GiBで余地36.8〜37.2 GiB、4,706〜4,780 page、空き16.5〜17.1 GiB。TP=2の既定のJammed XSFP4では、9 GiBで余地23.2〜23.3 GiB、2,961〜2,981 page、空き9.1〜9.5 GiB、エンジン自身の12.3 GiBで余地20.0 GiB、2,451 pageで、どちらも窓の2,052を超えました。3.16.0の受け入れでは、TP=2の既定のJammed XSFP4 NZ5で、9 GiBが余地23.1〜23.3 GiB、2,948〜2,982 page、起動後の空き9.1〜9.4 GiB、検査が走っている間は8〜9 GiB（memory guardの5 GiBより3 GiB上）で、9 GiBのままにしました（2026-11-19）。TP=3のXSFP4では、16 GiBで余地37.0〜37.2 GiB、4,745〜4,766 page、起動後の空き16.5〜16.6 GiB、検査が走っている間の最低は15 GiBで、16を下回りました（3.12.0は16。ホストのtelemetryでは15.63 GiBと15.99 GiBで、poolが39 page、modelが0.10 GiB大きくなった分です。止めるたびに空きは戻りました）。reserveは計画が起動の時に残す量で、床はmemory guardの5 GiBなので、16 GiBのままにしました（2026-11-19） | 長い会話が同時に並び、3本目の窓のpageを使う → その負荷を測る |
| 要求が指定しないときの応答の上限32,768 tokenとeffort `high` | 2026-10-18（3.0.0） | 2.x系から引き継ぎ（[2.x系の決定](../../v2/docs/decisions.ja.md#窓上限範囲)）、3.x系では測り直していません。XSFP4のchat templateが、NVIDIAのもののように名前の無いeffortを `max` にするかは記録がありません | — |

## KV cache

| 決定 | 日付 | 測った効き目 | 見直すとき |
|---|---|---|---|
| latentとindexのkeyをBF16、エンジンの既定で、基準として | 2026-10-18（3.0.0） | 上流はネイティブエンジンの劣化するcacheを断りました（issue #309と#401、2026-10-06：bf16のcacheとfp32の和）。BF16なら上流のkernelとそのtokenを保ちます。tokenあたり2.x系のFP8のcacheの約2倍を取るので、TP=2の窓はXSFP4まで2.x系より短いものでした（[TP=2を1,048,576にする理由](../README.ja.md#配信の既定)） | — |
| エンジンの選べるFP8のlatent cache（`--kv-cache fp8`）をTP=2の1M tokenの窓で試し、既定にはしない | 2026-10-23、2026-12-10（3.17.0） | 1本のstreamがprompt cacheとともに1,048,576 tokenの窓に収まり、1,035,295 tokenのpromptは合言葉を見つけました。prefillは約5%長く、NLLはtextごとの区間の中で動き、decode検査のtokenはBF16のものと違います（[制限](../README.ja.md#制限)）。3.17.0の受け入れはKVのpage（`TF_KV_PAGES=on`、上流1.4.2）でもう一度試し、poolのpageに窓が2本入りました（[リリースでの測定値](../README.ja.md#リリースでの測定値)）。TP=3では試していません | 上流が、保留としているこのcacheの質とデバイスの確かめを終える |

## 熱

| 決定 | 日付 | 測った効き目 | 見直すとき |
|---|---|---|---|
| どれかのrankの最も熱いzoneが92 °Cを超えている間、prefillはchunkの合間で全rankが88 °C以下になるまで待つ。既定で有効（2.x系の帯） | 2026-10-18（3.0.0） | 2.x系での導き（[2.x系の決定](../../v2/docs/decisions.ja.md#熱)）。3.x系では導き直していません。3.0.0の前、ネイティブエンジンのTP=3で、待たない1,035,295 tokenのpromptは1台を94〜97.7 °Cに保ち（2秒おきの読みの478回が94 °C以上）、帯の代価はその初tokenの10.1%でした（1,017.1秒に対して1,119.6秒）。帯を下げる（86/82/87）と、待ったpromptが26〜89%遅くなり、そのpromptの最高温度は下がりませんでした（[効率coreにする理由](../README.ja.md#配信の既定)） | 帯だけで94 °C以上を読むことがある（暑い部屋、続けてのprompt） → 同じbinaryで天井と比べる |
| 93 °Cの天井への見込み（`TF_HEAT_CEILING`、この系列のcommit）を3.0.0〜3.2.0に入れ、3.3.0で外す | 2026-10-18（3.0.0）、外したのは2026-10-23（3.3.0） | 同じTP=3の試しで、あり・なしのpromptの初tokenは1,121.0秒と1,119.6秒、最も熱い読みは93.3 °Cと93.0 °Cで、どちらも94 °Cに届きませんでした：その10回の待ちは帯の9回に置き換わっただけです。3.2.0のTP=3の受け入れでは、帯の10回の隣で、91.3〜91.9 °Cで7回待ちました。持ち続けると、rebaseのたびにforkのcommitと、上流と違う設定の並びが要ります。上流は天井の代わりに、この系列の帯についてのrunbookのpull request（#988）を取り込みました | 上と同じ |

## core

| 決定 | 日付 | 測った効き目 | 見直すとき |
|---|---|---|---|
| 全てのcontainerを効率coreに（`CPUSET` 無し：最大周波数の最も低いcore） | 2026-10-18（3.0.0）、3.1.0でも | [効率coreにする理由](../README.ja.md#配信の既定)：rankごとに空回りするエンジンの2本のthreadがCPUのzoneを温めます。全coreでは、長く続く返答が3.0.0のエンジンで熱の見張りの止める温度に達し、3.1.0のエンジンで1 °C以内に迫りました。上流のrunbookも1.1.1から、GB10の各rankに同じcoreを挙げています | #1053（rank 0にstreamが無い間、待つrankを眠らせる）が1.1.2から入っている → containerにまだそのcoreが要るかを測り直す：全coreで40本の返答と2つの同時の要求（[Next Action](../README.ja.md#next-action)） |

## draft

| 決定 | 日付 | 測った効き目 | 見直すとき |
|---|---|---|---|
| checkpointのMTP headが、エンジン自身の深さの方針でdraftする。DFlash2のdrafterも固定の深さも使わない | 2026-10-18（3.0.0） | DFlash2のdrafterの重みはCC BY-NC-ND 4.0（非商用）で、2.x系と同じ判断です（[2.x系の決定](../../v2/docs/decisions.ja.md#draft)）。深さの方針はエンジンのcoreのもので2.x系のものではないので、2.x系の深さの測定は当てはまりません。3.x系での深さの比べは記録がありません | — |

## fabric

| 決定 | 日付 | 測った効き目 | 見直すとき |
|---|---|---|---|
| TP=4（試験的）：switchの無い4台のリングで、TP=3のNCCLの行に、リングだけ・rankごとのgraph・cuMemを入れて初めて使う時につなぐこと・`TF_GLM_PREFILL_REDUCE=gather` を足し、配信の値はTP=3のものでwireを切り、14 GiBを残す（[NCCL](configuration.ja.md#nccl)）。3.20.0から全rankで `TF_CUDA_PEER_RING=1` | 2026-11-07〜2026-11-10、3.12.0。2026-12-19、3.20.0 | 2026-11-07から上流のmainで、参照機の4台のリングがこの行で起動して配信し、隣どうしの全channelが `NET/IB` だった。`split` は4台のリングを起動時に止め、そこのwireは上流の試験的なrelayを通り、その最後のheadで1本のdecodeがNCCLより2〜3%速く、4本とcoldのpromptは同じ速さだった。ここでは既定として測っていない。どの値も4台では詰めていない。上流1.4.4からどの起動もpeer fabricを確かめ、このリングではpoint to pointが隣より先のrankへ届かない：3.20.0の受け入れでは `TF_CUDA_PEER_RING=0` がリングを起動で止め（`peer-fabric: rank 1/4: PeerFabricCopy; startup refused`）、`1`（上流1.4.6、#9775）で起動し、各rankが確かめを1つ通した行を書いた | `config/tp4.env` を4台で詰めた時 |
| 2.x系からのNCCLの設定：リンクごとに2本のrail、4 channel、IBのtransportを明示、TP=3ではsubnet-aware routingとNCCL自身のIBのtransport（[NCCL](configuration.ja.md#nccl)） | 2026-10-18（3.0.0） | 2.x系で測ったもの（[2.x系の決定](../../v2/docs/decisions.ja.md#fabric)）。ネイティブエンジンではメモリだけを測り直しました：上流1.1.0のTP=2で245,760 tokenの窓のとき、NCCL自身の64 channelは起動時に4.0 GiBを残し、4 channelでは5.3〜5.8 GiBで、1.3〜1.8 GiB多く、2.x系の1.5 GiBと合います。4 channelと64 channelの速さ、rail、routing、pluginは測り直していません。3.x系のどの起動も、全ての接続が `NET/IB` でした | — |
| どのgroupもrankどうしの鍵を持つ（`TF_RANK_SECRET_FILE`、rankのファイルが別のものを名指さなければ全ホストの `/work/rank.key`）：上流1.3.8から（#3041）、複数のホストにまたがるrankは共有の鍵を示し、ここのgroupはどれもホストにまたがります。ファイルが無いか他の利用者に開いていると、`serve.sh` と、先に全ホストを見る `cluster.sh start` が、エンジンの前で止まります | 2026-12-10（3.17.0） | — | 上流が、複数のホストにまたがるrankに鍵を求めなくなるとき |

## 画像と動画の入力

| 決定 | 日付 | 測った効き目 | 見直すとき |
|---|---|---|---|
| 画像と動画を既定で有効に（`VISION=1`、エンジンの `--vision`）。2.x系が画像を受けるのと同じく、towerが窓やprompt cacheを大きく削らないことを条件に | 2026-10-20（3.2.0） | imageを作る前に、TP=2の245,760 tokenの窓で測りました：towerはrank 0で1.27 GiBを取り、窓は保たれ、prompt cacheは4.4〜5.4 GiB（textだけでは5.2〜6.3 GiB）だったので、既定は有効のままです（[変更履歴](../CHANGELOG.ja.md)の3.2.0）。窓が524,288になったとき、この条件は言い直していません | towerが窓かprompt cacheを大きく削る |

## 3.x系で未評価のもの

開いた項目：3.x系では、どちらの結果もありません。

- **要求と入力。** 長い会話が同時に何本も並ぶ負荷、画像と動画のURL（`--vision-urls`）、`/v1/responses` と `/v1/messages`、harnessとの統合（[制限](../README.ja.md#制限)）。
- **エンジンの設定。** [設定](configuration.ja.md)が回したと名指すもの以外の全てのエンジンの設定：`TF_ROCE*`・`TF_GLM_PREFILL_REDUCE`（TP=4では `gather`）などは既定のまま回り、`TF_GLM_PROMPT_K=shape` もDFlash2のdrafterも試していません。
- **TP=3のFP8のlatent cache**、TP=2でも試しの先（[制限](../README.ja.md#制限)）。`TF_KV_PAGES` が無ければstreamごとに窓を持ち、`TF_KV_PAGES=on` ならpoolのpageを使います（上流1.4.2、#6250）。
- **#1053の後の全core**。上流1.1.2が入れたもの（[Next Action](../README.ja.md#next-action)）。
- **他のworldの大きさとhardware**：試験的な4台の輪（3.12.0から）の外のTP=4と、他のGPUは回していません。
- **2.x系の開いた項目**、MTUとLPA（[2.x系の決定](../../v2/docs/decisions.ja.md#1x系の施策で2x系では未評価のもの)）、そしてloop guard。ネイティブエンジンでは `--loop-guard` として持ちます。
