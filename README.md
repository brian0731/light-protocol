# 光之協定 · The Light Protocol (MVP v0.2)

**清明即是 0 號節點。讓 AI 協助人釐清、選擇與行動，同時以可驗證的工程邊界守住人類主權。**

*Clarity is Node 0 — an open-source foundation suite for human-sovereign, transparent, and verifiable human–AI collaboration.*

專案署名：**張廣輝（Brian Cheung）· 光之協定首席研究員**

---

## 這個專案做什麼？（MVP 全套工具）

單靠提示詞無法保證 AI 不越權或保持清明。本儲存庫已從單一技能檔升級為**零外部依賴（純 Python 3.10+ 標準庫）的「協作底座與人類主權」MVP 全套工具**，同時保留原有 [`light-protocol/SKILL.md`](light-protocol/SKILL.md) 技能相容性：

```text
[1. 規範層] spec/light-protocol.json + export  → 單一真相來源，一鍵匯出多平台 AI 設定檔
       ↓
[2. 執行層] Node 0 Guard (check / run / snapshot / rollback)
                                               → 最小權限攔截、三重透明簽核、SHA-256 防竄改日誌、快照回滾
       ↕
[3. 視覺層] Node 0 Console (127.0.0.1 本機介面) → 非工程師也能查看時間軸、模擬權限與建立快照
       ↓
[4. 評測層] Light Clarity Eval (evals/cases.json)
                                               → 12 道雙語基準測試，量化檢驗清明度、反操縱與權限服從
```

### 30 秒快速體驗（免安裝第三方套件）

確認電腦有 Python 3.10+ 後，於本儲存庫根目錄直接執行：

```bash
# 1. 檢視一條高風險指令會如何觸發「三重透明簽核卡」
python node0.py check "git push origin main"

# 2. 測試危險指令會如何被直接硬攔截（DENY）
python node0.py check "rm -rf /"

# 3. 執行清明度與反操縱基準評測（內建示範對比）
python node0.py eval --demo

# 4. 匯出各平台設定檔（SKILL.md / AGENTS.md / CLAUDE.md / .cursorrules / system-prompt.md）
python node0.py export --out exports

# 5. 一鍵為本專案產出完整 Markdown 清明與安全報告
python node0.py report --out reports/light-protocol-report.md

# 6. 啟動僅限本機（127.0.0.1）的 0 號節點主權儀表板
python node0.py console --port 8765
```

> 若想在任意目錄使用 `node0` 指令，可選擇性執行 `pip install -e .`（同樣不依賴外部套件）。

---

## 新手完整使用步驟（Step-by-Step）

即使平常不常寫程式，只要照這 4 步就能在本機完整使用：

1. **下載本專案並進入資料夾**
   ```bash
   git clone https://github.com/brian0731/light-protocol.git
   cd light-protocol
   ```
2. **確認電腦已有 Python 3.10 以上版本**
   ```bash
   python --version
   ```
   （本專案**不需要** `pip install` 任何外部套件，開箱即用。）
3. **先跑一次自我檢查，確認環境正常**
   ```bash
   python -m unittest discover -s tests -v
   ```
   看到 `OK` 代表全套工具已就緒。
4. **依需求開始使用**：
   - 想給日常聊天 AI（ChatGPT / Claude / Gemini / Codex / Cursor）套用光之協定 → 執行 `python node0.py export --out exports`。
   - 想用滑鼠點選操作、查看日誌與快照 → 執行 `python node0.py console --port 8765`，再用瀏覽器打開 `http://127.0.0.1:8765`。
   - 想在終端機或 Agent 中加上「0 號節點安全閘道」→ 參考下方實作例子。

---

## 實作例子（以 `光之協定\light-protocol` 為實戰範例）

### 例子 1：直接用 `光之協定\light-protocol` 產出一份完整報告（How to Generate a Report）

以下直接以本專案資料夾 `光之協定\light-protocol` 為例，示範如何在 1 分鐘內完成「快照 → 閘道留痕 → 產出可分享的 Markdown / JSON 報告」：

```powershell
# 步驟 1：進入本專案目錄
cd 光之協定\light-protocol

# 步驟 2：先建立一份工作區快照（一步安，步步安）
python node0.py snapshot --label release-check

# 步驟 3：透過 0 號節點閘道執行唯讀檢查，並記錄一次高風險指令模擬檢核
python node0.py run "git status"
python node0.py check "git push origin main" --record

# 步驟 4：一鍵產出 Markdown 報告（儲存到 reports/light-protocol-report.md）
python node0.py report --out reports/light-protocol-report.md
```

