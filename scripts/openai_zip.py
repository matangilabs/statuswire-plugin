"""Make the ZIP that OpenAI's plugin portal takes, from the files in plugin/.

Run: python3 scripts/openai_zip.py [output.zip]

OpenAI wants each MCP server to say how it signs people in. Anthropic's directory refuses that field in the plugin's
.mcp.json. So the field is not in the repository, and this script adds it to the copy in the ZIP.
"""
import json
import sys
import zipfile
from pathlib import Path

PLUGIN = Path(__file__).resolve().parent.parent / "plugin"
NO_SIGN_IN = {"com.openai": {"auth": {"type": "none"}}}


def contents(path: Path) -> bytes:
    if path != PLUGIN / ".mcp.json":
        return path.read_bytes()
    config = json.loads(path.read_text())
    for server in config["mcpServers"].values():
        server["extensions"] = NO_SIGN_IN
    return (json.dumps(config, indent=2) + "\n").encode()


def main() -> None:
    out = Path(sys.argv[1] if len(sys.argv) > 1 else "statuswire-openai.zip")
    # Anthropic's own folder is of no use to OpenAI.
    files = sorted(p for p in PLUGIN.rglob("*") if p.is_file() and ".claude-plugin" not in p.parts)
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for path in files:
            z.writestr(path.relative_to(PLUGIN).as_posix(), contents(path))
    print(f"{out}: {len(files)} files")


if __name__ == "__main__":
    main()
