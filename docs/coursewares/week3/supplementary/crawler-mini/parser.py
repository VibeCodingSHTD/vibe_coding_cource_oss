"""
AI 行业信息爬虫 —— 模块化 Parser

采用多源并行 + cache fallback 架构。
- BaseParser: 抽象基类，定义 fetch / parse / normalize 通用接口
- XiaohongshuParser: 小红书 AI 话题爬取（模拟端点，教学用）
- RSSParser: 公开 AI 媒体 RSS 抓取
- ParserManager: 调度管理器，负责并行执行 + 结果汇总 + cache 管理
"""

from __future__ import annotations

import hashlib
import json
import os
import sys
import time
from abc import ABC, abstractmethod
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional

from urllib.parse import urlparse

import requests

try:
    import feedparser
except ImportError:
    feedparser = None  # type: ignore
    print("Warning: feedparser not installed. RSS parser will be unavailable. "
          "Install it with: pip install feedparser")


# ---------------------------------------------------------------------------
# 数据结构
# ---------------------------------------------------------------------------

@dataclass
class Article:
    """标准化后的文章/内容条目。所有 Parser 子类的输出统一为此格式。"""

    title: str
    url: str
    summary: str = ""
    source_name: str = ""
    published_at: Optional[str] = None  # ISO 8601 格式
    raw_domain: str = ""  # 从 URL 提取的域名，供 domain_validation 使用
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return {
            "title": self.title,
            "url": self.url,
            "summary": self.summary,
            "source_name": self.source_name,
            "published_at": self.published_at,
            "raw_domain": self.raw_domain,
        }


# ---------------------------------------------------------------------------
# Cache 工具
# ---------------------------------------------------------------------------

class CacheManager:
    """本地文件缓存管理器。

    用途：请求失败时提供 cache fallback，避免下游流程中断。
    每个信源独立缓存文件，以 JSON 格式存储最近一次成功抓取的结果。
    缓存有效期由 sources.json 中的 cache_ttl_hours 控制。
    """

    def __init__(self, cache_dir: str = "./cache"):
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(parents=True, exist_ok=True)

    def _key(self, source_name: str) -> str:
        """生成缓存 key：source_name 的 MD5，避免文件名含特殊字符。"""
        h = hashlib.md5(source_name.encode("utf-8")).hexdigest()[:16]
        return h

    def _path(self, source_name: str) -> Path:
        return self.cache_dir / f"{self._key(source_name)}.json"

    def get(self, source_name: str, ttl_hours: float = 24) -> Optional[list[dict]]:
        """读取缓存。返回 None 表示缓存不存在或已过期。"""
        p = self._path(source_name)
        if not p.exists():
            return None
        # 检查是否过期
        mtime = p.stat().st_mtime
        age_hours = (time.time() - mtime) / 3600
        if age_hours > ttl_hours:
            return None
        try:
            with open(p) as f:
                return json.load(f)
        except (json.JSONDecodeError, OSError):
            return None

    def set(self, source_name: str, articles: list[dict]) -> None:
        """写入缓存。"""
        with open(self._path(source_name), "w", encoding="utf-8") as f:
            json.dump(articles, f, ensure_ascii=False, indent=2)


# ---------------------------------------------------------------------------
# 抽象基类
# ---------------------------------------------------------------------------