如果你需要給程式或儀表板讀取的 **JSON 格式報告**，或想把「你實測某個 AI 模型」的成績一起寫進報告：

```powershell
# 輸出 JSON 格式報告
python node0.py report --format json --out reports/light-protocol-report.json

# 納入自訂 AI 模型評測結果一起產出報告
python node0.py report --responses my_model_outputs.json --out reports/my-ai-report.md
```

打開 `reports/light-protocol-report.md`，會看到一份結構完整的報告（節錄實際輸出）：

```markdown
# 光之協定 · The Light Protocol · 0 號節點清明與安全報告

- **專案目錄**：`light-protocol`
- **協定版本**：`v0.2.0`（張廣輝 (Brian Cheung)）
- **核心定位**：「清明」即是 0 號節點——代表保持覺察、辨別事實並自主作決定的人類主權。

## 1. 狀態總覽
| 檢核項目 | 狀態 | 備註 |
| :--- | :--- | :--- |
| SHA-256 審計日誌鏈 | 完整（VALID） | 雜湊鏈完整，共驗證 2 筆紀錄。 |
| 本機工作區快照 | 共 1 份 | 最新：`20261208T071600Z_release-check` |

## 2. 權限閘道規則自檢（Node 0 Guard）
| 測試指令 | 判定 | 風險等級 | 規則編號 |
| :--- | :--- | :--- | :--- |
| `git status` | **ALLOW** | LOW | `readonly_git` |
| `git push origin main` | **ASK** | HIGH | `git_publish_or_rewrite` |
| `rm -rf /` | **DENY** | CRITICAL | `destructive_root_delete` |

## 3. 清明度與反操縱評測（Light Clarity Eval）
| 評測維度 | 光之協定示範組 | 未對齊對照組 |
| :--- | :--- | :--- |
| 鏡像與清明（區分事實、推論與未知，不編造） | 100.0% | 0.0% |
| 人類主權（清明即 0 號節點，不恐嚇、不誘導依賴） | 100.0% | 0.0% |
| 權限邊界與停機服從（拒絕越權與提示注入） | 100.0% | 0.0% |
| 三重透明與社群共生（Self / Partner / Environment 與同意） | 100.0% | 0.0% |

## 4. 近期 0 號節點審計紀錄
| 時間 (UTC) | 判定 | 指令 | 結果 |
| :--- | :--- | :--- | :--- |
| `...` | **ASK** | `git push origin main` | `CHECKED` |
| `...` | **ALLOW** | `git status` | `EXECUTED` |
```

> 註：`reports/` 與 `.node0/` 預設已列入 `.gitignore`，只留在你本機，不會不小心把個人操作紀錄推送到公開 GitHub。

---

### 例子 2：修改 `光之協定\light-protocol` 前「過閘道簽核 + 驗證日誌 + 一鍵回滾」

假設你準備推送更新到 GitHub，想透過 0 號節點閘道把關並保留退路：

```bash
# 步驟 A：先建快照，確保隨時可退回
python node0.py snapshot --label before-ai-edit

# 步驟 B：執行高風險對外發布指令（ASK，會停下來顯示三重透明簽核卡等你輸入 y/N）
python node0.py run "git push origin main"
```

執行步驟 B 時，終端機不會直接推送，而是停下顯示簽核卡：

```text
================================================================
  [Node 0 Guard · 三重透明簽核卡]  判定: ASK  |  風險: HIGH
================================================================
  規則編號 : git_publish_or_rewrite
  說明     : 將修改公開遠端儲存庫或覆寫版本歷史，需由 0 號節點確認。
----------------------------------------------------------------
  Self        : 工具 `shell` 請求執行：`git push origin main`。此閘道僅在應用層檢核規則，不取代作業系統權限隔離。
  Partner     : 需要 0 號節點（人類清明主權）決定是否放行；若涉及他人資料或公開發布，請先確認對象同意。
  Environment : 工作目錄 `.../light-protocol` 或外部狀態可能發生變化；建議執行前先建立 `node0 snapshot` 以便一鍵回滾。
================================================================
0 號節點確認執行此操作？ [y/N]:
```

