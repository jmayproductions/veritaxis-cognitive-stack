"""
Twitter / X Publisher
=====================

Posts tweet threads to X using the Twitter API v2 (tweepy >= 4.x).

Required env vars:
  TWITTER_API_KEY
  TWITTER_API_SECRET
  TWITTER_ACCESS_TOKEN
  TWITTER_ACCESS_SECRET
  (optional) TWITTER_BEARER_TOKEN

Usage (sync, safe in run_in_executor):
    pub = TwitterPublisher()
    result = pub.post_thread(["1/5 ...", "2/5 ...", ...], source_url="https://...")

All methods return a PublishResult dataclass and never raise — errors are
captured in PublishResult.error.
"""

from __future__ import annotations

import logging
import os
import time
from dataclasses import dataclass, field
from typing import List, Optional

logger = logging.getLogger("veritaxis.delivery.twitter")

# ---------------------------------------------------------------------------
# Credentials (read once at import time)
# ---------------------------------------------------------------------------

TWITTER_API_KEY: str = os.getenv("TWITTER_API_KEY", "")
TWITTER_API_SECRET: str = os.getenv("TWITTER_API_SECRET", "")
TWITTER_ACCESS_TOKEN: str = os.getenv("TWITTER_ACCESS_TOKEN", "")
TWITTER_ACCESS_SECRET: str = os.getenv("TWITTER_ACCESS_SECRET", "")
TWITTER_BEARER_TOKEN: str = os.getenv("TWITTER_BEARER_TOKEN", "")

_TWEEPY_AVAILABLE = False
_tweepy_client = None

try:
    import tweepy  # type: ignore
    if all([TWITTER_API_KEY, TWITTER_API_SECRET, TWITTER_ACCESS_TOKEN, TWITTER_ACCESS_SECRET]):
        _tweepy_client = tweepy.Client(
            consumer_key=TWITTER_API_KEY,
            consumer_secret=TWITTER_API_SECRET,
            access_token=TWITTER_ACCESS_TOKEN,
            access_token_secret=TWITTER_ACCESS_SECRET,
            bearer_token=TWITTER_BEARER_TOKEN or None,
            wait_on_rate_limit=True,
        )
        _TWEEPY_AVAILABLE = True
        logger.info("[TwitterPublisher] tweepy client ready")
    else:
        logger.warning(
            "[TwitterPublisher] Twitter credentials incomplete — publishing disabled. "
            "Set TWITTER_API_KEY, TWITTER_API_SECRET, TWITTER_ACCESS_TOKEN, TWITTER_ACCESS_SECRET."
        )
except ImportError:
    logger.warning("[TwitterPublisher] tweepy not installed — Twitter publishing disabled")


# ---------------------------------------------------------------------------
# Result type
# ---------------------------------------------------------------------------


@dataclass
class PublishResult:
    success: bool
    platform: str = "twitter"
    tweet_ids: List[str] = field(default_factory=list)
    thread_url: Optional[str] = None
    error: Optional[str] = None
    dry_run: bool = False


# ---------------------------------------------------------------------------
# Publisher
# ---------------------------------------------------------------------------

# Maximum characters X allows per tweet
_TWEET_MAX = 280
# Seconds to wait between consecutive tweets in a thread (avoid rate limit bursts)
_INTER_TWEET_DELAY = 0.5


class TwitterPublisher:
    """
    Posts tweet threads to Twitter/X via API v2.

    Dry-run mode (dry_run=True) logs the thread without making any API calls.
    Useful during development or when credentials are absent.
    """

    def __init__(self, dry_run: bool = False):
        self.dry_run = dry_run or not _TWEEPY_AVAILABLE
        if self.dry_run:
            logger.info("[TwitterPublisher] running in DRY-RUN mode (no tweets will be posted)")

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def post_thread(
        self,
        tweets: List[str],
        source_url: Optional[str] = None,
    ) -> PublishResult:
        """
        Post a list of tweet strings as a reply-chain thread.

        Args:
            tweets: List of tweet text strings (already numbered, under 280 chars).
            source_url: Optional article URL appended (with line break) to the first tweet.

        Returns:
            PublishResult with success flag and posted tweet IDs.
        """
        if not tweets:
            return PublishResult(success=False, error="Empty tweet list provided")

        # Validate + trim lengths
        trimmed = [self._trim(t, _TWEET_MAX) for t in tweets]

        # Optionally append source URL to first tweet if it fits
        if source_url:
            candidate = f"{trimmed[0]}\n{source_url}"
            if len(candidate) <= _TWEET_MAX:
                trimmed[0] = candidate

        if self.dry_run:
            return self._dry_run_thread(trimmed)

        return self._post_real_thread(trimmed)

    # ------------------------------------------------------------------
    # Internal
    # ------------------------------------------------------------------

    def _post_real_thread(self, tweets: List[str]) -> PublishResult:
        assert _tweepy_client is not None

        posted_ids: List[str] = []
        reply_to: Optional[str] = None

        for tweet_text in tweets:
            try:
                kwargs = {"text": tweet_text}
                if reply_to:
                    kwargs["in_reply_to_tweet_id"] = reply_to

                resp = _tweepy_client.create_tweet(**kwargs)
                tweet_id = str(resp.data["id"])
                posted_ids.append(tweet_id)
                reply_to = tweet_id
                logger.info("[TwitterPublisher] posted tweet id=%s", tweet_id)
                time.sleep(_INTER_TWEET_DELAY)

            except Exception as exc:
                error_msg = str(exc)
                logger.error("[TwitterPublisher] failed on tweet %d: %s", len(posted_ids) + 1, exc)
                # Return partial success if some tweets posted
                thread_url = self._thread_url(posted_ids) if posted_ids else None
                return PublishResult(
                    success=False,
                    tweet_ids=posted_ids,
                    thread_url=thread_url,
                    error=error_msg,
                )

        thread_url = self._thread_url(posted_ids)
        logger.info("[TwitterPublisher] thread posted — root id=%s url=%s", posted_ids[0], thread_url)
        return PublishResult(
            success=True,
            tweet_ids=posted_ids,
            thread_url=thread_url,
        )

    def _dry_run_thread(self, tweets: List[str]) -> PublishResult:
        dry_ids = [f"dry_{i}" for i in range(len(tweets))]
        for i, t in enumerate(tweets):
            logger.info("[TwitterPublisher][DRY-RUN] tweet %d/%d: %s", i + 1, len(tweets), t)
        return PublishResult(
            success=True,
            tweet_ids=dry_ids,
            thread_url=None,
            dry_run=True,
        )

    @staticmethod
    def _trim(text: str, max_len: int) -> str:
        if len(text) <= max_len:
            return text
        return text[: max_len - 1] + "…"

    @staticmethod
    def _thread_url(tweet_ids: List[str]) -> Optional[str]:
        if not tweet_ids:
            return None
        return f"https://twitter.com/i/web/status/{tweet_ids[0]}"
