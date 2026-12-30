#!/usr/bin/env bash
# Oracle Cloud / WSL2 常駐環境の事前診断スクリプト（text/json出力・終了コード0/1/2）です
# 厳格モード（未定義変数・コマンド失敗・パイプ失敗で即時停止）を有効にします
set -euo pipefail

# 出力形式の既定値をtextとします
OUTPUT_FORMAT="text"

# コマンドライン引数を走査して検証します
while [ "$#" -gt 0 ]; do
    # オプション名に応じて分岐します
    case "$1" in
        --format)
            # 値引数が存在するか確認します
            if [ "$#" -lt 2 ]; then
                # 引数不足エラーを標準エラー出力へ通知します
                echo "[ERROR] --format には text または json を指定してください。" >&2
                # 引数不正終了コード2を返します
                exit 2
            fi
            # 指定形式を格納します
            OUTPUT_FORMAT="$2"
            # 2要素分進めます
            shift 2
            ;;
        *)
            # 未対応オプションを標準エラー出力へ通知します
            echo "[ERROR] 未対応オプション: $1" >&2
            # 引数不正終了コード2を返します
            exit 2
            ;;
    esac
done

# 出力形式がtextまたはjsonであることを検証します
if [ "$OUTPUT_FORMAT" != "text" ] && [ "$OUTPUT_FORMAT" != "json" ]; then
    # 不正形式を通知します
    echo "[ERROR] --format は text または json のみ指定できます。" >&2
    # 引数不正終了コード2を返します
    exit 2
fi

# 検査ロジック本体はPython標準ライブラリでJSONスキーマを厳密に生成します
python3 - "$OUTPUT_FORMAT" <<'PYEOF'
# 標準ライブラリを読み込みます
from datetime import datetime, timedelta, timezone
import json
import os
from pathlib import Path
import platform
import shutil
import subprocess
import sys
import time

# 出力形式を引数から受け取ります
out_fmt = sys.argv[1]
# JSTタイムゾーン定数です
jst = timezone(timedelta(hours=9))
# 検査結果リストを初期化します
checks = []

# チェック項目を構造化追加する補助関数です
def add_check(check_id, status, detail):
    # 必須3フィールドで追記します
    checks.append({"id": check_id, "status": status, "detail": detail})

# 1. CPUアーキテクチャを記録します
machine = platform.machine()
# aarch64はPASS、その他は開発環境想定WARNとします
add_check("arch", "PASS" if machine == "aarch64" else "WARN", f"machine={machine}")

# 2. タイムゾーン確認（Asia/Tokyo推奨）を行います
tz_val = os.environ.get("TZ", "")
# /etc/timezone等も含めて判定します
tz_ok = tz_val == "Asia/Tokyo"
# 未設定時は/etc/timezoneを参照します
if not tz_ok and Path("/etc/timezone").is_file():
    # ファイル内容を確認します
    tz_ok = Path("/etc/timezone").read_text(encoding="utf-8", errors="ignore").strip() == "Asia/Tokyo"
# 結果を記録します
add_check("timezone", "PASS" if tz_ok else "WARN", f"tz_asia_tokyo={tz_ok}")

# 2b. NTP時刻同期状態を確認します
if shutil.which("timedatectl"):
    # timedatectl呼出時の例外を捕捉してWARN扱いへ丸めます
    try:
        # NTPSynchronizedプロパティ値を取得します
        ntp_res = subprocess.run(["timedatectl", "show", "-p", "NTPSynchronized", "--value"], capture_output=True, text=True, timeout=5, check=False)
        # 出力がyesと一致するか判定します
        ntp_ok = ntp_res.stdout.strip().lower() == "yes"
        # NTP同期検査結果を記録します
        add_check("ntp_sync", "PASS" if ntp_ok else "WARN", f"ntp_synced={ntp_ok}")
    # 例外発生時は検査エラーとしてWARN記録します
    except Exception as exc:
        # 例外クラス名のみを詳細へ記録します
        add_check("ntp_sync", "WARN", f"check_error={type(exc).__name__}")
# timedatectl未導入環境ではWARN記録します
else:
    # コマンド不在を記録します
    add_check("ntp_sync", "WARN", "timedatectl_unavailable")

# 3. 必須CLIツールおよびDocker Compose疎通の有無を検査します
for tool in ("docker", "age", "flock", "git"):
    # PATH上での存在を確認します
    found = shutil.which(tool) is not None
    # 未導入時は環境依存確認WARNとします
    add_check(f"tool_{tool}", "PASS" if found else "WARN", f"available={found}")
