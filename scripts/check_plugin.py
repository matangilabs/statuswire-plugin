"""Look in plugin/ for text and images that Anthropic's directory refuses.

Run: python3 scripts/check_plugin.py

The directory's automatic check matches words, so harmless text counts. The patterns here come from its findings on
versions 1.0.0 and 1.0.1. Its full list is not public: a clean result here does not promise a pass there.
"""
import json
import re
import sys
from pathlib import Path

PLUGIN = Path(__file__).resolve().parent.parent / "plugin"
MANIFEST = ".claude-plugin/plugin.json"
BINARY = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".ico", ".svg", ".woff", ".woff2", ".ttf", ".otf"}
LINK_FIELDS = {"url", "homepage", "repository", "documentationUrl", "supportUrl", "privacyPolicyUrl", "termsOfServiceUrl"}

TEXT = {
    "install step": r"\b(un|re)?install\w*|\bdownload\w*|\bfetch\w*|\bsetup\.(py|sh)\b",
    "package manager": r"\b(npm|npx|pnpm|yarn|bunx?|deno|pip[x3]?|uvx?|poetry|conda|brew|homebrew|apt(-get)?|gem|cargo|composer|"
                       r"docker|podman)\b",
    "shell command": r"\b(curl|wget|bash|zsh|sh|sudo|chmod|chown|eval|exec|rm -|git (clone|pull|push)|ssh|scp|powershell|"
                     r"python3?|node)\b",
    "slash command": r"(?<![\w/.:)])/(plugin|mcp|config|hooks|agents|permissions)\b",
    "variable": r"\$\w+|\$[{(]|%\w+%",
    "settings or credentials file": r"\.mcp\.json|\.env\b|\.claude\b|\.codex|\.npmrc|\.netrc|\.aws\b|\.ssh\b|\.git\b|"
                                    r"settings(\.local)?\.json|credentials|hooks\.json|plugin\.json|package\.json",
    "hook": r"\bhooks?\b|\b(Pre|Post)(ToolUse|Compact)\w*|\bSession(Start|End)\b|\bUserPromptSubmit\b|\bSubagent\w*|"
            r"\bStopFailure\b",
    "agent file or agent": r"\b(CLAUDE|AGENTS|GEMINI|SKILL)\.md\b|\b(sub)?agents?\b",
    "command option": r"(?<![\w-])--[A-Za-z][\w-]*|\ballowed-?tools\b",
    "character code": r"&(#\d+|#x[0-9a-f]+|[a-z]+);",
    "code that looks like an address": r"\b(window|document|process|self|top)\.\w+",
    "image or font name": r"\.(png|jpe?g|gif|webp|ico|svg|woff2?|ttf|otf)\b",
}
ADDRESS = r"\bhttps?://|\bwww\.|\b[\w-]+\.(com|org|net|io|dev|foo|ai|app|md|sh|top)\b"
LINK = r"\[[^\]\n]+\]\(https://[^\s()<>]+\)"


def values(node, key=""):
    """Each text value in a JSON document, with the name of its field."""
    if isinstance(node, dict):
        for k, v in node.items():
            yield from values(v, k)
    elif isinstance(node, list):
        for v in node:
            yield from values(v, key)
    elif isinstance(node, str):
        yield key, node


def main() -> int:
    found = []
    icon = json.loads((PLUGIN / MANIFEST).read_text()).get("icon", "")
    for path in sorted(p for p in PLUGIN.rglob("*") if p.is_file()):
        name = path.relative_to(PLUGIN).as_posix()
        if path.suffix.lower() in BINARY:
            if name != icon.removeprefix("./"):
                found.append((name, 0, "image or font other than the icon", ""))
            continue
        text = path.read_text(encoding="utf-8")
        address_ok = name in ("README.md", "LICENSE")
        if path.suffix == ".json":
            # The icon's own field, and fields that hold a link, are where the directory expects them.
            kept = [v for k, v in values(json.loads(text)) if k in LINK_FIELDS or (name == MANIFEST and k == "icon")]
            for value in kept:
                text = text.replace(json.dumps(value), '""')
        for number, line in enumerate(text.splitlines(), 1):
            plain = re.sub(LINK, "", line)
            if "](" in plain or re.search(r"<https?:|\]\[|^\s*\[[^\]]+\]:", plain):
                found.append((name, number, "link that is not plain [text](address)", line.strip()[:80]))
            if re.search(ADDRESS, plain if address_ok else line, re.I):
                found.append((name, number, "web address", line.strip()[:80]))
            for kind, pattern in TEXT.items():
                if m := re.search(pattern, plain, re.I):
                    found.append((name, number, kind, m.group()))
    for name, number, kind, match in found:
        print(f"plugin/{name}:{number}: {kind}: {match}")
    print(f"{len(found)} found")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