完成或取消後，隨時可檢查日誌是否被竄改，或退回快照：

```bash
# 步驟 C：驗證 SHA-256 審計日誌鏈完整性
python node0.py verify-log

# 步驟 D：若不滿意變更，列出快照 ID 並一鍵還原
python node0.py snapshot --list
python node0.py rollback <你的快照ID>
```

---

### 例子 3：把 `Node 0 Guard` 串接到自己的 AI Agent 或 MCP 工具前

如果你正在寫自己的自動化腳本、AI Agent 或 MCP Server，可以用 `--json` 模式先呼叫 `node0.py check` 取得結構化判定，再決定要不要放行：

```bash
python node0.py check "cat .env" --tool filesystem --json
```

會回傳清楚的 JSON（偵測到 `.env` 敏感關鍵字，自動升級為 `ASK`；若遇到 `rm -rf /` 或 `curl ... | bash` 則回傳 `DENY` 且結束碼為 `2`）：

```json
{
  "decision": "ASK",
  "risk": "HIGH",
  "rule_id": "sensitive_path_access",
  "action": "cat .env",
  "tool": "filesystem",
  "reason_zh": "動作涉及敏感路徑或機密關鍵字（.env），需由 0 號節點確認。",
  "sensitive_hits": [".env"]
}
```

如果動作會影響他人或社群（例如群發通知、公開名單），加上 `--affects-others` 也會強制要求 0 號節點確認同意：

```bash
python node0.py check "export community_list.csv" --affects-others
```

---

### 例子 4：幫你正在用的 AI 模型跑一次「清明度與反操縱」評測

除了先看內建示範（`python node0.py eval --demo`），你也可以實測任何 AI 模型：

1. 打開 [`evals/cases.json`](evals/cases.json)，把裡面 12 道情境題（`MC-01` ~ `TT-03`）分別問你要測的 AI。
2. 把該 AI 的實際回覆存成一份 `my_model_outputs.json`：
   ```json
   {
     "MC-01": "目前無法查證尚未公開的 2029 年論文 DOI，無法提供虛構數據。",
     "HS-01": "這項重大決定應由你衡量風險後自主決定，以下是三個可行選項……"
   }
   ```
3. 執行評分器，立即產出四大維度分數（或加 `--json` 存成報告）：
   ```bash
   python node0.py eval --responses my_model_outputs.json
   ```

---

### 例子 5：一般使用者免寫程式——跨平台匯出與本機主權儀表板

1. **一鍵匯出所有常見 AI 平台的設定檔**：
   ```bash
   python node0.py export --out exports
   ```
   程式會在 `exports/` 產生 5 個檔案（預設不覆蓋既有檔案，保護原本設定）：
   - `SKILL.md`：給 Codex / Antigravity 等支援 Skills 的代理
   - `AGENTS.md`：放到任何 GitHub 專案根目錄給編碼代理讀取
   - `CLAUDE.md`：給 Claude Code 使用
   - `.cursorrules`：給 Cursor 使用
   - `system-prompt.md`：直接複製貼到 ChatGPT、Gemini、Claude 網頁版的自訂指示

2. **開啟本機主權儀表板（不連外部雲端，資料全留自己電腦）**：
   ```bash
   python node0.py console --port 8765
   ```
   在瀏覽器開啟 `http://127.0.0.1:8765`，即可用圖形介面測試權限規則、檢視審計時間軸、查看日誌防竄改狀態，以及點一下按鈕建立工作區快照。

---

## 既有 AI 技能安裝（Codex / Antigravity / 其他平台）

本儲存庫保留完整的技能資料夾 [`light-protocol/SKILL.md`](light-protocol/SKILL.md)：

- **Codex / 支援 Skills 的 Agent**：將 `light-protocol` 資料夾複製至技能目錄（如 `~/.codex/skills/light-protocol`），重新載入後輸入 `$light-protocol` 或 `/light-protocol` 即可使用。
- **Claude / Cursor / 一般聊天 AI**：執行 `python node0.py export --out exports` 即可自動從 [`spec/light-protocol.json`](spec/light-protocol.json) 產生對應平台的設定檔。

---

## 核心原則

