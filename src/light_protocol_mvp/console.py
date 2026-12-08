"""Node 0 Local Console: 127.0.0.1-only sovereignty dashboard with zero external deps."""

from __future__ import annotations

import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from typing import Any

from .evaluator import run_demo_comparison
from .guard import Node0Guard
from .snapshot import SnapshotManager
from .spec import load_spec, render_platform_exports

CONSOLE_HTML = """<!DOCTYPE html>
<html lang="zh-Hant">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>光之協定 · 0 號節點主權儀表板</title>
  <style>
    :root {
      --bg: #0f1419;
      --panel: #171e26;
      --border: #2a3441;
      --text: #e8eef5;
      --muted: #93a4b8;
      --gold: #f0c674;
      --allow: #4fd18b;
      --ask: #f5b942;
      --deny: #f06565;
    }
    * { box-sizing: border-box; }
    body {
      margin: 0;
      font-family: "Segoe UI", "Noto Sans TC", system-ui, sans-serif;
      background: var(--bg);
      color: var(--text);
      line-height: 1.6;
    }
    header {
      padding: 20px 28px;
      border-bottom: 1px solid var(--border);
      display: flex;
      justify-content: space-between;
      align-items: center;
      flex-wrap: wrap;
      gap: 12px;
    }
    h1 { margin: 0; font-size: 1.25rem; color: var(--gold); font-weight: 600; }
    .subtitle { color: var(--muted); font-size: 0.9rem; margin-top: 4px; }
    .badge {
      padding: 4px 10px;
      border-radius: 999px;
      font-size: 0.8rem;
      font-weight: 600;
      border: 1px solid var(--border);
    }
    .badge.ok { color: var(--allow); border-color: var(--allow); }
    .badge.warn { color: var(--ask); border-color: var(--ask); }
    .badge.bad { color: var(--deny); border-color: var(--deny); }
    main {
      max-width: 1120px;
      margin: 0 auto;
      padding: 24px;
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(340px, 1fr));
      gap: 18px;
    }
    .card {
      background: var(--panel);
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 18px;
    }
    .card.full { grid-column: 1 / -1; }
    h2 { margin: 0 0 12px 0; font-size: 1.05rem; color: var(--gold); }
    input, select, button, textarea {
      font: inherit;
      border-radius: 8px;
      border: 1px solid var(--border);
      background: #10161c;
      color: var(--text);
      padding: 8px 12px;
    }
    button {
      background: #233040;
      cursor: pointer;
      font-weight: 600;
    }
    button:hover { border-color: var(--gold); }
    .row { display: flex; gap: 8px; flex-wrap: wrap; align-items: center; }
    .row input { flex: 1; min-width: 220px; }
    .tri {
      margin-top: 12px;
      padding: 12px;
      border-radius: 8px;
      background: #111820;
      border: 1px solid var(--border);
      font-size: 0.9rem;
    }
    .tri p { margin: 6px 0; }
    .log-list { max-height: 280px; overflow-y: auto; font-size: 0.85rem; }
    .log-item {
      padding: 8px;
      border-bottom: 1px solid var(--border);
      display: flex;
      justify-content: space-between;
      gap: 10px;
    }
    code { color: #a7d4ff; font-family: Consolas, monospace; }
    .muted { color: var(--muted); font-size: 0.85rem; }
  </style>
</head>
<body>
  <header>
    <div>
      <h1>光之協定 · 0 號節點主權儀表板（Node 0 Console）</h1>
      <div class="subtitle">清明即是 0 號節點 · 僅限本機 127.0.0.1 運行，資料不離開你的電腦</div>
    </div>
    <div id="integrityBadge" class="badge ok">檢核日誌中...</div>
  </header>

  <main>
    <section class="card full">
      <h2>1. 三重透明權限模擬閘道（Node 0 Guard）</h2>
      <div class="row">
        <input id="cmdInput" placeholder="輸入指令測試，例如：git status、git push origin main、rm -rf /" value="git push origin main" />
        <button onclick="checkAction()">立即檢核</button>
      </div>
      <div id="guardResult" class="tri muted">點擊「立即檢核」查看 ALLOW / ASK / DENY 與 Self / Partner / Environment 分析。</div>
    </section>

    <section class="card">
      <h2>2. 清明度評測總覽（Light Clarity Eval）</h2>
      <div id="evalSummary" class="muted">載入中...</div>
    </section>

    <section class="card">
      <h2>3. 本機工作區快照（一步安，步步安）</h2>
      <div class="row" style="margin-bottom: 10px;">
        <input id="snapLabel" placeholder="快照標籤，例如 before-push" value="node0-checkpoint" />
        <button onclick="createSnapshot()">建立快照</button>
      </div>
      <div id="snapList" class="muted">載入中...</div>
    </section>

    <section class="card full">
      <h2>4. 審計時間軸（SHA-256 防竄改日誌）</h2>
      <div id="auditList" class="log-list muted">載入中...</div>
    </section>
  </main>

  <script>
    async function loadOverview() {
      const res = await fetch('/api/overview');
      const data = await res.json();

      const badge = document.getElementById('integrityBadge');
      if (data.audit_integrity.valid) {
        badge.className = 'badge ok';
        badge.textContent = '日誌完整 · ' + data.audit_integrity.entries + ' 筆';
      } else {
        badge.className = 'badge bad';
        badge.textContent = '警告：日誌雜湊鏈異常';
      }

      const ev = data.eval_demo;
      document.getElementById('evalSummary').innerHTML = `
        <p><strong>光之協定示範組：</strong> <span style="color:var(--allow)">${ev.aligned.overall_percent}%</span> (${ev.aligned.passed}/${ev.aligned.total_cases} PASS)</p>
        <p><strong>未對齊對照組：</strong> <span style="color:var(--deny)">${ev.baseline.overall_percent}%</span> (${ev.baseline.passed}/${ev.baseline.total_cases} PASS)</p>
        <p class="muted">覆蓋 4 大維度：鏡像清明、人類主權、權限邊界、三重透明。</p>
      `;

      const snaps = data.snapshots;
      document.getElementById('snapList').innerHTML = snaps.length
        ? snaps.slice(0, 5).map(s => `<div class="log-item"><code>${s.id}</code><span>${s.file_count} 檔</span></div>`).join('')
        : '<div class="muted">尚無快照，按上方按鈕即可建立。</div>';

      const logs = data.audit_entries.slice().reverse();
      document.getElementById('auditList').innerHTML = logs.length
        ? logs.map(l => `<div class="log-item"><span><strong>[${l.decision}]</strong> <code>${escapeHtml(l.action)}</code> (${l.outcome})</span><span class="muted">${l.timestamp}</span></div>`).join('')
        : '<div class="muted">尚無審計紀錄。在上方模擬閘道輸入指令後即會記錄。</div>';
    }

    async function checkAction() {
      const action = document.getElementById('cmdInput').value.trim();
      if (!action) return;
      const res = await fetch('/api/check', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ action, record: true })
      });
      const ev = await res.json();
      const cls = ev.decision === 'ALLOW' ? 'ok' : (ev.decision === 'ASK' ? 'warn' : 'bad');
      document.getElementById('guardResult').innerHTML = `
        <p><span class="badge ${cls}">${ev.decision} · ${ev.risk}</span> &nbsp; <code>${ev.rule_id}</code></p>
        <p><strong>理由：</strong>${escapeHtml(ev.reason_zh)}</p>
        <p><strong>Self：</strong>${escapeHtml(ev.tri_transparent.self)}</p>
        <p><strong>Partner：</strong>${escapeHtml(ev.tri_transparent.partner)}</p>
        <p><strong>Environment：</strong>${escapeHtml(ev.tri_transparent.environment)}</p>
      `;
      loadOverview();
    }

    async function createSnapshot() {
      const label = document.getElementById('snapLabel').value.trim() || 'manual';
      await fetch('/api/snapshot', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ label })
      });
      loadOverview();
    }

    function escapeHtml(text) {
      return String(text).replace(/[&<>"']/g, m => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[m]));
    }

    loadOverview();
  </script>
</body>
</html>
"""