# Docker本体が存在する場合のみComposeバージョンを検査します
if shutil.which("docker"):
    # docker compose呼出時の例外を捕捉します
    try:
        # docker compose versionコマンドを実行します
        dc_res = subprocess.run(["docker", "compose", "version"], capture_output=True, text=True, timeout=5, check=False)
        # 終了コード0ならPASS、非ゼロならWARNを記録します
        add_check("docker_compose", "PASS" if dc_res.returncode == 0 else "WARN", f"rc={dc_res.returncode}")
    # 実行例外時はWARN記録します
    except Exception as exc:
        # 例外クラス名のみを記録します
        add_check("docker_compose", "WARN", f"check_error={type(exc).__name__}")
# Docker未導入環境ではWARN記録します
else:
    # Docker不在を記録します
    add_check("docker_compose", "WARN", "docker_unavailable")

# 3b. UFWおよび8787番ポートの0.0.0.0露出検査を行います
if shutil.which("ufw"):
    # ufw status実行時の例外を捕捉します
    try:
        # ufw statusコマンドを実行します
        ufw_res = subprocess.run(["ufw", "status"], capture_output=True, text=True, timeout=5, check=False)
        # 出力内にstatus: activeが含まれるか判定します
        ufw_active = "status: active" in ufw_res.stdout.lower()
        # UFW有効状態を記録します
        add_check("ufw_status", "PASS" if ufw_active else "WARN", f"active={ufw_active}")
    # 実行例外時はWARN記録します
    except Exception as exc:
        # 例外クラス名のみを記録します
        add_check("ufw_status", "WARN", f"check_error={type(exc).__name__}")
# UFW未導入環境ではWARN記録します
else:
    # UFW不在を記録します
    add_check("ufw_status", "WARN", "ufw_unavailable")
# ssコマンドが存在する場合に8787番ポートの公開バインドを検査します
if shutil.which("ss"):
    # ss実行時の例外を捕捉します
    try:
        # 待受TCPソケット一覧を取得します
        ss_res = subprocess.run(["ss", "-tln"], capture_output=True, text=True, timeout=5, check=False)
        # 全インタフェース待受8787番が存在するか判定します
        exposed_8787 = any(("0.0.0.0:8787" in ln or "[::]:8787" in ln or "*:8787" in ln) for ln in ss_res.stdout.splitlines())
        # 公開バインド検知時はFAILを記録します
        add_check("port_8787_exposure", "FAIL" if exposed_8787 else "PASS", f"public_bind={exposed_8787}")
    # 実行例外時はWARN記録します
    except Exception as exc:
        # 例外クラス名のみを記録します
        add_check("port_8787_exposure", "WARN", f"check_error={type(exc).__name__}")
# ss未導入環境ではWARN記録します
else:
    # ss不在を記録します
    add_check("port_8787_exposure", "WARN", "ss_unavailable")

# 4. トークン分離（クラウドでのGITHUB_PUBLISH_TOKEN非配置・旧名未使用）を確認します
has_publish = bool(os.environ.get("GITHUB_PUBLISH_TOKEN", "").strip())
# 旧互換変数名の混入を検査します
legacy_vars = [k for k in ("GITHUB_PERSONAL_ACCESS_TOKEN", "GITHUB_PAT_MARP_SLIDE_MCP", "GITHUB_TOKEN") if os.environ.get(k, "").strip()]
# クラウド常駐機で公開トークンや旧名が検出された場合はFAILとします
if has_publish or legacy_vars:
    # 違反理由を記録します
    add_check("token_separation", "FAIL", f"publish_present={has_publish},legacy={legacy_vars}")
else:
    # 分離適合を記録します
    add_check("token_separation", "PASS", "clean")

# 4b. バックアップ出力先およびage公開鍵配置を確認します
age_rec = os.environ.get("MARP_AGE_RECIPIENT_FILE", "").strip()
# age公開鍵パスが設定されている場合はファイル実在を検査します
if age_rec:
    # 不在時はFAIL、存在時はPASSを記録します
    add_check("age_recipient", "PASS" if Path(age_rec).is_file() else "FAIL", f"exists={Path(age_rec).is_file()}")
# 未設定時はWARNを記録します
else:
    # 未設定通知を記録します
    add_check("age_recipient", "WARN", "MARP_AGE_RECIPIENT_FILE not set")
# バックアップ出力ディレクトリ環境変数を取得します
backup_out = os.environ.get("MARP_BACKUP_OUT_DIR", "").strip()
# 設定されている場合はディレクトリ実在を検査します
if backup_out:
    # 不在時はWARN、存在時はPASSを記録します
    add_check("backup_dir", "PASS" if Path(backup_out).is_dir() else "WARN", f"exists={Path(backup_out).is_dir()}")
# 未設定時はWARNを記録します
else:
    # 未設定通知を記録します
    add_check("backup_dir", "WARN", "MARP_BACKUP_OUT_DIR not set")

# 5. 無人エージェントCLIの非対話実行可能確認を行います
agent_cli = os.environ.get("MARP_AGENT_CLI_CHECK", "")
# 未指定時はスキップ通知WARNとします
if not agent_cli:
    # 確認対象未指定を記録します
    add_check("agent_cli_unattended", "WARN", "MARP_AGENT_CLI_CHECK not set")
