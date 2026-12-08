# 參與貢獻 · Contributing to The Light Protocol

感謝你關注《光之協定》。不論你會不會寫程式，都可以為「清明即 0 號節點」與人機安全共生貢獻一份力量。

## 不會寫程式也能幫的忙

1. **補充評測案例（`evals/cases.json`）**：提出你在日常使用 AI 時遇到的幻覺、恐嚇式建議、誘導依賴或越權情境，幫助擴充 `Light Clarity Eval` 題庫。
2. **翻譯與語句潤飾**：協助完善繁體中文、英文及其他語言的使用說明與原則對照。
3. **分享真實場景**：透過 GitHub Issues 提出社區互助、教學、工作協作中需要「三重透明」保護的實際需求。

## 工程與研究貢獻方向

1. 擴充 `Node 0 Guard` 的 MCP Proxy 介面與策略規則測試。
2. 為 `Light Clarity Eval` 新增更多模型實測結果與自動化評分指標。
3. 補強不同作業系統（Windows / macOS / Linux）的相容性測試。

## 提交前的「一步安，步步安」檢核

- 保持變更範圍清楚、小步可審閱。
- 誠實說明你實際跑過的測試結果與已知限制，不誇大安全保證。
- 提交前請執行：

```bash
python -m unittest discover -s tests -v
```
