"""Make the ZIP that OpenAI's plugin portal takes, from the files in plugin/.

Run: python3 scripts/openai_zip.py [output.zip]

OpenAI wants each MCP server to say how it signs people in. Anthropic's directory refuses that field in the plugin's
.mcp.json. It also refuses images in the plugin other than its own icon, and text that names one. So the field, the
logo and its path are not in plugin/, and this script adds them to the ZIP.
"""
import json
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PLUGIN = ROOT / "plugin"
LOGO = "assets/icon.svg"
NO_SIGN_IN = {"com.openai": {"auth": {"type": "none"}}}


def contents(path: Path) -> bytes:
    name = path.relative_to(PLUGIN).as_posix()
    if name not in (".mcp.json", ".codex-plugin/plugin.json"):
        return path.read_bytes()
    config = json.loads(path.read_text())
    if name == ".mcp.json":
        for server in config["mcpServers"].values():
            server["extensions"] = NO_SIGN_IN
    else:
        config["interface"].update(composerIcon=f"./{LOGO}", logo=f"./{LOGO}")
    return (json.dumps(config, indent=2, ensure_ascii=False) + "\n").encode()


def main() -> None:
    out = Path(sys.argv[1] if len(sys.argv) > 1 else "statuswire-openai.zip")
    # Anthropic's own folder is of no use to OpenAI.
    files = sorted(p for p in PLUGIN.rglob("*") if p.is_file() and ".claude-plugin" not in p.parts)
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for path in files:
            z.writestr(path.relative_to(PLUGIN).as_posix(), contents(path))
        z.write(ROOT / LOGO, LOGO)
    print(f"{out}: {len(files) + 1} files")


if __name__ == "__main__":
    main()
