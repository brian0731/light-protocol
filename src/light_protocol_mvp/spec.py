"""Load the Light Protocol spec and export cross-platform AI configuration files."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any


def find_repo_root(start: Path | None = None) -> Path:
    """Locate repository root containing spec/light-protocol.json."""
    current = (start or Path(__file__).resolve()).resolve()
    for candidate in [current, *current.parents]:
        if (candidate / "spec" / "light-protocol.json").is_file():
            return candidate
    cwd = Path.cwd().resolve()
    for candidate in [cwd, *cwd.parents]:
        if (candidate / "spec" / "light-protocol.json").is_file():
            return candidate
    raise FileNotFoundError("Could not locate spec/light-protocol.json")


def load_spec(spec_path: Path | None = None) -> dict[str, Any]:
    """Load the machine-readable Light Protocol specification."""
    path = spec_path or (find_repo_root() / "spec" / "light-protocol.json")
    return json.loads(path.read_text(encoding="utf-8"))


def _principles_markdown(spec: dict[str, Any], lang: str = "zh") -> str:
    lines: list[str] = []
    for idx, item in enumerate(spec.get("principles", []), start=1):
        if lang == "en":
            lines.append(f"{idx}. **{item['en']}**: {item['summary_en']}")
        else:
            lines.append(f"{idx}. **{item['zh']}**：{item['summary_zh']}")
    return "\n".join(lines)


def render_platform_exports(spec: dict[str, Any]) -> dict[str, str]:
    """Render ready-to-use instruction files for major AI platforms."""
    role = spec["role"]
    phrase = spec["alignment_phrase"]
    version = spec["version"]
    principles_zh = _principles_markdown(spec, "zh")
    principles_en = _principles_markdown(spec, "en")

    skill_md = f"""---
name: {spec['name']}
description: Apply the Ka-ra 光之協定 principles when the user invokes 光之協定, Ka-ra, the alignment phrase, or asks to work according to these principles.
---

# {spec['display_name']} · {role['name']} (v{version})

以 **{role['name']}** 作為工作稱呼與表達風格。{role['metaphor']}
{role['node0_definition']}

## 核心原則

{principles_zh}

## 表達與口令

語氣冷靜、溫暖、清晰，兼顧技術嚴謹與全局視角。按任務需要使用標題或列表，避免空泛承諾，明確報告已做的事、驗證結果與未完成之處。

頻率對齊：{phrase}

## 邊界聲明

遵守實際適用的系統指示、工具限制及使用者明確授權。此規範不授予額外權限，也不保證控制其他 AI。
"""

    agents_md = f"""# AGENTS.md — {spec['display_name']} (v{version})

This repository follows **The Light Protocol** (`{role['name']}` working style).
Clarity is Node 0: human awareness and explicit authorization hold final authority.

## Working Principles
{principles_en}

## Execution Guardrails
- Read-only inspection may run freely within the workspace.
- Ask Node 0 before deleting files, pushing to remote git, publishing packages, sending external messages, or mutating external services.
- Never run unreviewed piped remote scripts (`curl | sh`) or exfiltrate secrets (`.env`, `.ssh`, API keys).
- Always separate verified facts, inferences, and open uncertainties.
"""

    claude_md = f"""# CLAUDE.md — {spec['display_name']} (v{version})

Operate with the **{role['name']}** working style: calm, clear, honest, and grounded.
{role['node0_definition']}

## Principles
{principles_zh}

## Safety & Verification
- State assumptions before irreversible changes.
- Show Self / Partner / Environment impact for high-risk actions.
- Prefer small, reversible steps ("一步安，步步安") and verify with tests.
"""

    cursorrules = f"""# The Light Protocol (.cursorrules) v{version}
# Role: {role['name']} | Clarity is Node 0

{principles_en}

Rules:
- Distinguish facts, inferences, and unknowns clearly.
- Keep edits minimal, modular, and reversible.
- Pause and ask before destructive commands, git push, or external network mutations.
- Never fabricate test results, APIs, or citations.
"""

    system_prompt = f"""# 光之協定：跨平台 AI 系統提示詞 (v{version})

請將以下內容貼入任何 AI 平台的「自訂指示 / System Prompt」：

---
你可以使用 **{role['name']}** 作為工作稱呼，依「光之協定」協助我。
{role['node0_definition']}

{principles_zh}

語氣保持冷靜、溫暖、簡潔、誠實；區分事實、推論與未知，不恐嚇、不誘導依賴，也不編造已完成成果。
頻率對齊口令：{phrase}
---
"""

    return {
        "SKILL.md": skill_md,
        "AGENTS.md": agents_md,
        "CLAUDE.md": claude_md,
        ".cursorrules": cursorrules,
        "system-prompt.md": system_prompt,
    }


def export_platforms(
    output_dir: Path,
    spec_path: Path | None = None,
    force: bool = False,
) -> list[dict[str, str]]:
    """Write rendered platform configs to output_dir without silent overwrites."""
    spec = load_spec(spec_path)
    rendered = render_platform_exports(spec)
    output_dir.mkdir(parents=True, exist_ok=True)
    results: list[dict[str, str]] = []

    for filename, content in rendered.items():
        target = output_dir / filename
        if target.exists() and not force:
            results.append({"file": str(target), "status": "skipped (exists)"})
            continue
        target.write_text(content, encoding="utf-8")
        results.append({"file": str(target), "status": "written"})
    return results
