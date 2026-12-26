"""Make the ZIP that OpenAI's plugin portal takes: the files in plugin/, and OpenAI's own files.

Run: python3 scripts/openai_zip.py [output.zip]

Anthropic's directory refuses OpenAI's manifest, a logo and the sign-in field of an MCP server inside plugin/. So the
manifest is in openai/, the logo is in assets/, and this script adds all three to the ZIP.
"""
import json
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PLUGIN = ROOT / "plugin"
NO_SIGN_IN = {"com.openai": {"auth": {"type": "none"}}}


def servers() -> bytes:
    config = json.loads((PLUGIN / ".mcp.json").read_text())
    for server in config["mcpServers"].values():
        server["extensions"] = NO_SIGN_IN
    return (json.dumps(config, indent=2) + "\n").encode()


def main() -> None:
    out = Path(sys.argv[1] if len(sys.argv) > 1 else "statuswire-openai.zip")
    files = {
        ".codex-plugin/plugin.json": (ROOT / "openai/plugin.json").read_bytes(),
        ".mcp.json": servers(),
        "assets/icon.svg": (ROOT / "assets/icon.svg").read_bytes(),
    }
    for name in ("README.md", "LICENSE"):
        files[name] = (PLUGIN / name).read_bytes()
    for path in sorted(PLUGIN.glob("skills/**/*")):
        if path.is_file():
            files[path.relative_to(PLUGIN).as_posix()] = path.read_bytes()
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for name, data in files.items():
            z.writestr(name, data)
    print(f"{out}: {len(files)} files")


if __name__ == "__main__":
    main()