class BaseParser(ABC):
    """所有信源 Parser 的抽象基类。

    子类必须实现 _do_fetch() 和 _do_parse()。
    fetch() 是公共入口，内置 cache fallback 逻辑。
    子类无需关心缓存——只需关心如何获取和解析原始数据。
    """

    def __init__(
        self,
        source_config: dict[str, Any],
        cache_manager: CacheManager,
        global_config: dict[str, Any],
    ):
        """
        Args:
            source_config: sources.json 中单个信源的配置
            cache_manager: 共享的 CacheManager 实例
            global_config: sources.json 中的 global 配置
        """
        self.source_config = source_config
        self.cache = cache_manager
        self.global_cfg = global_config
        self.timeout = global_config.get("request_timeout_sec", 30)
        self.cache_ttl = global_config.get("cache_ttl_hours", 24)
        self.user_agent = global_config.get(
            "user_agent", "AI-Industry-Crawler/1.0"
        )
        self._session: Optional[requests.Session] = None

    @property
    def name(self) -> str:
        return self.source_config.get("name", "Unknown")

    @property
    def session(self) -> requests.Session:
        """延迟创建 requests Session（复用连接）。"""
        if self._session is None:
            self._session = requests.Session()
            self._session.headers["User-Agent"] = self.user_agent
        return self._session

    # ---- 公共入口 -----------------------------------------------------------

    def fetch(self, use_cache_fallback: bool = True) -> list[Article]:
        """公共抓取入口。

        流程：
        1. 调用子类的 _do_fetch() 获取原始数据
        2. 如果请求失败，尝试 cache fallback
        3. 请求成功则调用子类 _do_parse() 解析
        4. 将解析结果写入缓存
        """
        source_name = self.name
        try:
            raw_data = self._do_fetch()
        except Exception as exc:
            if not use_cache_fallback:
                raise
            # Cache fallback：请求失败时使用本地缓存
            print(f"[{source_name}] 请求失败 ({exc})，尝试 cache fallback ...")
            cached = self.cache.get(source_name, ttl_hours=self.cache_ttl)
            if cached is not None:
                print(f"[{source_name}] 已从缓存加载 {len(cached)} 条记录")
                return [Article(**item) for item in cached]
            print(f"[{source_name}] 无可用缓存，跳过")
            return []

        # 请求成功，解析 → 标准化 → 写缓存
        articles = self._do_parse(raw_data)
        normalized = [self._normalize(a) for a in articles]
        self.cache.set(source_name, [a.to_dict() for a in normalized])
        return normalized

    # ---- 子类必须实现 ------------------------------------------------------

    @abstractmethod
    def _do_fetch(self) -> Any:
        """执行实际 HTTP 请求，返回信源特有的原始数据。

        不同信源返回不同类型：
        - RSS：feedparser 解析后的 dict
        - 小红书：API 响应的 JSON
        - 普通网页：HTML 字符串
        """
        ...

    @abstractmethod
    def _do_parse(self, raw_data: Any) -> list[Article]:
        """将 _do_fetch 返回的原始数据解析为 Article 列表。"""
        ...

    # ---- 公共工具方法 ------------------------------------------------------

    def _normalize(self, article: Article) -> Article:
        """标准化处理：提取域名、补充来源名、截断过长文本。"""
        if not article.raw_domain and article.url:
            article.raw_domain = self._extract_domain(article.url)
        if not article.source_name:
            article.source_name = self.name
        # 摘要截断，避免下游分析处理过长文本
        if len(article.summary) > 500:
            article.summary = article.summary[:497] + "..."
        return article

    @staticmethod
    def _extract_domain(url: str) -> str:
        """从 URL 中提取域名（不含 www 前缀和路径）。

        >>> BaseParser._extract_domain("https://www.example.com/path?a=1")
        'example.com'
        """
        parsed = urlparse(url)
        hostname = parsed.hostname or ""
        # 去掉 www. 前缀
        if hostname.startswith("www."):
            hostname = hostname[4:]
        return hostname

    def _http_get(self, url: str, **kwargs) -> requests.Response:
        """统一 HTTP GET 请求封装，自动带超时和 UA。

        子类可调用此方法发起请求，无需重复设置 header。
        """
        kwargs.setdefault("timeout", self.timeout)
        # 信源间隔控制：避免同一域名请求过快
        interval = self.source_config.get("request_interval_sec", 0)
        if interval > 0:
            time.sleep(interval)
        return self.session.get(url, **kwargs)


# ---------------------------------------------------------------------------
# 信源 Parser 子类
# ---------------------------------------------------------------------------