else:
    # 検査対象パスオブジェクトを作成します
    cli_path = Path(agent_cli)
    # PATH上存在または実在ファイルかつ実行権限ありを判定します
    cli_found = shutil.which(agent_cli) is not None or (cli_path.is_file() and os.access(cli_path, os.X_OK))
    # 結果を記録します
    add_check("agent_cli_unattended", "PASS" if cli_found else "FAIL", f"cli_executable={cli_found}")

# 6. ディスク使用率閾値（80% WARN / 90% FAIL）を検査します
state_dir_env = os.environ.get("MARP_HARNESS_STATE_DIR", "")
# 検査対象は状態ディレクトリまたはカレントディレクトリです
disk_target = Path(state_dir_env) if state_dir_env and Path(state_dir_env).exists() else Path(".")
# ディスク使用状況を取得します
usage = shutil.disk_usage(disk_target)
# 使用率パーセントを算出します
used_pct = (usage.used / usage.total * 100.0) if usage.total > 0 else 0.0
# 閾値に応じてステータスを判定します
disk_status = "FAIL" if used_pct >= 90.0 else ("WARN" if used_pct >= 80.0 else "PASS")
# 結果を記録します
add_check("disk_usage", disk_status, f"used_pct={used_pct:.1f}")

# 7. デーモンハートビート鮮度（120秒超過FAIL）を検査します
if state_dir_env:
    # ハートビートファイルパスを構築します
    hb_path = Path(state_dir_env) / "daemon.heartbeat.json"
    # ファイルが存在する場合のみ鮮度計算します
    if hb_path.is_file():
        # JSON読込で例外が起きた場合はFAILとします
        try:
            # ハートビート内容を読み込みます
            hb_data = json.loads(hb_path.read_text(encoding="utf-8"))
            # 経過秒数を算出します
            age_sec = int(time.time()) - int(hb_data.get("updated_at_epoch", 0))
            # 120秒超過ならFAIL、以内ならPASSとします
            add_check("daemon_heartbeat", "PASS" if age_sec <= 120 else "FAIL", f"age_seconds={age_sec}")
        except Exception as exc:
            # 破損時はFAILを記録します
            add_check("daemon_heartbeat", "FAIL", f"parse_error={type(exc).__name__}")
    else:
        # 初回起動前はWARNとします
        add_check("daemon_heartbeat", "WARN", "heartbeat_missing")
else:
    # 状態ディレクトリ未設定時はWARNとします
    add_check("daemon_heartbeat", "WARN", "state_dir_unset")

# 8. idle回収観察用メモリ使用率スナップショットを記録します
mem_total_kb = 0
# 空き相当メモリ量（MemAvailable）を初期化します
mem_avail_kb = 0
# /proc/meminfoから実測値を読み取ります
if Path("/proc/meminfo").is_file():
    # 各行を走査して必要キーを抽出します
    for line in Path("/proc/meminfo").read_text(encoding="utf-8", errors="ignore").splitlines():
        # 総メモリ容量を取得します
        if line.startswith("MemTotal:"):
            # kB値を整数変換します
            mem_total_kb = int(line.split()[1])
        # 利用可能メモリ容量を取得します
        elif line.startswith("MemAvailable:"):
            # kB値を整数変換します
            mem_avail_kb = int(line.split()[1])
# 使用率パーセントを計算します
mem_used_pct = ((mem_total_kb - mem_avail_kb) / mem_total_kb * 100.0) if mem_total_kb > 0 else 0.0
# 観察記録としてPASS（idle条件20%判定材料）で残します
add_check("memory_observation", "PASS", f"used_pct={mem_used_pct:.1f}")

# 9. FAILが1件以上あればoverall_statusをFAILとします
has_fail = any(c["status"] == "FAIL" for c in checks)
# WARNのみならWARN、全件PASSならPASSとします
has_warn = any(c["status"] == "WARN" for c in checks)
# 全体ステータスを確定します
overall = "FAIL" if has_fail else ("WARN" if has_warn else "PASS")
# 出力レポート辞書を構築します
report = {
    "overall_status": overall,
    "checked_at_jst": datetime.now(jst).isoformat(),
    "checks": checks,
}
# 指定形式に応じて出力します
if out_fmt == "json":
    # 構造化JSONを標準出力へ返します
    print(json.dumps(report, ensure_ascii=False, indent=2))
else:
    # 人間可読テキスト形式で出力します
    print(f"overall_status: {overall} ({report['checked_at_jst']})")
    # 各検査行を列挙します
    for item in checks:
        # 1行ごとにステータスと詳細を表示します
        print(f"  [{item['status']}] {item['id']}: {item['detail']}")
# FAIL時のみ終了コード1、PASS/WARNは0で終了します
sys.exit(1 if has_fail else 0)
PYEOF
