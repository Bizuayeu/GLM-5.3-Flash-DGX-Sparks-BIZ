# ホストの準備

[English](hosts.md) · [リポジトリのREADME](../README.ja.md) · [ホストのツール](../host/README.ja.md)

どの配信系も、系ごとのセットアップの前にホストへ求めるもの：動かすカーネルとドライバー、GPUクロックの上限、そしてホスト自身のメモリの使い手と、応答しなくなるpeerです。配線とfabricは[QSFPネットワーク](qsfp-network.ja.md)と[NCCL診断](nccl-validation.ja.md)にあります。各系の手順書（[1.x](../v1/SETUP.ja.md)、[2.x](../v2/SETUP.ja.md)）と3.x系の[README](../v3/README.ja.md#必要な環境)がここを参照します。

## ホストカーネルと複数ノードRoCE

**更新を入れる前と、複数台で動かす手順の前に、カーネルとドライバーを確認してください。** 参照機の MSI EdgeXpert（MS-C931）は DGX OS 7.6.0 で動いています。2026-11-07 からは、カーネル `7.0.0-1025-nvidia` を `kho=off` と `initcall_blacklist` の `power_wrap_init` つきで起動し、ドライバー 580.178.04、ConnectX-7 ファームウェア 28.50.1002、MSI の UEFI 5.36_1.9.0 で、表示用のメモリを Auto にしています（[ホストの更新](#ホストの更新)）。この状態で測った数を載せたのは、3.x系の3.12.0が最初のリリースです。2026-10-14 から 2026-11-07 までは、カーネル `7.0.0-1019-nvidia` を `kho=off` で起動し、同じドライバー、ConnectX-7 ファームウェア 28.45.4028、MSI の前の基板ファームウェア（EC 10800、SoC 10900、USB-C PD 522）で、表示用のメモリは既定の 2 GiB でした。そのぶん `MemTotal` は 1.5 GiB 少なかったことになります。2.9.1と2.9.2はこの状態で受け入れ、3.x系のリリースは 3.11.4 までどれもここで測りました。それより前の実測（1.x系の 1.31.0 まで、2.x系の 2.9.0 まで）は、`6.17.0-1032-nvidia`、ドライバー 580.173.02、ConnectX-7 ファームウェア 28.45.4028 で行いました。

2026-09-15 時点の更新では、`linux-nvidia-hwe-24.04` 系のメタパッケージが `7.0.0-1019-nvidia` へ上がり、580 open ドライバーのモジュールもそのカーネル向けに入ります。同じ更新で `nvidia-driver-580-open` も 580.173.02 から 580.178.04 へ上がります（参照機2台の `apt list --upgradable` で 2026-09-18 に確認）。`apt` の更新でも DGX Dashboard の更新でも入るため、新しく導入した機体も最初の更新の後はこのカーネルで起動します。

このカーネルの既定設定では、2台間の RoCE 越しの NCCL が `NCCL WARN Call to ibv_reg_mr_iova2 failed with error Cannot allocate memory` で失敗することがあります。報告では、モデルのロードは済み、vLLM のプロファイル中や TP 通信で失敗し、`ib_write_bw` などの RDMA 単体試験は正常に見えます。NVIDIA の[更新に関する告知](https://forums.developer.nvidia.com/t/dgx-spark-update-advisory/383254)（2026-09-13）は、複数ノード・RoCE 構成の利用者に対し、DGX Dashboard 経由を含めてこのカーネルへの更新を見送るよう求めており、修正版は示していません。単体ノードの処理に影響するかは確認されていません。

[NV-Kernels PR #590](https://github.com/NVIDIA/NV-Kernels/pull/590)（未マージ。投稿者による分析で、NVIDIA の見解ではない）は、原因を Kexec HandOver（KHO）と特定しています。`7.0.0-1019-nvidia` のビルドは `CONFIG_KEXEC_HANDOVER_ENABLE_DEFAULT=y` です（パッケージの config で確認。`6.17.0-1032-nvidia` は KHO を既定では有効にしない）。KHO は起動時に、後の kexec 用の scratch メモリを確保し、CMA のページブロックとして解放します。その報告では約 9.3 GiB（4,761 ページブロック）で、`CmaTotal` には計上されません。RDMA のメモリ登録はページを長期間固定し、固定するページは先に CMA の外へ移す必要があります。GPU がメモリを使い込んでいるとこの移動が失敗し、登録が `ENOMEM` を返します。

参照機と同じく、すべてのホストを KHO 無効で起動してください。

1. 更新を入れた上で `sudo apt install nvidia-spark-grub-kho`。NVIDIA のこのパッケージは `/etc/default/grub.d/nvidia-spark-kho.cfg` を置き、`GRUB_CMDLINE_LINUX_DEFAULT` に `kho=off` を足します。参照機はこれを入れました。パッケージを使わない場合は、`/etc/default/grub` の `GRUB_CMDLINE_LINUX_DEFAULT` に、既存の値を残したまま `kho=off` を自分で足します。
2. ファイルを手で直した場合は `sudo update-grub`、その後に再起動します。
3. `/proc/cmdline` に `kho=off` があり、`sudo ls /sys/kernel/debug/kho` が "No such file or directory" で失敗することを確認します。

KHO は kexec による稼働中更新のための機能で、この構成では使いません。この回避策は告知スレッドに投稿されたもので、PR では KHO 無効で2台間のメモリ登録・NCCL・TP2 の試験が通ったと報告されています。`kho=off` は下記のホスト固着には効きません。

2026-10-14 の状態で参照機は次を通りました（比べたのは、更新前の `6.17.0-1032-nvidia`・580.173.02 での同じ作業）。

- 2台の間と3台の輪での [NCCL 検証](nccl-validation.ja.md)（2026-10-14）。
- 1.x系の vLLM、TP=2（2026-10-15）：MTP ありで、1,024〜32,768 token の prompt を埋める時間は前の 0.93〜1.00 倍、decode は 33.93 と 24.97 tok/s（前は 33.45 と 24.42）。MTP なしで 14.16 と 14.18 tok/s（前は 14.09 と 14.09）。
- TensorFold のネイティブのエンジンでの、TP=2 と TP=3 の一晩の配信の試験（2026-10-14〜15）：46 の時間がどれも、前のカーネルでの同じ試験の 3% 以内。
- 2.9.1 の受け入れの窓（2026-10-15）：2.9.0 と同じ token id・応答・NLL・tool-eval の点数（[2.x系の変更履歴](../v2/CHANGELOG.ja.md)）。暖かい午後に回したため、TP=2 の tool-eval-bench（7 分ずつ）の間に最高温度の ACPI 区域が 95.0 °C まで上がりました。94 °C 以上は 2 台とも 2 回で、どれも続けてではなかったので、[熱の見張り](../host/README.ja.md#長い運転の間)（94 °C 以上が 2 回続くと止める）はエンジンを止めていません。朝 5 時に回した 2.9.0 の窓の最高は 92.1 °C でした。

**同じ更新には、RoCE とは別の故障の報告があります。** Spark 2台の他レシピは、DGX OS 7.5.0→7.6.0 の更新（カーネル `7.0.0-1019-nvidia`、ドライバー 580.178.04、Docker 29.6.2）から約24時間のうちに、2台とも通常の配信負荷でホストごと固まったと報告しています（amasu、コミット `030d37e` の投稿草稿、コードは採用しない）。2日間に2つの配信スタックで5回以上、ping は返るが sshd が応答せず、復旧は電源の入れ直しだけでした。固まる前のカーネルログには `NVRM: nvCheckOkFailedNoLog: Check failed: Out of memory [NV_ERR_NO_MEMORY] ... returned from _memdescAlloc` が連続し（1回の起動で65回と148回）、そのとき MemAvailable は 9.4 GB・swap の空きは約73%で、OOM killer・Xid・panic はどれも記録されていません。同じ機体は 7.5.0・580.173.02 で数週間安定していたとあります。報告は、7.6.0 のリリースノートが Spark 向けに挙げるドライバーは 580.173.02 で、580.178.04 のサポート表に GB10 が無いことも指摘しています。ハードウェア診断の結果が未記入の草稿であり、示されているのは相関で、原因の確定ではありません。KHO は RDMA のメモリ登録の失敗を説明しますが、この固着は説明しません。参照機は 2026-10-14 から 7.6.0・580.178.04 で、一晩の配信の試験を含む上の作業を固まらずに通しています。カーネルログにこの行は 2.9.1 の窓まで無く、窓では1台が、モデルを読み込んでメモリがほぼ満杯の間に3回記録し、そのまま配信を続けました。`6.17.0-1032-nvidia`・580.173.02 でも、同じ機体は1回の起動で797回と1,448回記録し、固まっていません。この行はメモリの圧に伴って出るので、件数は0とではなく、その機体の普段の件数と比べてください。更新後にこの症状が出たら、`journalctl -b -1 -k | grep -c _memdescAlloc` で前回起動を確かめてください。

更新の後は、提供を始める前に [NCCL 検証](nccl-validation.ja.md)とフルモデルの起動をやり直してください。

同じエラーの別の報告もあります。Ubuntu 汎用の 7.0 カーネル・ドライバー 595.84 の MS-C931 機で、空きが約 118 GiB あり重みのロード前だったにもかかわらず失敗し、MSI のボードファームウェア更新（組み込みコントローラー、SoC ファームウェア、USB-C PD）で解決したとしています（[MiaAI-Lab issue #259](https://github.com/MiaAI-Lab/DeepSeek-v4-Flash-DSpark-2x-DGX-Spark/issues/259)）。メモリに余裕があるのにこのエラーが出る場合は、メーカーのファームウェアも確認してください。

**異常終了後は負荷時のクロックを確認する。** tonyd2wildはwatchdog reset後に約14 Wの電力制限が残り、負荷時611〜890 MHz、BF16行列演算の速度が正常機の約半分になったと報告しています。GPU reset・クロック／電力設定・再起動では戻らず、ACの抜き差しで復旧しました。GPU reset直後に再起動を挟まずCUDAを実行した場合もfaultが発生しています（speed-night報告、commit `9f5cc2c`。コードは採用しない）。基準の2台で再現した事実ではなく、外部の観測です。再起動後の低速化をモデル変更の効果と読む前に、同じ負荷でGPUクロックと電力を記録してください。アイドル時の電力だけではこの制限を診断できません。

## ホストの更新

2026-11-07 に、参照機は 2026-10-14 の状態から `7.0.0-1025-nvidia` へ移りました。その手順を順に、それぞれ効いたことを確かめた方法とともに並べます。

1. **パッケージ。** `sudo apt update && sudo apt full-upgrade`。`nvidia-spark-grub-kho` がまだなければ `sudo apt install nvidia-spark-grub-kho`。新しいカーネルに要る起動の設定は NVIDIA が `nvidia-spark-*` のパッケージで配るので、カーネルが入る前にパッケージの一覧を新しくしておきます。更新はコンソールから、または SSH のセッションから切り離して回します。`openssh-server` の展開で sshd が一時止まり、途中でセッションが切れると、`sudo dpkg --configure -a` までパッケージが設定されないまま残ります。
2. **再起動の前に、ConnectX-7 のファームウェア。** DGX OS 7.6 の `nvidia-spark-mlnx-firmware-manager`（6.0.1-1）は、パッケージのスクリプトから ConnectX-7 ファームウェア 28.50.1002 を書き込み（約 2 分、参照機の 1 台で 104 秒）、次の起動で確かめます。`systemctl is-active nvidia-spark-mlnx-firmware-manager.service` が `active` でなくなってから再起動してください。書き込みの途中で再起動すると止まり、止まった試みが 3 回になると、unit は `Install and verify exceeded retry limit (3)` を記録して自分を無効にし、古いファームウェアのまま残ります。参照機の 2 台がそうなりました。リンクは 28.45.4028 のまま動き、`systemctl is-system-running` は `degraded` でした。書き直すには `sudo systemctl reset-failed nvidia-spark-mlnx-firmware-manager.service && sudo systemctl enable --now nvidia-spark-mlnx-firmware-manager.service` を打ち、`journalctl -u nvidia-spark-mlnx-firmware-manager` に `Please reboot the system` が出るのを待って再起動します。次の起動で書き込みが確かめられ、unit は無効に戻ります。動いている版は `cat /sys/class/infiniband/*/fw_ver` で見られます。
3. **起動の設定。** 再起動の後、`/proc/cmdline` に `kho=off` と `initcall_blacklist=tegra234_cbb_init,power_wrap_init` があります。`power_wrap_init` を足すのは `nvidia-spark-initcall-bl` 1.0-2（2026-11-03）で、`7.0.0-1024-nvidia` で再起動を繰り返すという報告への手当てです（[NVIDIA のフォーラム](https://forums.developer.nvidia.com/t/dgx-spark-repeatedly-rebooting-after-most-recent-update/387397)）。参照機は 1024 を一度も動かしていません。1.0-2 が入った状態で 1025 へ移りました。
4. **基板のファームウェアと表示用のメモリ（MSI MS-C931）。** 参照機はその後、MSI の基板ファームウェアを LVFS の `lvfs-testing` から入れました。fwupd の既定では無効の remote です。`sudo fwupdmgr enable-remote lvfs-testing`、`sudo fwupdmgr refresh --force`、`sudo fwupdmgr update` と再起動を、入れる物が無くなるまで繰り返しました（EC 11000、SoC 11100 と UEFI 5.36_1.9.0、USB-C PD 525。capsule の再起動は約 7.5 分、1 台では PD が 2 回目まで残りました）。試験用の配信のファームウェアで、ここでは表示用のメモリの設定のために入れました。入れるかはあなたの判断で、ほかの GB10 機は別のファームウェアです。この UEFI では、表示のために取っておくメモリを Auto にできます（Advanced → Advanced Menu → Display Reserved Memory、Linux からは下の要求の変数で）。画面なしで起動するホスト（`multi-user.target`）では Auto で 2 GiB が 512 MiB になり、`MemTotal` は参照機のどれでも 1.50 GiB 増えました（1 台では 127,598,812 kB から 129,168,464 kB。設定は [NVIDIA の移植ガイド](https://docs.nvidia.com/dgx/dgx-spark-porting-guide/latest/optimization.html) にあります）。3.x系の3.12.0より前のリリースの数は、どの系も既定の 2 GiB で測ったものです。

   ```sh
   V=/sys/firmware/efi/efivars; G=284e19b9-235f-4aab-ae4c-190456d1bd76
   sudo od -An -tx1 $V/NvidiaDispFrmStatus-$G    # 無ければ、このファームウェアに Auto は無い
   sudo chattr -i $V/NvidiaDispFrmSizeRequest-$G 2>/dev/null
   printf '\x07\x00\x00\x00\x00' | sudo tee $V/NvidiaDispFrmSizeRequest-$G > /dev/null
   sudo reboot
   ```

   再起動の後、`NvidiaDispFrmStatus` は `06 00 00 00 00 00 02 00 00` になります。先頭の 4 バイトが属性、次が設定（`00` が Auto）、残りが MiB の大きさ（リトルエンディアン、ここでは `02 00 00` で 512 MiB）です。UEFI は要求を適用して消します。Auto の無いファームウェアは黙って捨てます。
5. **NCCL。** [NCCL 検証](nccl-validation.ja.md)をやり直します。`7.0.0-1025-nvidia` と ConnectX-7 28.50.1002 で、参照機は直結した 4 組で通りました（2026-11-07）。両 rank とも 11 項目中 11、全チャネルが `NET/IB`、`Cannot allocate memory` なし、256 MiB の FP32 AllReduce は 20.0〜24.2 ms です（組の 1 つは `7.0.0-1019-nvidia` で 24.6 ms、2026-10-11）。3 台の輪の検査は、この状態ではまだやり直していません。フルモデルの起動は、3.x系の3.12.0の受け入れでやり直しました。

## GPUクロックの上限

GB10機（DGX Sparkと互換機）は、持続したGPU負荷の下で電源ごと落ちることが広く報告されています（ログは残らず、電源ボタンを押すまで戻らない）。参照対のheadも2026-09-27に1度、約54分の長い入力の負荷のあと、261,573 tokenのprefillを間を空けずに続けた2本目で落ちました。熱の蓄積と、prefillの電力の山が重なったと見ていますが、温度と電力の記録が無く、確定ではありません。

報告で効いている対処は、GPUクロックの上限を既定の約2,418 MHzから2,200 MHzに下げることです（`nvidia-smi -lgc 300,2200`。GB10では `-pl` による電力の上限は効きません）。参照機は起動のたびにこれを入れ、温度・電力・クロックを2秒ごとに記録しています。**1.x系の[主要な測定値](../v1/README.ja.md#確認した範囲)はこの上限の下で取ったもので、2.x系と3.x系の数値もすべてそうです**。同じprofileで上限なしと比べた1.x系での上限の代価（prefill、長い入力、decode、NLL・completion・正答）は[測定](../v1/docs/benchmarks.ja.md#両profileを同じ枠でgpuクロックの上限つきで2026-09-28)にあります。上限の設定はホスト側のもので、どの系のランチャーも入れません。[ホストのツール](../host/README.ja.md)が、常時記録と並べて起動時のunitとして据え付けます。長い要求を続けて流すベンチマークでは、要求の間に休みを入れてください。

ホストには[熱の上限](../host/README.ja.md#熱で下げる上限)も入れられます。rootのサービスで、直近300秒のうちACPIの最高温度が90 °C以上だった時間が150秒を越えるとこの上限を2,000 MHzに下げ、75 °C以下が120秒続くと2,200 MHzに戻します。記録が古いときも2,000 MHzにします。線は参照機の長いprefillから決めました（[熱で下げる上限](../host/README.ja.md#熱で下げる上限)）。熱の上限はエンジンの熱の待ち（92 °Cを越えると88 °Cまで）と `thermal-watch`（94 °C以上が2回続く）より先に働き、2つは下の網として残ります。既定では入りません（`install.sh --heat-cap`）。入れたホストでは運転の間に上限が変わることがあり、切り替えはどれも `heat-cap.log` に記録されます。

## swap・ホストのデーモン・peerの喪失

GB10ではGPUがホストのメモリを共有するので、ホスト自身の状態がモデルに届きます。以下は1.x系で出会ったか測ったもので、どの系列にも関わります。各系列の見張りがどう働くかは、その系列の運用の頁にあります。

### swap

参照機はホストページ用に16 GiBのswapを持ちます。`vm.swappiness=0` は新しいページアウトを止めますが、既にswapに出たページは戻しません。長いprefill中に古いswapページへ触れたことがGB10のUVM livelockの引き金だったと、tonyd2wildのGB10のメモリのノート（コードは採用しない）が報告しています。起動の全containerが止まっている間に残りのswapを巡回します：`sudo swapoff -a && sudo swapon -a`。swapファイル自体は残します。swapを無くすと、確保の山でworkerがkillされました。2026-09-17に基準の対で、1.x系のchunk 2048のまま `vm.swappiness` の60と0を比べました（0の前にswapを巡回）。60ではエンジンのプロセスにswapへ出たページはなく、headの0.38 GiB・peerの0.28 GiBは検索コンテナやデスクトップのシェルなど他のプロセスのものでした。0ではswapは空のままで、prefillの差は1.9%（再起動をまたぐばらつきの範囲内）、headの最小空きは0.45 GiB低く、peerは0.31 GiB高くなりました。この負荷では効果が見えなかったため、ホストは配布時の60のままにします。Spark 2台の他レシピは0を `/etc/sysctl.d` に永続化することを必須としています（tonyd2wild OPEN-PROBLEMS §4、コードは採用しない）。永続化する前に、自分の負荷で測ってください。

### ホストのデーモン

**ホストのデーモンは同じ統合メモリを奪い合います。** 各系列のメモリの見張りは `MemAvailable` がしきい値を割るとモデルを止めますが（1.x系の監視は余裕で、2.x系と3.x系の `hostwatch.sh` は5 GiBで）、原因がホスト上の別プロセスのこともあり、その場合はモデルだけが止まって原因は残ります。2026-09-16 には、1.x系で peer 側の rank が余裕 2.5 GiB に対し 2.49 GiB で停止しました。原因は、もう一方のホストで動く監視ダッシュボードが、メトリクスを 1 つ取るたびに peer へ新しい SSH ログインを張っていたことで、その頻度は毎秒 3.6 回でした。ログインごとに logind セッションと polkit の認可チェックが生じて `polkitd` が 6 日で 3.40 GiB まで太り、セッションが変わるたびに `wireplumber` が Bluetooth オーディオのプロファイルを登録し直して `bluetoothd` が「登録済み」と拒否し、この 2 つも太りました（0.69 GiB と 1.15 GiB）。さらにログインごとに `/etc/update-motd.d` の全スクリプトが走り、毎秒約 660 個のプロセスを生んでいました。ダッシュボードが動くホストは自分のメトリクスを直接読むので、0.03 GiB のままでした。ダッシュボードのホスト別名に OpenSSH の接続再利用（`ControlMaster auto`・`ControlPersist`）を入れると、peer へのログインは毎分 218 回から 0 回になり、ダッシュボードの値も変わらず取れました。長時間運転の前に、各ホストで `journalctl -u ssh --since -60s | grep -c Accepted` でログイン数を数え、`ps -eo user,rss,comm --sort=-rss | head` でデーモンの大きさを比べます。漏れるデーモンへ `MemoryMax` を入れるときは `Restart=on-failure` も併せて指定します。これらのunitは `Restart=no` で配布されており、上限に当たって落ちたきり戻らないためです。なお1.x系では片肺の起動はAPIからは見えません。生き残ったheadが `/health` に 200 を返し続けるので、全ホストで `docker ps` を見ます。

**原因の特定と、その後に確かめたこと。** 新しいプロセス・スレッドのIDを数えるとホストの差がはっきりし（10秒でpeerは6,642、headは176）、`journalctl -u ssh` でログインの出どころがダッシュボードだと辿れました。Bluetoothは症状で、原因ではありませんでした。接続を再利用させるとpeerの出入りは止まり、電源を入れ直した後も3つのデーモンの大きさは変わりませんでした。事故の最中に入れた `polkitd` の上限（`MemoryMax=512M`・`Restart=on-failure`）は二重の備えとしてpeerに残しており、上限に当たったときの再起動はまだ起きていません。

**DGX Dashboardは1時間ごとに `apt update` を走らせ、重なった要求は遅くなります。** 管理サービス（`dgx-dashboard-admin.service`、参照機ではパッケージ `dgx-dashboard` 0.39.3-5）が、自分の起動した分から1時間を数えます。そのため、走る分はホストごとに違い、再起動で変わります。走り始めから約2分は、空きメモリが0.3〜0.4 GiB減り、負荷が上がります。2026-12-22に参照機2台のTP=2で、TensorFoldの上のERNIE 5.5に32,000 tokenのpromptを7回続けて送ると、最初のtokenまでの時間は直前の36.6秒に対し、この2分の中では37.3秒と37.4秒で、約2%遅くなりました。このリポジトリのモデルでは、この測り方をしていません。2つのビルドを比べる測定では、重なりがビルドの差に見えます。

走る分は `systemctl show dgx-dashboard-admin -p ActiveEnterTimestamp` でわかります。過去に走った時刻は `journalctl -u packagekit | grep "daemon start"` で並びます（PackageKitが、毎回その数秒後に起動するためです）。止めるには `sudo systemctl disable --now dgx-dashboard-admin.service`、戻すには `enable --now` です。止めた参照機では、次の1時間の回は走らず、画面のサービス（`dgx-dashboard.service`）は動いたままでした。Dashboardの画面からの更新は使えなくなる見込みなので（試していません）、更新は `apt` で行います（[ホストの更新](#ホストの更新)）。パッケージを上げたときにサービスが有効に戻るかは見ていないので、上げた後に `systemctl is-enabled dgx-dashboard-admin` で確かめてください。

### peerの喪失

**1.x系は、待機中の起動ではpeerの喪失を検知しません。** Mia Issue #193は、TP=2で連続配信している最中にheadのホストがすべてのネットワークで応答しなくなり、物理的な再起動が必要になった事例を報告しています。直前には何も記録されず、workerは動き続け、運用者が止めるまで100 GB超を抱えていました。1.x系に持ち込める点は2つです。各監視プロセスは自分が守るホストの上で動くので、ホストが固まれば監視も一緒に止まります。reserveが防ぐのはモデルによる統合メモリの枯渇で、ホスト自体の固まりではありません。また、待機中の片肺の起動はどの監視でも止まりません。メモリはreserveを割らず、停滞検知はrunningの要求を条件にしているためです。各rankが他のrankを確かめてpeer喪失で停止する停止理由は1.x系の設計案で、実装していません。
