# Plainprobe agent skills

Agent Skills (`SKILL.md`) for the [Plainprobe Actors on Apify](https://apify.com/plainprobe). They work with Claude Code, Codex, Cursor and any agent that reads Agent Skills.

| Skill | What it does |
|---|---|
| [youtube-transcript](skills/youtube-transcript/SKILL.md) | Transcripts of YouTube videos, playlists, channels or searches as text, timestamped segments and RAG chunks with chapters and deep links, plus metadata |
| [youtube-quote-finder](skills/youtube-quote-finder/SKILL.md) | Finds where something is said in YouTube videos and answers with a quote and a link that opens at that second |

## Install

### Skills only, any agent

```bash
npx skills add Plainprobe/plainprobe-skills --skill youtube-transcript
npx skills add Plainprobe/plainprobe-skills --skill youtube-quote-finder
```

Or copy `skills/youtube-transcript` into `~/.claude/skills/` (Claude Code) or your agent's skills folder.

### Claude Code plugin: both skills and the MCP tool

In Claude Code:

```
/plugin marketplace add Plainprobe/plainprobe-skills
/plugin install plainprobe-youtube@plainprobe
```

Then run `/mcp` and sign in with Apify to use the MCP tool.

### Gemini CLI extension: both skills and the MCP tool

```bash
gemini extensions install https://github.com/Plainprobe/plainprobe-skills
```

Then, in Gemini CLI, run `/mcp auth youtube-transcript` to sign in with Apify.

### Cursor and other clients that read Agent Plugins

This repository is also an [Agent Plugin](https://agent-plugins.org): `plugin.json`, `mcp.json` and `skills/` are at its root.

## Requirements

For the skills, an Apify API token in `APIFY_TOKEN`. The MCP tool uses your Apify sign-in instead. `youtube-quote-finder` also needs the Apify CLI and `jq`. The Actor is pay per result (about $0.002 per transcript); videos without a transcript are not charged.

## What it sends

Your video links and search words go to our Actor on Apify, which reads public YouTube captions. The skills call `api.apify.com` with your own Apify token; the MCP tool calls `mcp.apify.com`. Nothing else is contacted.

## Also available as MCP

The YouTube and URL to Markdown Actors can be called as tools through the Apify MCP server: see [plainprobe-mcp](https://github.com/Plainprobe/plainprobe-mcp).

## License

MIT