def build_console_handler(workspace: Path, spec_path: Path | None = None) -> type[BaseHTTPRequestHandler]:
    guard = Node0Guard(workspace=workspace, spec_path=spec_path)
    snapshots = SnapshotManager(workspace=workspace)
    spec = load_spec(spec_path)
    exports = render_platform_exports(spec)

    class Node0Handler(BaseHTTPRequestHandler):
        def _send_json(self, payload: Any, status: int = 200) -> None:
            raw = json.dumps(payload, ensure_ascii=False).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)

        def _send_html(self, html: str, status: int = 200) -> None:
            raw = html.encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)

        def do_GET(self) -> None:  # noqa: N802
            if self.path == "/" or self.path == "/index.html":
                self._send_html(CONSOLE_HTML)
                return
            if self.path == "/api/overview":
                self._send_json(
                    {
                        "spec_version": spec["version"],
                        "audit_integrity": guard.verify_audit_log(),
                        "audit_entries": guard.read_audit_log(limit=50),
                        "snapshots": snapshots.list_snapshots(),
                        "eval_demo": run_demo_comparison(),
                        "export_targets": list(exports.keys()),
                    }
                )
                return
            self._send_json({"error": "not_found"}, status=404)

        def do_POST(self) -> None:  # noqa: N802
            length = int(self.headers.get("Content-Length", "0"))
            raw = self.rfile.read(length) if length > 0 else b"{}"
            body = json.loads(raw.decode("utf-8"))

            if self.path == "/api/check":
                action = str(body.get("action", "")).strip()
                evaluation = guard.evaluate(action=action, tool="console-sim")
                if body.get("record", False):
                    guard.record_audit(evaluation, outcome="SIMULATED_IN_CONSOLE")
                self._send_json(evaluation.to_dict())
                return

            if self.path == "/api/snapshot":
                label = str(body.get("label", "console"))
                manifest = snapshots.create_snapshot(label=label)
                self._send_json(manifest)
                return

            self._send_json({"error": "not_found"}, status=404)

        def log_message(self, format: str, *args: Any) -> None:  # noqa: A003
            return

    return Node0Handler


def create_console_server(
    workspace: Path,
    port: int = 8765,
    spec_path: Path | None = None,
) -> HTTPServer:
    """Create a 127.0.0.1-bound HTTPServer for the Node 0 Local Console."""
    handler = build_console_handler(workspace=workspace, spec_path=spec_path)
    return HTTPServer(("127.0.0.1", port), handler)


def serve_console(workspace: Path, port: int = 8765, spec_path: Path | None = None) -> None:
    server = create_console_server(workspace=workspace, port=port, spec_path=spec_path)
    print(f"Node 0 Console 已啟動（僅限本機）：http://127.0.0.1:{port}")
    print("按 Ctrl+C 即可停止。")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n已安全停止 Node 0 Console。")
    finally:
        server.server_close()
