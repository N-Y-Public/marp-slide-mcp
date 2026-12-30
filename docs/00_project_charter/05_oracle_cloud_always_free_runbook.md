---
id: DOC-GOV-005
title: Oracle Cloud Always Free（Ampere A1）24時間自律開発運用手順書
doc_type: standard
version: 1.0.0
status: Approved
date: 2026-12-30
author: N-Y-Public
doc_standard: DOC-GOV-003@1.0.0
tags:
  - operations
  - oracle-cloud
  - arm64
  - systemd
  - backup
---

# 1 本書の位置づけ

## 1.1 目的

24H365D自律開発ハーネスを Oracle Cloud Always Free（Ampere A1・Ubuntu 24.04 LTS aarch64）および同一構成のローカル WSL2 Ubuntu 環境で安全かつ再現可能に常駐運用するための構築・運用・保守・復旧・PoC判定手順を定める。

## 1.2 記述対象

- 事前決定事項（東京リージョン・Free Tier優先・14日待機後のPAYG無料枠切替）
- Oracle Cloud およびローカル WSL2 の再現可能な構築手順
- `systemd` 単一スーパーバイザ・Tailscale閉域化・資格情報分離・保持方針
- idle回収観察・月次確認・`age`暗号化バックアップ/復元・他VPS移転・課金ガード・PoC6項目判定記録雛形

## 1.3 記述対象外と参照先

