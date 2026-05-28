from __future__ import annotations

import argparse
import html
import json
import re
import time
from dataclasses import dataclass
from datetime import UTC, datetime
from email.utils import parsedate_to_datetime
from html.parser import HTMLParser
from pathlib import Path
from typing import Any
from urllib.parse import urlparse
from xml.etree import ElementTree

import requests
import yaml

from omni_lab.core.config import ROOT_DIR
from omni_lab.db.repository import get_connection, init_db


CONFIG_PATH = ROOT_DIR / "13_configs" / "news_keywords.yml"
USER_AGENT = "Pavel-OMNI-Lab-NewsScanner/0.1 (+personal research RSS monitor)"
REQUEST_TIMEOUT = 15


@dataclass(frozen=True)
class FeedSource:
    name: str
    url: str
    priority: int
    group: str


@dataclass(frozen=True)
class NewsItem:
    source: FeedSource
    title: str
    url: str
    published_at: str
    summary: str
    body: str
    keywords: list[str]
    importance: int


class ArticleTextParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self._tag_stack: list[str] = []
        self._skip_depth = 0
        self.paragraphs: list[str] = []
        self.meta_description = ""
        self._current_text: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attrs_dict = {k.lower(): v or "" for k, v in attrs}
        tag = tag.lower()
        if tag in {"script", "style", "noscript", "svg", "header", "footer", "nav"}:
            self._skip_depth += 1
        if tag == "meta":
            name = attrs_dict.get("name", "").lower()
            prop = attrs_dict.get("property", "").lower()
            if name == "description" or prop in {"og:description", "twitter:description"}:
                self.meta_description = html.unescape(attrs_dict.get("content", "")).strip()
        self._tag_stack.append(tag)
        if tag == "p":
            self._current_text = []

    def handle_endtag(self, tag: str) -> None:
        tag = tag.lower()
        if tag in {"script", "style", "noscript", "svg", "header", "footer", "nav"} and self._skip_depth:
            self._skip_depth -= 1
        if tag == "p" and self._current_text:
            text = normalize_text(" ".join(self._current_text))
            if len(text) > 60:
                self.paragraphs.append(text)
            self._current_text = []
        if self._tag_stack:
            self._tag_stack.pop()

    def handle_data(self, data: str) -> None:
        if self._skip_depth:
            return
        if self._tag_stack and self._tag_stack[-1] == "p":
            self._current_text.append(data)


def normalize_text(value: str) -> str:
    value = html.unescape(value or "")
    value = re.sub(r"<[^>]+>", " ", value)
    value = re.sub(r"\s+", " ", value)
    return value.strip()


def utc_now_iso() -> str:
    return datetime.now(UTC).replace(microsecond=0).isoformat()


def parse_date(value: str | None) -> str:
    if not value:
        return utc_now_iso()
    try:
        parsed = parsedate_to_datetime(value)
        if parsed.tzinfo is None:
            parsed = parsed.replace(tzinfo=UTC)
        return parsed.astimezone(UTC).replace(microsecond=0).isoformat()
    except (TypeError, ValueError, IndexError, OverflowError):
        return utc_now_iso()


def load_config(path: Path = CONFIG_PATH) -> dict[str, Any]:
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def load_sources(config: dict[str, Any]) -> list[FeedSource]:
    sources: list[FeedSource] = []
    for group, group_sources in config.get("sources", {}).items():
        for source in group_sources or []:
            sources.append(
                FeedSource(
                    name=str(source["name"]),
                    url=str(source["url"]),
                    priority=int(source.get("priority", 1)),
                    group=str(group),
                )
            )
    return sources


def load_keywords(config: dict[str, Any]) -> list[str]:
    keywords: list[str] = []
    for values in config.get("semantic_core", {}).values():
        keywords.extend(str(item) for item in values or [])
    return sorted(set(keywords), key=str.lower)


def load_required_keywords(config: dict[str, Any]) -> set[str]:
    broad_terms = {"US", "U.S.", "United States", "America", "oil", "war", "military", "attack", "attacks"}
    required: set[str] = set()
    for group_name, values in config.get("semantic_core", {}).items():
        if group_name in {"people", "countries_places", "conflict", "markets_energy", "russian"}:
            required.update(str(item) for item in values or [])
    return {item for item in required if item not in broad_terms}


def matched_keywords(text: str, keywords: list[str]) -> list[str]:
    haystack = text.casefold()
    matches = []
    for keyword in keywords:
        needle = keyword.casefold()
        if re.search(rf"(?<!\w){re.escape(needle)}(?!\w)", haystack):
            matches.append(keyword)
    return matches


def is_relevant(matches: list[str], required_keywords: set[str]) -> bool:
    return any(keyword in required_keywords for keyword in matches)


def score_importance(text: str, matches: list[str], config: dict[str, Any], source: FeedSource) -> int:
    importance = min(5, max(1, source.priority - 2))
    folded = text.casefold()
    for score, phrases in config.get("importance_rules", {}).items():
        if any(str(phrase).casefold() in folded for phrase in phrases or []):
            importance = max(importance, int(score))
    if len(matches) >= 6:
        importance = max(importance, 4)
    elif len(matches) >= 3:
        importance = max(importance, 3)
    return min(5, importance)


