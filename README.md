# Plainprobe agent skills

Agent Skills (`SKILL.md`) for the [Plainprobe Actors on Apify](https://apify.com/plainprobe). They work with Claude Code, Codex, Gemini CLI, Grok Build (formerly Cursor) and any agent that reads Agent Skills.

| Skill | What it does |
|---|---|
| [youtube-transcript](skills/youtube-transcript/SKILL.md) | Transcripts of YouTube videos, playlists, channels or searches as text, timestamped segments and RAG chunks with chapters and deep links, plus metadata |
| [youtube-quote-finder](skills/youtube-quote-finder/SKILL.md) | Finds where something is said in YouTube videos and answers with a quote and a link that opens at that second |
| [youtube-channel-digest](skills/youtube-channel-digest/SKILL.md) | Summarises the recent videos of channels or a playlist, with links to the second, and skips the videos already covered |
| [url-to-markdown](plugins/web/skills/url-to-markdown/SKILL.md) | Reads web pages, online PDF and Office files as clean Markdown, up to 1,000 links per call |
| [docs-site-to-markdown](plugins/web/skills/docs-site-to-markdown/SKILL.md) | Saves a documentation site as a folder of Markdown files, shows the maximum cost first, then refreshes only what changed |

## Install

### Skills only, any agent

```bash
npx skills add Plainprobe/plainprobe-skills --list
npx skills add Plainprobe/plainprobe-skills --skill youtube-transcript
```

Or copy `skills/youtube-transcript` into `~/.claude/skills/` (Claude Code) or your agent's skills folder.

### Claude Code plugins: skills and MCP tool together

In Claude Code:

```
/plugin marketplace add Plainprobe/plainprobe-skills
/plugin install plainprobe-youtube@plainprobe
/plugin install plainprobe-web@plainprobe
```

`plainprobe-youtube` has the three YouTube skills, `plainprobe-web` the two web page skills. Install one or both, then run `/mcp` and sign in with Apify to use the MCP tools.

### Gemini CLI extension: the YouTube skills and the MCP tool

```bash
gemini extensions install https://github.com/Plainprobe/plainprobe-skills
```

Then, in Gemini CLI, run `/mcp auth youtube-transcript` to sign in with Apify.

### Grok Build (formerly Cursor) and other clients that read Agent Plugins

This repository is also an [Agent Plugin](https://agent-plugins.org): `plugin.json`, `mcp.json` and the YouTube `skills/` are at its root.

## Requirements

For the skills, an Apify API token in `APIFY_TOKEN`. The MCP tool uses your Apify sign-in instead. `youtube-quote-finder` also needs the Apify CLI and `jq`, `youtube-channel-digest` and `url-to-markdown` need `curl` and `jq`, and `docs-site-to-markdown` needs Python 3.9 or later.

The skills are free; the Actors they call are paid per result: about $0.002 per transcript, $0.001 per page converted, $0.0001 per link listed from a sitemap. Videos without a transcript and pages that fail are not charged.

## What it sends

Your links and search words go to our Actors on Apify, which read public YouTube captions, public web pages and sitemaps. The skills call `api.apify.com` with your own Apify token; the MCP tool calls `mcp.apify.com`. The skills contact nothing else.

## Also available as MCP

The YouTube and URL to Markdown Actors can be called as tools through the Apify MCP server: see [plainprobe-mcp](https://github.com/Plainprobe/plainprobe-mcp).

## License

MIT