- システム全体方針とADR-019: [[01_system_architecture#3.19 ADR-019 案A-Unified単一スーパーバイザ・状態外出し・最小環境ホワイトリスト・age暗号化バックアップ方式|システム方式設計書]]
- 外部I/Fおよびエラーコード体系: [[03_external_interface_specification#1 本書の位置づけ|外部I/F仕様書]]
- コーディング規約（Bash規約含む）: [[02_coding_standards#3.4 Bash スクリプト（ops/oci/*.sh 等）|コーディング規約]]

## 1.4 改版履歴

| 版 | 日付 | 起因PBI | 変更概要 |
| :--- | :--- | :--- | :--- |
| 1.0.0 | 2026-12-30 | PBI-094 | 初版作成（Issue #101 案A-Unified 確定事項・必須11領域を収録） |

# 2 事前決定事項と先行前提ゲート

## 2.1 確定済み事前決定事項（`HC-101-05`）

アカウント作成後に変更できない項目と撤退基準を次の通り確定した。リポジトリにはテナンシOCID・実IP・メールアドレス・鍵・トークンを記録しない。

| 項目 | 確定方針 |
| :--- | :--- |
| ホームリージョン | 東京（`ap-tokyo-1`、作成後変更不可・可用性ドメイン1つ） |
| 初期課金プラン | Pay As You Go（PAYG）アップグレードを行わず、Free Tierのみで開始する |
| 容量不足時の待機期限と切替先 | `out of host capacity` が14日間継続した場合のみ、第10章の課金ガード（compartment quota）を先行設定した上でPAYGへアップグレードし、無料枠範囲内（2 OCPU / 12 GB・200 GB）で運用する |
| 代替VPS検討基準 | PAYGでもA1が確保できない場合、またはidle回収を回避できない場合は月額有料VPS（Hetzner EUまたは国内VPS）へ移転する |
| 公開トークン配置方針 | クラウド常駐機へ `GITHUB_PUBLISH_TOKEN` を一切置かず、公開操作（`publish-bottom` / `git push`）はローカル手元限定とする（`HC-101-06` 案A） |

## 2.2 先行前提ゲート（`HC-101-04`）

1. Issue `#104`（`PBI-093`: PPTX検証テスト期待値修正）を先行完了済みとする。
2. **arm64 PoC 6項目完了判定および本番切り替えは、Issue `#102`（`PBI-091`: ARM64実機・CI検証および `ci-multiarch.yml` item 2 `EACCES` 解消）の完了を必須ゲートとする。**

# 3 Oracle Cloud およびローカル WSL2 構築手順

## 3.1 Oracle Cloud Free Tier 初期構築

1. Oracle Cloud Free Tier へ申し込み、MFAを有効化し、ゼロ予算アラートを作成する。
2. Free Trial（US$300・30日間）で無料枠を超える資源を作成しない。試用で作成した有料資源はTrial終了前に削除する。
3. コンピュートインスタンスを作成する。
   - シェイプ: `VM.Standard.A1.Flex`（2 OCPU / 12 GBメモリ）
   - OS: Ubuntu 24.04 LTS（`aarch64`）
   - ブートボリューム: `100`〜`150 GB`（無料枠合計 `200 GB` 内）
   - 認証: SSH公開鍵認証のみ（パスワードログイン禁止）
   - `out of host capacity` 発生時はフォルトドメイン指定を外し、時間を置いて再試行する。作成不能時は小さめ構成（1 OCPU / 6 GB）で作成してから 2 OCPU / 12 GB へ拡張する手順を併用する。
4. OSへログインし、リポジトリ取得後に冪等セットアップスクリプトを実行する。

```bash
export MARP_HARNESS_STATE_DIR="<STATE_DIR>"
bash ops/oci/bootstrap_ubuntu_arm64.sh oci
```

5. Docker／Docker Compose、Tailscale、`age`、`flock`（`util-linux`）、`Asia/Tokyo` タイムゾーン、`systemd-timesyncd` 時刻同期を確認する。
6. リポジトリを clone し、`npm ci`・`docker compose build app`・`docker compose run --rm app npm run build`・検証一式を実行する。
7. 外部エージェントCLIを導入・認証する。再起動後も認証が切れないこと、および無人実行時に承認待ちで滞留しない非対話フラグ構成を確認する。認証期限切れ発生時は `preflight_check.sh` または Fail-Closed エラーで即時検知する。

## 3.2 ローカル Windows（WSL2 Ubuntu + `systemd`）同一環境構築

1. Windows 11 上の WSL2 Ubuntu 24.04 で `systemd` を有効化する。
2. 同一セットアップスクリプトを `wsl2` モードで実行する。

```bash
export MARP_HARNESS_STATE_DIR="<STATE_DIR>"
bash ops/oci/bootstrap_ubuntu_arm64.sh wsl2
```

3. Windows 開発時は **WSL2 から Windows 側の `.exe` エージェント CLI** を設定ファイル（`worker_commands`）のパス指定で呼び出す。停止時の `os.killpg` 伝播が Windows 側子プロセスまで確実に届くことを実測検証し、結果を検証記録へ残す。
4. Windows 側からの GUI 閲覧は極薄版 `scripts/launch_gui_desktop.ps1` を使用し、接続先 URL（ローカル `http://127.0.0.1:8787` または OCI の Tailscale URL）の `/healthz` 確認後に Edge/Chrome `--app` モードで開く。

# 4 ネットワーク閉域化と資格情報分離

## 4.1 ポート非公開と Tailscale 閉域化

1. SSH（`22`）および GUI（`8787`）をインターネットへ公開しない。
2. **OCI セキュリティリスト / NSG** および **ホスト側 UFW** の双方で、受信許可が `tailscale0` インターフェース経由のみであることを確認する。
3. 外部回線（Tailscale 未接続端末）からパブリック IP の `22` / `8787` 番ポートへ接続不能であることを実測確認する。

## 4.2 役割別トークンと最小環境ホワイトリスト

| 変数名 | 用途・付与権限 | 配置先 |
| :--- | :--- | :--- |
| `GITHUB_DAEMON_TOKEN` | Issue取得・コメント読取中心（`push`権限を付与しない fine-grained PAT または GitHub App 短期トークン） | `marp-daemon.service`・`marp-gui.service`・`github-mcp` 境界写像のみ |
| `GITHUB_PUBLISH_TOKEN` | オーナー公開（`publish-bottom` / `git push origin main`）専用 | ローカル手元環境のみ（クラウド常駐機へ非配置） |
| `AUTONOMOUS_GUI_TOKEN` | GUI API・`fetch` SSE の Bearer 必須認証（未設定起動拒否） | `marp-gui.service` 環境ファイルのみ |

ワーカー CLI および DoD サブプロセスには最小ホワイトリスト環境変数のみを渡し、上記トークンおよびその他ホスト秘密情報の継承を構造的に遮断する。

# 5 常駐運用・単一ライター切り替え・切り戻し手順

## 5.1 `systemd` 単一スーパーバイザ構成

`ops/systemd/` の各ユニットのプレースホルダ（`<OPS_USER>`, `<REPO_DIR>`, `<STATE_DIR>`）を環境値へ置換して配置し、`marp-daemon.service`・`marp-gui.service`・`marp-backup.timer`・`marp-maintenance.timer` を有効化する。

- GUI サーバー自身の停止は終了コード `0`、再起動は終了コード `42`（`RestartForceExitStatus=42`）。
- 自律開発デーモン本体の停止・再起動は `daemon.stop.signal`（再起動時 `42`）、停止中からの起動ボタンは CLI と同一の `systemctl start marp-daemon`（最小権限 sudoers・`shell=False` 固定引数）。
- 本番運用では `docker-compose.yml` の `autonomous-gui`（`profiles: ["local-gui"]`）を起動せず、二重起動を防止する。

## 5.2 ローカルからクラウドへの切り替え（単一ライター原則）

1. ローカル WSL2 の `marp-daemon.service` と `marp-gui.service` を停止し、PID ロック消滅と残存プロセス `0` 件を確認する。
2. ローカル側で `bash ops/oci/backup_state.sh` を実行し、暗号化アーカイブ・SHA-256 マニフェストを生成する。
3. アーカイブをクラウド側へ転送し、復号鍵を一時投入して `bash ops/oci/restore_state.sh` で復元後、復号鍵をクラウドから即時削除する。
4. クラウド側で `bash ops/oci/preflight_check.sh --format json` が終了コード `0` であることを確認し、`marp-daemon.service`・`marp-gui.service` を起動する。
5. ローカル側サービスを `disable` 化し、二重稼働を構造的に防止する。

## 5.3 切り戻し手順

クラウド側停止 → バックアップ取得 → ローカル側復元・`preflight_check.sh` 確認 → ローカル側起動・クラウド側 `disable` の逆順で戻す。

# 6 ログ・監査台帳の保持方針とディスク上限管理

| 対象 | 上限・保持期間 | 管理方式 |
| :--- | :--- | :--- |
| `raw_command_audit.jsonl` | `500` 件 / `16 MiB`・最大 `3` 世代 | 追記＋ロック保護ローテーション |
| `raw_console_output.log` | `1,000` 行 / `8 MiB`・最大 `3` 世代 | 追記＋ロック保護ローテーション |
| `handoff/` | `14` 日 | `marp-maintenance.timer`（毎週日曜 04:00 JST） |
| `pr_drafts/` | `30` 日 | `marp-maintenance.timer` |
| 未使用 Docker イメージ | `168` 時間超の未参照イメージ | `docker image prune -f --filter "until=168h"` |
| Docker コンテナログ | `max-size: 10m`・`max-file: 5` | `docker-compose.yml` の `logging` 上限 |
| ディスク使用率監視 | `80%` 警告（`WARN`）・`90%` 異常（`FAIL`） | `ops/oci/preflight_check.sh` |

# 7 idle 回収への備え

1. Oracle Cloud Always Free は、7 日間の CPU・ネットワーク・メモリ使用率すべてが `20%` 未満の場合に idle 判定され回収され得る。
2. **意図的な負荷生成スクリプトによる回避は不採用とする。**
3. PoC 期間中に連続 7 日間、Oracle Monitoring と `preflight_check.sh` の `memory_observation` を日次記録し、自然な常駐稼働（GUI＋デーモン＋Docker＋CLI）でメモリ使用率が `20%`（`12 GB` 中 `2.4 GB`）を超えるか確認する。
4. 実ワークロード・定期検証・バックアップの正当利用でも `20%` を下回る場合は、PAYG 化または有料 VPS 移行の判断材料として記録する。

# 8 月次コンソール確認チェックリスト

毎月第 1 営業日を目安に以下を確認する。

- [ ] 請求金額がゼロであること（Cost Analysis 確認）。
- [ ] インスタンス状態が `Running` であること。
- [ ] ボリュームバックアップ・外部二重複製バックアップが最新日で成功していること。
- [ ] `bash ops/oci/preflight_check.sh --format json` が終了コード `0` であること。
- [ ] 外部エージェント CLI の認証有効期限・無人実行可否に問題がないこと。

# 9 バックアップ・復旧・他 VPS 移転

## 9.1 定期バックアップと二重複製

1. Oracle Cloud のブロックボリューム定期バックアップ（無料枠 `5` 個以内）を有効化する。
2. `marp-backup.timer`（毎日 03:15 JST）で `ops/oci/backup_state.sh` を実行し、`harness_state.lock` 静止点下で `MARP_HARNESS_STATE_DIR` および `git bundle --all` を **`age` 公開鍵暗号化**（復号秘密鍵はサーバーへ配置しない）＋SHA-256 マニフェスト付きで生成する。
3. 暗号化アーカイブは **OCI Object Storage**（無料枠 `20 GB` 内）と **自宅側（NAS 保管先）** の 2 系統へ複製し、単一アカウント依存を避ける。外部複製フック `MARP_BACKUP_OFFSITE_CMD` は `eval` を使用せず空白区切りで配列分解するため、空白を含むパスや引用符付き引数は渡さないこと（必要時は空白のないラッパースクリプトを指定する）。

## 9.2 復元訓練手順

1. 新規インスタンスまたはローカル WSL2 に一時ディレクトリを用意し、オフサーバーから復号秘密鍵を一時配置する。
2. `bash ops/oci/restore_state.sh <archive.tar.gz.age> <archive.sha256>` を実行し、SHA-256・復号・`git bundle verify` が成功することを確認する。
3. 復号秘密鍵をサーバーから削除し、他拠点停止を確認した上で単一ライターとして再開できることを確認する。

## 9.3 他 VPS 移転チェックリスト

- [ ] 移転先（Ubuntu 24.04）へ `bootstrap_ubuntu_arm64.sh` で同一基盤を構築する。
- [ ] 外部複製済みの最新 `age` バックアップを `restore_state.sh` で復元する。
- [ ] Tailscale 参加・UFW 確認・`preflight_check.sh` 合格後に旧環境を停止・切り替える。

# 10 課金ガード（14日待機後の Pay As You Go 化時）

1. **アップグレード前の必須設定:** compartment quota で Ampere A1 を `2 OCPU / 12 GB`、ブロックストレージ合計を `200 GB` に固定し、併せて予算アラートを設定する。
2. **quota と予算アラートの違い:** **compartment quota は超過資源の作成を止める硬い制限**であり、**予算アラートは通知のみの柔らかい制限**である。必ず quota を先に設定する。
3. **無料枠公式資料の不整合への注意:** Always Free 文書（月 1,500 OCPU 時間・9,000 GB 時間）と一部価格表（月 3,000 OCPU 時間・18,000 GB 時間）に差異がある。4 OCPU / 24 GB を無料前提とせず、**2 OCPU / 12 GB を無料上限**として扱う。
4. **初日監視と緊急停止手順:** アップグレード初日から Cost Analysis を確認し、想定外課金を検知した際は即座に対象コンピュート・ブロックボリュームを停止・削除する。

# 11 PoC 6 項目判定記録テンプレート

`GITHUB_PUBLISH_TOKEN` を置かない状態で以下 6 項目を実測し、採用／不採用を判定する。

| # | 判定項目 | 実測結果・所要時間・証跡 | 判定（合格/不合格） |
| :-: | :--- | :--- | :---: |
| 1 | `arm64` での Docker ビルド・`npm run build`・テスト・RTM 検証・PDF/PPTX 生成完走 | 【TBD】 | 【TBD】 |
| 2 | simulate / dry-run で 1 工程完走し、工程時間がローカル PC 比で許容範囲である | 【TBD】 | 【TBD】 |
| 3 | 再起動後に GUI／デーモン／エージェント CLI 認証が復帰し無人実行で停止しない | 【TBD】 | 【TBD】 |
| 4 | 連続 7 日間の観察でメモリ使用率が `20%`（`2.4 GB`）超を維持し費用がゼロである | 【TBD】 | 【TBD】 |
| 5 | `age` バックアップ取得・二重複製・別環境での復元訓練が成功する | 【TBD】 | 【TBD】 |
| 6 | 外部回線から GUI（`8787`）／SSH（`22`）へ到達不能であることを確認する | 【TBD】 | 【TBD】 |

- **総合判定:** 【TBD】（採用 / 不採用）
- **判定理由・費用・移行判断:** 【TBD】