def fetch_url(url: str) -> str:
    response = requests.get(url, headers={"User-Agent": USER_AGENT}, timeout=REQUEST_TIMEOUT)
    response.raise_for_status()
    response.encoding = response.encoding or "utf-8"
    return response.text


def find_child_text(element: ElementTree.Element, names: tuple[str, ...]) -> str:
    for child in list(element):
        local_name = child.tag.rsplit("}", 1)[-1].lower()
        if local_name in names:
            return normalize_text("".join(child.itertext()))
    return ""


def find_link(element: ElementTree.Element) -> str:
    for child in list(element):
        local_name = child.tag.rsplit("}", 1)[-1].lower()
        if local_name == "link":
            href = child.attrib.get("href")
            if href:
                return href.strip()
            text = normalize_text(child.text or "")
            if text:
                return text
    return ""


def parse_feed(xml_text: str, source: FeedSource) -> list[dict[str, str]]:
    root = ElementTree.fromstring(xml_text)
    entries = []
    for element in root.iter():
        local_name = element.tag.rsplit("}", 1)[-1].lower()
        if local_name not in {"item", "entry"}:
            continue
        title = find_child_text(element, ("title",))
        url = find_link(element)
        summary = find_child_text(element, ("description", "summary", "content", "encoded"))
        published = find_child_text(element, ("pubdate", "published", "updated", "date"))
        if title and url:
            entries.append(
                {
                    "source": source.name,
                    "title": title,
                    "url": url,
                    "summary": summary,
                    "published_at": parse_date(published),
                }
            )
    return entries


def extract_article_text(url: str, fallback: str, max_chars: int) -> str:
    parsed = urlparse(url)
    if parsed.scheme not in {"http", "https"}:
        return fallback[:max_chars]
    try:
        parser = ArticleTextParser()
        parser.feed(fetch_url(url))
        text = "\n\n".join(parser.paragraphs[:12]) or parser.meta_description or fallback
        return normalize_text(text)[:max_chars]
    except requests.RequestException:
        return fallback[:max_chars]


def seen_url(url: str) -> bool:
    with get_connection() as conn:
        row = conn.execute("SELECT 1 FROM news WHERE url = ? LIMIT 1", (url,)).fetchone()
    return row is not None


def save_item(item: NewsItem) -> int | None:
    if seen_url(item.url):
        return None
    with get_connection() as conn:
        cursor = conn.execute(
            """
            INSERT INTO news (source, title, body, keywords, importance, url, observed_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                item.source.name,
                item.title,
                item.body,
                json.dumps(item.keywords, ensure_ascii=False),
                item.importance,
                item.url,
                item.published_at,
            ),
        )
        return int(cursor.lastrowid)


def scan_once(config_path: Path = CONFIG_PATH, fetch_articles: bool = True, max_chars: int = 6000) -> tuple[int, int]:
    init_db()
    config = load_config(config_path)
    sources = load_sources(config)
    keywords = load_keywords(config)
    required_keywords = load_required_keywords(config)
    saved = 0
    checked = 0

    for source in sources:
        try:
            entries = parse_feed(fetch_url(source.url), source)
        except (requests.RequestException, ElementTree.ParseError) as exc:
            print(f"[WARN] {source.name}: {exc}")
            continue
        for entry in entries:
            checked += 1
            text_for_match = " ".join([entry["title"], entry["summary"]])
            matches = matched_keywords(text_for_match, keywords)
            if not matches or not is_relevant(matches, required_keywords):
                continue
            if seen_url(entry["url"]):
                continue
            body = entry["summary"]
            if fetch_articles:
                body = extract_article_text(entry["url"], entry["summary"], max_chars)
            item = NewsItem(
                source=source,
                title=entry["title"],
                url=entry["url"],
                published_at=entry["published_at"],
                summary=entry["summary"],
                body=body,
                keywords=matches,
                importance=score_importance(text_for_match + " " + body, matches, config, source),
            )
            if save_item(item) is not None:
                saved += 1
                safe_title = item.title.encode("utf-8", errors="replace").decode("utf-8")
                print(f"[SAVE] {item.importance}/5 {source.name}: {safe_title}")
    return checked, saved


def main() -> None:
    parser = argparse.ArgumentParser(description="Scan RSS news feeds by geopolitical/energy keywords.")
    parser.add_argument("--config", type=Path, default=CONFIG_PATH)
    parser.add_argument("--once", action="store_true", help="Run one scan and exit.")
    parser.add_argument("--interval", type=int, default=120, help="Seconds between scans in loop mode.")
    parser.add_argument("--no-article-fetch", action="store_true", help="Store RSS summaries only.")
    parser.add_argument("--max-chars", type=int, default=6000, help="Max stored article text characters.")
    args = parser.parse_args()

    while True:
        checked, saved = scan_once(args.config, fetch_articles=not args.no_article_fetch, max_chars=args.max_chars)
        print(f"[DONE] checked={checked} saved={saved} at={utc_now_iso()}")
        if args.once:
            break
        time.sleep(max(30, args.interval))


if __name__ == "__main__":
    main()
