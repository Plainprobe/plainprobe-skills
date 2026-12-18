# Plainprobe agent skills

Agent Skills (`SKILL.md`) for the [Plainprobe Actors on Apify](https://apify.com/plainprobe). They work with Claude Code, Codex, Cursor and any agent that reads Agent Skills.

| Skill | What it does |
|---|---|
| [youtube-transcript](skills/youtube-transcript/SKILL.md) | Transcripts of YouTube videos, playlists, channels or searches as text, timestamped segments and RAG chunks with chapters and deep links, plus metadata |

## Install

```bash
npx skills add Plainprobe/plainprobe-skills --skill youtube-transcript
```

Or copy `skills/youtube-transcript` into `~/.claude/skills/` (Claude Code) or your agent's skills folder.

## Requirements

An Apify API token in `APIFY_TOKEN`. The Actor is pay per result (about $0.002 per transcript); videos without a transcript are not charged.

## Also available as MCP

All Plainprobe Actors can be called as tools through the Apify MCP server: see [plainprobe-mcp](https://github.com/Plainprobe/plainprobe-mcp).

## License

MIT
