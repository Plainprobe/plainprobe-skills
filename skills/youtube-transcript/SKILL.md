---
name: youtube-transcript
description: Get the transcript of YouTube videos, playlists, channels or searches as clean text, timestamped segments and RAG-ready chunks with chapters and deep links, plus video metadata, through the Plainprobe YouTube Transcript Actor on Apify. Use when the user wants a YouTube transcript, captions or subtitles (SRT/VTT), wants to summarise, quote, search or index YouTube videos, or wants to find where a video mentions something.
---

# YouTube transcript (Plainprobe Actor on Apify)

Calls the Apify Actor [`plainprobe/youtube-transcript-ai`](https://apify.com/plainprobe/youtube-transcript-ai) and returns one record per video.

## Requirements

- To call the API: an Apify API token in the `APIFY_TOKEN` environment variable ([console.apify.com/settings/integrations](https://console.apify.com/settings/integrations)). The MCP tool does not need it. If neither is available, ask the user to set it; never print it.
- Cost: pay per result, about $0.002 per transcript returned. Videos without a transcript, private, removed or blocked videos are not charged. Tell the user before running a large batch (hundreds of videos).

## Run it

One synchronous call returns the dataset items. Save them to a file: a full record repeats the text in `segments` and `chunks`, about 100,000 characters for a 25-minute video.

```bash
curl -s -X POST \
  "https://api.apify.com/v2/acts/plainprobe~youtube-transcript-ai/run-sync-get-dataset-items" \
  -H "Authorization: Bearer $APIFY_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"videos": ["https://www.youtube.com/watch?v=jNQXAC9IVRw"], "includeSegments": false}' > videos.json
```

Then read only what you need (`jq`):

```bash
# One line per video: status, words, title. Look here first.
jq -r '.[] | [.status, .wordCount, .title, .url] | @tsv' videos.json
# Plain text
jq -r '.[] | select(.status == "ok") | .text' videos.json
# Or passages, each with a link that opens at that second, to quote or cite
jq -r '.[] | select(.status == "ok") | .chunks[] | "\(.url)\n\(.text)\n"' videos.json
```

If `jq` fails, the file holds an API error instead of a list: read it with `head -c 500 videos.json`.

Synchronous runs time out after 300 s. For large batches (more than about 200 videos), start a run with `POST /v2/acts/plainprobe~youtube-transcript-ai/runs`, poll `GET /v2/actor-runs/{runId}` until `status` is `SUCCEEDED`, then read `GET /v2/datasets/{defaultDatasetId}/items`.

## Run it through MCP instead

The `plainprobe--youtube-transcript-ai` MCP tool, when connected (it comes with this repository's plugin), does the
same without `APIFY_TOKEN`: pass it the same input, then read the rows with `get-dataset-items`. Set `fields` to
`"status,title,url,text"` (or `"status,title,chunks"`) to avoid loading everything.

## Input

| Field | Use |
|---|---|
| `videos` | Video URLs or IDs (watch, youtu.be, Shorts, live, embed), playlist URLs, channel URLs or `@handles`, search result URLs |
| `searchQueries` | Plain searches; the top results are transcribed |
| `maxVideosPerSource` | Max videos per playlist, channel or search (default 20, channels newest first) |
| `publishedAfter` | Only videos published since a date (`2026-12-01`) or an age (`7 days`) |
| `preferredLanguages` | Language codes in order of preference. Left out = English first, then another available language; `[]` = the spoken language |
| `translateTo` | Translate with YouTube's Auto-translate (`"en"`, `"es"`...) |
| `startTime` / `endTime` | Keep only part of the video (`"1:30"`, `"90"`, `"1m30s"`) |
| `searchTerms` | Words or phrases to find; output lists each mention with a link to that second |
| `includeChunks` / `chunkMaxChars` | RAG chunks (default on, 1500 chars) |
| `includeSegments` | Timestamped caption lines (default on) |
| `includeMarkdown`, `includeSrt`, `includeVtt` | Extra formats (default off) |

Examples:

```json
{"videos": ["https://www.youtube.com/@3blue1brown"], "maxVideosPerSource": 5, "includeSegments": false}
{"videos": ["https://www.youtube.com/watch?v=VIDEO_ID"], "searchTerms": ["pricing", "open source"]}
{"searchQueries": ["vector database tutorial"], "maxVideosPerSource": 3, "preferredLanguages": ["en"]}
{"videos": ["https://www.youtube.com/watch?v=VIDEO_ID"], "includeSrt": true}
```

## Output (one record per video)

- `status`: `ok` or a reason (`no_captions`, `private`, `unavailable`, `age_restricted`, `members_only`, `geo_restricted`, `language_unavailable`, `blocked`, `invalid_input`); `error` has `code` and `message`. Only `ok` is charged.
- `videoId`, `title`, `channelName`, `publishDate`, `durationSeconds`, `language`, `captionType` (`manual` or `auto`), `wordCount`.
- `text`: the full transcript as plain text.
- `segments`: `[{start, dur, text}]`.
- `chunks`: `[{index, start, end, chapter, text, charCount, url}]`; `url` opens the video at that second, use it to cite.
- `chapters`, `availableLanguages`, `viewCount`; `matches` and `matchCount` when `searchTerms` is set; the extra formats when requested.

## How to answer

- Check `status` first. For anything other than `ok`, tell the user why there is no transcript; do not invent content.
- When quoting or summarising, cite the `url` of the chunk or match the statement comes from.
- For long videos, work from `chunks` instead of loading the whole `text` at once.