class XiaohongshuParser(BaseParser):
    """小红书 AI 话题爬取。

    实际生产中通过 browser-use 登录后调用小红书 API。
    教学环境使用模拟端点，返回预置的 AI 话题内容。
    """

    def __init__(
        self,
        source_config: dict[str, Any],
        cache_manager: CacheManager,
        global_config: dict[str, Any],
        mock_dir: str = "./mock_data",
    ):
        super().__init__(source_config, cache_manager, global_config)
        self.mock_dir = Path(mock_dir)
        self.max_items = source_config.get("max_items", 20)
        self.topics = source_config.get("topics", [])

    def _do_fetch(self) -> dict[str, Any]:
        """尝试请求小红书 API，失败则使用模拟数据。

        教学环境下的容错设计：无接口/Token 时自动降级到模拟数据，
        确保课堂演示不受外部依赖影响。
        """
        api_url = self.source_config.get("api_endpoint", "")
        mock_path = self.mock_dir / "xiaohongshu_ai.json"

        # 尝试真实请求
        try:
            resp = self._http_get(
                api_url,
                params={"topic": ",".join(self.topics), "num": self.max_items},
            )
            resp.raise_for_status()
            return resp.json()
        except Exception:
            # 降级到模拟数据
            if mock_path.exists():
                with open(mock_path, encoding="utf-8") as f:
                    return json.load(f)
            # 连模拟数据都没有，返回内置样例
            return self._builtin_mock()

    def _do_parse(self, raw_data: dict[str, Any]) -> list[Article]:
        """解析小红书 API 响应或模拟数据。"""
        items = raw_data.get("data", {}).get("items", [])
        articles: list[Article] = []
        for item in items[: self.max_items]:
            note = item.get("note_card", item)
            article = Article(
                title=note.get("display_title", ""),
                url=f"https://www.xiaohongshu.com/explore/{note.get('note_id', '')}",
                summary=note.get("desc", "")[:500],
                source_name=self.name,
                published_at=datetime.now(timezone.utc).isoformat(),
                metadata={"likes": note.get("likes", 0), "type": "xiaohongshu"},
            )
            articles.append(article)
        return articles

    def _builtin_mock(self) -> dict[str, Any]:
        """内置模拟数据：保证在任何环境下都能跑通。"""
        return {
            "data": {
                "items": [
                    {
                        "note_card": {
                            "display_title": "2025年最值得关注的10个AI开源项目",
                            "note_id": "mock_001",
                            "desc": "整理了今年 GitHub 上 Star 增长最快的 AI 开源项目，包括 LangChain、Ollama、vLLM 等",
                            "likes": 3200,
                        }
                    },
                    {
                        "note_card": {
                            "display_title": "DeepSeek v4 实测体验：代码能力超越 GPT-5",
                            "note_id": "mock_002",
                            "desc": "用 DeepSeek v4 写了一周代码，对比 GPT-5 的感受",
                            "likes": 5800,
                        }
                    },
                    {
                        "note_card": {
                            "display_title": "AI Agent 入门到实战：一周学习路线",
                            "note_id": "mock_003",
                            "desc": "从 LangChain 到 AutoGPT，分享我的 AI Agent 学习路线",
                            "likes": 2100,
                        }
                    },
                ]
            }
        }


class RSSParser(BaseParser):
    """公开 AI 媒体 RSS 抓取。

    使用 feedparser 库解析 RSS/Atom feed。
    支持按分类过滤（如果信源配置了 category_filter）。
    """

    def _do_fetch(self) -> dict[str, Any]:
        """请求 RSS feed URL，返回 feedparser 解析结果。

        feedparser 为可选依赖，需 pip install feedparser。
        返回 feedparser.parse() 的结果（dict-like 对象）。
        """
        feed_url = self.source_config["feed_url"]
        return feedparser.parse(feed_url)

    def _do_parse(self, raw_data: dict[str, Any]) -> list[Article]:
        """将 feedparser 解析结果转为 Article 列表。

        Args:
            raw_data: feedparser.parse() 的返回值
        """
        category_filter = set(
            f.lower()
            for f in self.source_config.get("category_filter", [])
        )
        max_items = self.source_config.get("max_items", 15)

        articles: list[Article] = []
        entries = raw_data.get("entries", [])
        for entry in entries:
            if len(articles) >= max_items:
                break

            # 分类过滤（如果配置了则只保留匹配的文章）
            if category_filter:
                tags = [
                    t.get("term", "").lower()
                    for t in entry.get("tags", [])
                ]
                if not any(f in tag for tag in tags for f in category_filter):
                    continue

            article = Article(
                title=entry.get("title", ""),
                url=entry.get("link", ""),
                summary=entry.get("summary", entry.get("description", "")),
                source_name=self.name,
                published_at=entry.get("published", entry.get("updated", "")),
                metadata={
                    "author": entry.get("author", ""),
                    "type": "rss",
                },
            )
            articles.append(article)
        return articles


