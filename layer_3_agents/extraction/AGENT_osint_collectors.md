---
id: osint_collectors
name: OSINTCollectors
version: 1.0.0
type: agent
layer: extraction
category: ingestion
status: active
capability_tags:
  - osint_collection
  - rss_ingestion
  - social_media_collection
  - multi_platform_scraping
dependencies: []
collaborators:
  - data_ingest_engine
  - feed_scheduler
  - ingest_router
invocation:
  trigger: event_driven
  layer_position: null
  parallel: true
  priority: normal
---

# AGENT: OSINT Collectors

## PURPOSE
Five independent OSINT source adapters that poll external data sources and emit normalised `SensorItem` batches. All collectors share the same `SensorItem` dataclass output and `collect_all() → List[SensorItem]` interface. Each handles source-specific authentication, parsing, and deduplication internally.

## COLLECTORS

| Class | Source | File | Default Interval |
|-------|--------|------|-----------------|
| `RSSCollector` | RSS/Atom feeds | `core/osint_sensor_grid/rss_collector.py` | 300s (5 min) |
| `TwitterCollector` | Twitter/X API | `core/osint_sensor_grid/twitter_collector.py` | 120s (2 min) |
| `TelegramCollector` | Telegram channels | `core/osint_sensor_grid/telegram_collector.py` | 300s (5 min) |
| `RedditCollector` | Reddit RSS/API | `core/osint_sensor_grid/reddit_collector.py` | 600s (10 min) |
| `YouTubeTranscriptCollector` | YouTube transcripts | `core/osint_sensor_grid/youtube_transcript_collector.py` | 1800s (30 min) |

---

## SHARED OUTPUT: SensorItem

```python
@dataclass
class SensorItem:
    item_id: str          # SHA-256 hash of (feed_url, entry_link, content)[:24]
    source_name: str      # Feed/collector name
    source_type: str      # "rss" | "twitter" | "telegram" | "reddit" | "youtube"
    title: str
    content: str
    url: str
    published_at: Optional[datetime]
    collected_at: datetime   # UTC
    language: str
    category: str
    raw_metadata: Dict[str, Any]
```

---

## RSS COLLECTOR

### Input
```python
feeds: List[RSSFeedConfig]
# Each: url, name, category, language, poll_interval_seconds, enabled
```

### Process
1. `collect_all()` → iterate all enabled feeds.
2. For each feed: `httpx.AsyncClient.get(feed.url, timeout=30)`.
3. Parse via `feedparser.parse(response.text)`.
4. For each entry:
   - Extract content: `entry.content[0].value` → `entry.summary` → `entry.description`.
   - Compute `item_id = SHA-256(feed_url | entry.link | content)[:24]`.
   - Skip if `item_id ∈ _seen_hashes` (in-memory dedup).
   - Emit `SensorItem(source_type="rss")`.

### Dependencies
- `feedparser` (required)
- `httpx` (required)

### RSSFeedConfig fields
```
url, name, category, language, poll_interval_seconds (default 300), enabled (default True)
```

---

## TWITTER COLLECTOR

### Process
- Targets configured search terms or account handles.
- Authenticates via Twitter API v2 (Bearer Token).
- Deduplicates by tweet ID.
- Emits `SensorItem(source_type="twitter")`.

### Dependencies
- `tweepy` or `httpx` for API calls.
- `TWITTER_BEARER_TOKEN` env var.

---

## TELEGRAM COLLECTOR

### Process
- Polls configured public channel usernames.
- Reads recent messages via Telegram Bot API or `telethon`.
- Deduplicates by message_id.
- Emits `SensorItem(source_type="telegram")`.

### Dependencies
- `telethon` or `telegram` library.
- `TELEGRAM_API_ID`, `TELEGRAM_API_HASH` env vars.

---

## REDDIT COLLECTOR

### Process
- Polls configured subreddits and search terms.
- Uses Reddit RSS feeds or PRAW API.
- Deduplicates by post ID.
- Emits `SensorItem(source_type="reddit")`.

### Dependencies
- `praw` or RSS via `feedparser`.
- `REDDIT_CLIENT_ID`, `REDDIT_CLIENT_SECRET` env vars (if using API).

---

## YOUTUBE TRANSCRIPT COLLECTOR

### Process
- Given a list of channel IDs or video URLs.
- Fetches video metadata + transcript via `youtube-transcript-api`.
- Content = full transcript text.
- Emits `SensorItem(source_type="youtube")`.

### Dependencies
- `youtube-transcript-api`.
- `YOUTUBE_API_KEY` env var (for channel listing).

---

## SHARED INTERFACE

All collectors implement:
```python
async def collect_all() -> List[SensorItem]:
    """Poll source, deduplicate, return new items since last call."""
```

---

## EDGE CASES
- **feedparser/httpx not installed (RSS)**: Logs error, returns `[]`.
- **API rate limit hit**: HTTP 429 → log error, return `[]` this cycle. Next cycle retries.
- **Feed URL unreachable**: httpx error caught per-feed. Other feeds unaffected.
- **Duplicate items**: SHA-256 hash dedup via `_seen_hashes` set (in-memory, per session).
- **Empty feed**: Returns `[]`. Not an error.
- **No enabled feeds configured**: Returns `[]`.

## FAIL-SAFES
- **Dependency guards**: Each collector checks for its library at import time. Missing library → disabled, not crashed.
- **Per-feed isolation (RSS)**: One feed failure does not abort other feeds in the same sweep.
- **In-memory dedup**: `_seen_hashes` persists within a process session to avoid re-emitting seen items without external state.
- **Async-safe**: All `collect_all()` methods are `async def` — safe to `await` from async schedulers.
- **No LLM, no NLP**: Collectors are pure I/O adapters. Zero analytical logic.

## SOURCE LOGIC
- **RSS**: `core/osint_sensor_grid/rss_collector.py` — `RSSCollector`, `RSSFeedConfig`, `SensorItem`
- **Twitter**: `core/osint_sensor_grid/twitter_collector.py` — `TwitterCollector`
- **Telegram**: `core/osint_sensor_grid/telegram_collector.py` — `TelegramCollector`
- **Reddit**: `core/osint_sensor_grid/reddit_collector.py` — `RedditCollector`
- **YouTube**: `core/osint_sensor_grid/youtube_transcript_collector.py` — `YouTubeTranscriptCollector`
- **Driven by**: `FeedScheduler` (calls `collect_all()` at configured intervals)
