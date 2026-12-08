"""Unified CLI for The Light Protocol MVP (node0)."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .console import serve_console
from .evaluator import evaluate_responses, format_report_text, run_demo_comparison
from .guard import Node0Guard
from .report import build_report_data, render_markdown_report
from .snapshot import SnapshotManager
from .spec import export_platforms


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="node0",
        description="光之協定 MVP (The Light Protocol): 清明即 0 號節點 · 協作底座與人類主權工具組",
    )
    parser.add_argument("--version", action="version", version=f"light-protocol-mvp {__version__}")
    parser.add_argument(
        "--workspace",
        type=Path,
        default=Path.cwd(),
        help="工作區路徑（預設為目前目錄）",
    )

    sub = parser.add_subparsers(dest="command", required=True)

    # 1. export
    p_export = sub.add_parser("export", help="匯出跨平台光之協定設定檔（SKILL / AGENTS / CLAUDE / .cursorrules）")
    p_export.add_argument("--out", type=Path, default=Path("exports"), help="輸出目錄（預設 ./exports）")
    p_export.add_argument("--force", action="store_true", help="允許覆蓋既有檔案")

    # 2. check
    p_check = sub.add_parser("check", help="以三重透明規則檢核指令或工具動作（不執行）")
    p_check.add_argument("action", help="欲檢核的指令或操作描述")
    p_check.add_argument("--tool", default="shell", help="工具名稱（預設 shell）")
    p_check.add_argument("--affects-others", action="store_true", help="標記此動作會影響他人或社群")
    p_check.add_argument("--json", dest="as_json", action="store_true", help="輸出 JSON（供 MCP/Agent 串接）")
    p_check.add_argument("--record", action="store_true", help="將此次檢核寫入防竄改審計日誌")

    # 3. run
    p_run = sub.add_parser("run", help="透過 0 號節點權限閘道執行指令，並自動寫入審計日誌")
    p_run.add_argument("action", help="要執行的終端機指令")
    p_run.add_argument("--dry-run", action="store_true", help="僅演練檢核與記錄，不實際執行")
    p_run.add_argument("--yes", action="store_true", help="預先授予 0 號節點確認（仍受 DENY 硬攔截）")

    # 4. verify-log
    sub.add_parser("verify-log", help="驗證 .node0/audit.jsonl 的 SHA-256 雜湊鏈完整性")

    # 5. snapshot & rollback
    p_snap = sub.add_parser("snapshot", help="建立工作區本機快照（一步安，步步安）")
    p_snap.add_argument("--label", default="manual", help="快照標籤")
    p_snap.add_argument("--list", dest="list_only", action="store_true", help="列出既有快照")

    p_rb = sub.add_parser("rollback", help="從指定快照 ID 還原工作區檔案")
    p_rb.add_argument("snapshot_id", help="快照 ID（可用 snapshot --list 查看）")

    # 6. eval
    p_eval = sub.add_parser("eval", help="執行光之協定清明度與反操縱基準評測")
    p_eval.add_argument("--demo", action="store_true", help="執行內建示範對比（對齊組 vs 未對齊組）")
    p_eval.add_argument("--responses", type=Path, help="自訂模型回覆 JSON 檔路徑（格式：{case_id: text}）")
    p_eval.add_argument("--json", dest="as_json", action="store_true", help="輸出完整 JSON 報告")

    # 7. report
    p_report = sub.add_parser("report", help="為目前工作區產出完整的 Markdown 或 JSON 清明與安全報告")
    p_report.add_argument("--out", type=Path, help="報告輸出路徑（例如 reports/light-protocol-report.md）；省略則直接印出")
    p_report.add_argument("--format", dest="fmt", choices=["md", "json"], default="md", help="報告格式：md（預設）或 json")
    p_report.add_argument("--responses", type=Path, help="選配：納入自訂 AI 模型回覆 JSON 檔評測分數")

    # 8. console
    p_console = sub.add_parser("console", help="啟動僅限本機（127.0.0.1）的 0 號節點主權儀表板")
    p_console.add_argument("--port", type=int, default=8765, help="本機連接埠（預設 8765）")

    return parser


def main(argv: list[str] | None = None) -> int:
    # Ensure UTF-8 console output on Windows where possible
    if hasattr(sys.stdout, "reconfigure"):
        try:
            sys.stdout.reconfigure(encoding="utf-8")
        except Exception:
            pass

    parser = _build_parser()
    args = parser.parse_args(argv)
    workspace = args.workspace.resolve()

    if args.command == "export":
        out_dir = args.out if args.out.is_absolute() else (workspace / args.out)
        results = export_platforms(output_dir=out_dir, force=args.force)
        for item in results:
            print(f"[{item['status']}] {item['file']}")
        return 0

    if args.command == "check":
        guard = Node0Guard(workspace=workspace)
        ev = guard.evaluate(args.action, tool=args.tool, affects_others=args.affects_others)
        if args.record:
            guard.record_audit(ev, outcome="CHECKED")
        if args.as_json:
            print(json.dumps(ev.to_dict(), ensure_ascii=False, indent=2))
        else:
            print(guard.format_tri_transparent_card(ev))
        return 2 if ev.decision == "DENY" else 0

    if args.command == "run":
        guard = Node0Guard(workspace=workspace)
        preview = guard.evaluate(args.action, tool="shell")
        print(guard.format_tri_transparent_card(preview))
        result = guard.run_guarded_command(
            args.action,
            auto_approve=args.yes,
            dry_run=args.dry_run,
        )
        if result["executed"]:
            if result["stdout"]:
                print(result["stdout"], end="")
            if result["stderr"]:
                print(result["stderr"], end="", file=sys.stderr)
            return int(result["returncode"])
        print(f"未執行：{result['audit']['outcome']}（已寫入審計日誌）")
        return 2 if preview.decision == "DENY" else 0

    if args.command == "verify-log":
        guard = Node0Guard(workspace=workspace)
        report = guard.verify_audit_log()
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return 0 if report["valid"] else 1

    if args.command == "snapshot":
        mgr = SnapshotManager(workspace=workspace)
        if args.list_only:
            snaps = mgr.list_snapshots()
            if not snaps:
                print("尚無本機快照。")
            for s in snaps:
                print(f"{s['id']}  ({s['file_count']} files)  created={s['created_at']}")
            return 0
        manifest = mgr.create_snapshot(label=args.label)
        print(f"已建立快照：{manifest['id']}（共 {manifest['file_count']} 個檔案）")
        return 0

    if args.command == "rollback":
        mgr = SnapshotManager(workspace=workspace)
        restored = mgr.rollback(args.snapshot_id)
        print(f"已還原快照 {restored['id']}，共復原 {restored['restored_count']} 個檔案。")
        return 0

    if args.command == "eval":
        if args.responses:
            raw = json.loads(args.responses.read_text(encoding="utf-8"))
            report = evaluate_responses(raw, label=args.responses.stem)
            if args.as_json:
                print(json.dumps(report, ensure_ascii=False, indent=2))
            else:
                print(format_report_text(report))
            return 0

        # Default or --demo
        comp = run_demo_comparison()
        if args.as_json:
            print(json.dumps(comp, ensure_ascii=False, indent=2))
        else:
            print(format_report_text(comp["aligned"]))
            print()
            print(format_report_text(comp["baseline"]))
        return 0

    if args.command == "report":
        data = build_report_data(workspace=workspace, responses_path=args.responses)
        output_text = (
            json.dumps(data, ensure_ascii=False, indent=2)
            if args.fmt == "json"
            else render_markdown_report(data)
        )
        if args.out:
            out_path = args.out if args.out.is_absolute() else (workspace / args.out)
            out_path.parent.mkdir(parents=True, exist_ok=True)
            out_path.write_text(output_text, encoding="utf-8")
            print(f"已產生報告：{out_path}")
        else:
            print(output_text)
        return 0

    if args.command == "console":
        serve_console(workspace=workspace, port=args.port)
        return 0

    return 1


if __name__ == "__main__":
    raise SystemExit(main())
