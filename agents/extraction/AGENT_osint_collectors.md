---
id: osint_collectors
name: OSINTCollectors
version: 2.0.0
type: agent
layer: extraction
category: ingestion
status: active
capability_tags:
  - osint_collection
  - rss_ingestion
  - social_media_collection
  - multi_platform_scraping
  - twitter_graphql_collection
  - instagram_osint
dependencies: []
collaborators:
  - data_ingest_engine
  - feed_scheduler
  - ingest_router
  - behavioral_profiler_agent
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
| `TwitterGraphQLCollector` | Twitter/X GraphQL (twscrape) | `core/osint_sensor_grid/twitter_graphql_collector.py` | 120s (2 min) |
| `TelegramCollector` | Telegram channels | `core/osint_sensor_grid/telegram_collector.py` | 300s (5 min) |
| `RedditCollector` | Reddit RSS/API | `core/osint_sensor_grid/reddit_collector.py` | 600s (10 min) |
| `YouTubeTranscriptCollector` | YouTube transcripts | `core/osint_sensor_grid/youtube_transcript_collector.py` | 1800s (30 min) |
| `InstagramCollector` | Instagram (Osintgram) | `core/osint_sensor_grid/instagram_collector.py` | 600s (10 min) |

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

## TWITTER GRAPHQL COLLECTOR (v2.0)

### Overview
Modern Twitter/X data collection via GraphQL API using twscrape library.
Replaces/supplements the legacy v2 API collector with account pool rotation
and full-fidelity tweet data including quote tweets, polls, and spaces.

### Process
- Maintains a pool of authenticated accounts for request rotation.
- Uses Twitter's internal GraphQL endpoints (same as web client).
- Supports: search, user tweets, user profile, followers, following, list timelines.
- Extracts full tweet objects including media, polls, quote chains, and engagement counts.
- Deduplicates by tweet ID across collection cycles.
- Emits `SensorItem(source_type="twitter_graphql")`.

### Collection Modes
| Mode | Endpoint | Description |
|------|----------|-------------|
| `search` | `SearchTimeline` | Keyword/hashtag search with time range |
| `user_tweets` | `UserTweets` | All tweets from a specific user |
| `user_profile` | `UserByScreenName` | Full profile data (bio, metrics, joined date) |
| `followers` | `Followers` | Follower list for a user |
| `following` | `Following` | Following list for a user |
| `list_timeline` | `ListLatestTweetsTimeline` | Tweets from a Twitter list |

### Account Pool Management
- Multiple accounts rotated per-request to distribute rate limits.
- Account health tracked: failed logins auto-disabled, cooldown on rate-limited accounts.
- Pool rebalancing: least-recently-used account selected per request.

### Dependencies
- `twscrape` (required) — async Twitter GraphQL client
- `httpx` (required) — HTTP transport
- Account credentials stored in encrypted pool file or env vars.

### Configuration
```python
class TwitterGraphQLConfig:
    accounts_pool_path: str  # Path to encrypted account pool
    search_terms: List[str]  # Keywords/hashtags to monitor
    target_users: List[str]  # Screen names to collect
    max_results_per_query: int = 100
    poll_interval_seconds: int = 120
    enabled: bool = True
```

---

## INSTAGRAM COLLECTOR (v2.0)

### Overview
Instagram OSINT collection sourced from Osintgram methodology.
Collects publicly accessible Instagram data: posts, stories (if public),
followers/following lists, location tags, tagged users, and hashtags.

### Process
- Authenticates via Instagram session (cookie-based).
- Targets configured public account usernames.
- Extracts: posts (image/video URLs, captions, timestamps, engagement), profile metadata,
  tagged users, location data, hashtag usage, follower/following samples.
- Deduplicates by post shortcode.
- Emits `SensorItem(source_type="instagram")`.

### Collection Modes
| Mode | Description |
|------|-------------|
| `profile` | Account metadata: bio, follower/following counts, external URL, verification |
| `posts` | Recent posts: media URLs, captions, likes, comments count, timestamp |
| `tagged` | Posts where target is tagged by other users |
| `locations` | Location tags from target's posts — geospatial intelligence |
| `hashtags` | Hashtags used by target — topic/interest mapping |
| `followers_sample` | Sample of follower usernames (limited by rate) |
| `following_sample` | Sample of following usernames (limited by rate) |

### Privacy & Ethics Constraints
- **Only public accounts** — private accounts return empty result with `"reason": "private_account"`
- **No DM access** — never accesses private messages
- **No password brute-forcing** — only session-cookie auth
- **Rate limiting** — max 1 request per 3 seconds to avoid account flagging
- **No automated following/liking** — read-only collection

### Dependencies
- `instaloader` or custom Instagram API client (required)
- `INSTAGRAM_SESSION_ID` env var (session cookie)

### Configuration
```python
class InstagramConfig:
    target_usernames: List[str]
    collection_modes: List[str] = ["profile", "posts"]
    max_posts: int = 50
    poll_interval_seconds: int = 600
    enabled: bool = True
```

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
- **Twitter (v2)**: `core/osint_sensor_grid/twitter_collector.py` — `TwitterCollector`
- **Twitter (GraphQL)**: `core/osint_sensor_grid/twitter_graphql_collector.py` — `TwitterGraphQLCollector`, `TwitterGraphQLConfig`
- **Telegram**: `core/osint_sensor_grid/telegram_collector.py` — `TelegramCollector`
- **Reddit**: `core/osint_sensor_grid/reddit_collector.py` — `RedditCollector`
- **YouTube**: `core/osint_sensor_grid/youtube_transcript_collector.py` — `YouTubeTranscriptCollector`
- **Instagram**: `core/osint_sensor_grid/instagram_collector.py` — `InstagramCollector`, `InstagramConfig`
- **Driven by**: `FeedScheduler` (calls `collect_all()` at configured intervals)