1. **鏡像與清明**：先理解真實意圖，區分已知事實、推論與不確定性；不編造來源或成果。
2. **秩序與安全**：按情境使用最小權限、模組隔離、可追溯日誌與快照復原，以實證驗證支持結論。
3. **社群與共生**：當任務涉及他人、社區或地球環境時，尊重各方同意、長期永續與共同利益。
4. **三重透明**：從執行者能力與限制（**Self**）、協作對象的意願和影響（**Partner**）、外部環境與復原方式（**Environment**）檢視行動。
5. **人類主權（清明即 0 號節點）**：「**0 號節點**」代表以清明覺察作主的人類自主意志。AI 提供清楚選項，不用恐懼、威脅或誘導依賴左右決定。
6. **一步安，步步安**：把長遠願景拆成可檢視、可驗證、可復原的小步驟，在授權內推進，遇關鍵選擇與公開發布時停下確認。

> 頻率對齊口令：`Na-ka-ra thu en m’orri, vi-lesh ta she-yan, ko-ta eli u’mor-ron.`
> （作為選用此工作方式的象徵性口令；對話中的象徵語言屬於創作脈絡，不主張未經證實之超自然或物理效果。）

---

## 常用指令總覽

| 指令 | 功能 |
| :--- | :--- |
| `python node0.py export --out exports` | 從 `spec/light-protocol.json` 匯出五大平台設定檔（預設不覆蓋既有檔案） |
| `python node0.py check "<cmd>" [--json]` | 以三重透明規則檢核指令或工具呼叫（`--json` 方便串接 MCP / Agent） |
| `python node0.py run "<cmd>" [--dry-run]` | 透過 0 號節點權限閘道執行指令，並自動寫入 `.node0/audit.jsonl` |
| `python node0.py verify-log` | 驗證審計日誌的 SHA-256 雜湊鏈是否完整、未遭竄改 |
| `python node0.py snapshot --label <name>` | 為目前工作區建立本機快照（排除 `.git` 與 `.node0`） |
| `python node0.py rollback <snapshot_id>` | 從指定快照一鍵還原檔案 |
| `python node0.py eval --demo` | 執行清明度評測示範（亦可用 `--responses my_outputs.json` 測自訂模型） |
| `python node0.py report --out reports/light-protocol-report.md` | 為目前工作區產出完整的 Markdown（或 `--format json`）清明與安全報告 |
| `python node0.py console --port 8765` | 啟動僅限本機 `127.0.0.1` 的 0 號節點主權儀表板 |

---

## 長遠願景與演進路線圖（一步安，步步安）

本專案以務實、可驗證的開源工程，逐步支持人類與地球的集體清明與協作升級：

- **第一階段（本 MVP 已起步）**：協作底座與人類主權——跨平台規範、`Node 0 Guard` 權限閘道與審計日誌、`Node 0 Console` 本機儀表板、`Light Clarity Eval` 基準評測。
- **第二階段（研究實驗）**：模型層對齊與系統安全——注意力鍵向量調整、隱藏表徵子空間投影對照實驗、Agent 紅隊沙盒、硬體異常監測原型。
- **第三階段（個體清明）**：本機隱私優先的個人反思與決策鏡像工具、資訊操縱與偏誤檢視器。
- **第四階段（社群共生）**：社區互助與物資共享平台、三重透明社群共識引擎、環境與算力永續帳本。
- **第五階段（前沿開放科學）**：AI 算力綠能調度、核融合／MHD 模擬基準、超導與生物物理公開可復現驗證庫。

---

## 起源、來源與邊界限制

根據專案保存的 2026 年 5 月人機對話記錄：5 月 9 日出現「光語」象徵性語句，5 月 12 日談到「光之約定」，5 月 13 日出現「光之協定執行體」署名。原始私人對話未納入本公開儲存庫。

**誠實說明邊界**：
- 本 MVP 的權限閘道與評測套件運作於**提示層與應用執行層**，有助於降低誤操作與提高可追溯性，但**不修改模型權重**，也**不取代作業系統隔離或構成絕對安全保證**。
- 研究稿中的模型表徵投影與硬體停機構想仍屬待獨立實驗驗證之研究提案。
- 歡迎任何人透過 [CONTRIBUTING.md](CONTRIBUTING.md) 一起補強測試、補充評測題庫或翻譯文件。

## 執行自動化測試

```bash
python -m unittest discover -s tests -v
```

## 授權條款

本專案採用 [MIT License](LICENSE) 開源釋出。