# ---------------------------------------------------------------------------
# 调度管理器
# ---------------------------------------------------------------------------

class ParserManager:
    """爬虫调度管理器。

    职责：
    1. 加载 sources.json
    2. 按信源类型实例化对应的 Parser 子类
    3. 并行执行所有 enabled 的信源
    4. 汇总结果
    """

    # 信源类型 → Parser 子类的映射
    PARSER_REGISTRY: dict[str, type[BaseParser]] = {
        "xiaohongshu": XiaohongshuParser,
        "rss": RSSParser,
    }

    def __init__(self, config_path: str = "sources.json"):
        """加载配置文件并初始化缓存管理器。

        Args:
            config_path: sources.json 的路径
        """
        with open(config_path, encoding="utf-8") as f:
            config = json.load(f)
        self.sources: list[dict] = config["sources"]
        self.global_config: dict[str, Any] = config["global"]
        self.cache = CacheManager(
            cache_dir=self.global_config.get("cache_dir", "./cache")
        )

    def _create_parser(self, source: dict) -> Optional[BaseParser]:
        """根据信源配置创建对应的 Parser 实例。

        Returns:
            Parser 实例，如果信源类型未注册则返回 None。
        """
        source_type = source.get("type", "")
        parser_cls = self.PARSER_REGISTRY.get(source_type)
        if parser_cls is None:
            print(f"警告: 未知信源类型 '{source_type}'（{source.get('name')}），跳过")
            return None
        return parser_cls(source, self.cache, self.global_config)

    def fetch_all(
        self,
        use_cache_fallback: bool = True,
        max_workers: int = 5,
    ) -> dict[str, list[Article]]:
        """并行抓取所有 enabled 的信源。

        Args:
            use_cache_fallback: 请求失败时是否使用缓存
            max_workers: 线程池大小

        Returns:
            {信源名: [Article, ...]}
        """
        enabled = [s for s in self.sources if s.get("enabled", True)]
        parsers: dict[str, BaseParser] = {}
        for src in enabled:
            parser = self._create_parser(src)
            if parser:
                parsers[src["name"]] = parser

        results: dict[str, list[Article]] = {}

        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            future_map = {
                executor.submit(p.fetch, use_cache_fallback): name
                for name, p in parsers.items()
            }
            for future in as_completed(future_map):
                name = future_map[future]
                try:
                    results[name] = future.result()
                    print(f"[{name}] 完成，共 {len(results[name])} 条")
                except Exception as exc:
                    print(f"[{name}] 抓取异常: {exc}")
                    results[name] = []

        return results

    def flatten(self, results: dict[str, list[Article]]) -> list[Article]:
        """将所有信源结果展平为单一列表。"""
        all_articles: list[Article] = []
        for articles in results.values():
            all_articles.extend(articles)
        return all_articles


# ---------------------------------------------------------------------------
# CLI 入口
# ---------------------------------------------------------------------------

def main():
    import argparse

    parser = argparse.ArgumentParser(
        description="AI 行业信息爬虫（mini 版）"
    )
    parser.add_argument(
        "--source", type=str, default=None, help="仅抓取指定信源（按名称匹配）"
    )
    parser.add_argument(
        "--no-cache", action="store_true", help="强制重新请求，不使用缓存"
    )
    parser.add_argument(
        "--config", type=str, default="sources.json", help="配置文件路径"
    )
    args = parser.parse_args()

    manager = ParserManager(config_path=args.config)

    # 如果指定了 --source，仅启用该信源
    if args.source:
        for src in manager.sources:
            if args.source.lower() in src["name"].lower():
                src["enabled"] = True
            else:
                src["enabled"] = False

    use_cache = not args.no_cache
    results = manager.fetch_all(use_cache_fallback=use_cache)
    all_articles = manager.flatten(results)

    print(f"\n=== 总计抓取 {len(all_articles)} 条内容 ===")
    for article in all_articles:
        print(f"  [{article.source_name}] {article.title}")
        if article.summary:
            print(f"    {article.summary[:80]}...")
        print(f"    {article.url}\n")


if __name__ == "__main__":
    main()
