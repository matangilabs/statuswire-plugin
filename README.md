# statuswire-plugin

The statuswire plugin for Claude, ChatGPT and Codex. When a build, a deploy or an API call fails, it checks what the services you depend on report on their own public status pages.

The plugin is in [`plugin/`](plugin). Its [README](plugin/README.md) says what is in it and what it sends. The server it connects to is [statuswire-feeds](https://github.com/boffti/statuswire-feeds).

## Try it in Claude Code

```bash
git clone https://github.com/matangilabs/statuswire-plugin
claude --plugin-dir ./statuswire-plugin/plugin
```

## Check a change

```bash
claude plugin validate ./plugin --profile directory --strict
```
