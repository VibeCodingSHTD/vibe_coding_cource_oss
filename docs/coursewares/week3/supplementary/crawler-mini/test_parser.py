"""
Parser 模块单元测试

测试覆盖：
- RSSParser: RSS feed 解析
- XiaohongshuParser: 小红书模拟数据解析
- CacheManager: 缓存读写、过期检查
- ParserManager: 调度管理器
- BaseParser 工具方法: 域名提取、标准化
"""

import json
import os
import shutil
import sys
import tempfile
import time
import unittest
from pathlib import Path

# 确保导入路径正确
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from parser import (
    Article,
    BaseParser,
    CacheManager,
    ParserManager,
    RSSParser,
    XiaohongshuParser,
)


class TestBaseParserUtils(unittest.TestCase):
    """测试 BaseParser 的静态工具方法。"""

    def test_extract_domain_standard_url(self):
        """标准 HTTPS URL 应正确提取域名。"""
        self.assertEqual(
            BaseParser._extract_domain("https://www.example.com/path?a=1"),
            "example.com",
        )

    def test_extract_domain_no_www(self):
        """无 www 前缀的 URL 应直接返回域名。"""
        self.assertEqual(
            BaseParser._extract_domain("https://arxiv.org/abs/1234.5678"),
            "arxiv.org",
        )

    def test_extract_domain_subdomain(self):
        """子域名应保留完整。"""
        self.assertEqual(
            BaseParser._extract_domain("https://blog.research.google/feeds/posts"),
            "blog.research.google",
        )

    def test_extract_domain_http(self):
        """HTTP 协议也应正确处理。"""
        self.assertEqual(
            BaseParser._extract_domain("http://example.com/page"),
            "example.com",
        )

    def test_normalize_fills_source_name(self):
        """标准化时应自动补充 source_name。"""
        # 创建一个最小的 Parser 子类用于测试
        class _TestParser(BaseParser):
            def _do_fetch(self):
                return None

            def _do_parse(self, raw_data):
                return []

        config = {"name": "测试信源"}
        cache = CacheManager()
        global_cfg = {"request_timeout_sec": 10, "cache_ttl_hours": 1}
        p = _TestParser(config, cache, global_cfg)

        article = Article(title="Test", url="https://example.com/test")
        normalized = p._normalize(article)
        self.assertEqual(normalized.source_name, "测试信源")
        self.assertEqual(normalized.raw_domain, "example.com")

    def test_normalize_truncates_long_summary(self):
        """超过 500 字符的摘要应被截断。"""

        class _TestParser(BaseParser):
            def _do_fetch(self):
                return None

            def _do_parse(self, raw_data):
                return []

        config = {"name": "测试"}
        cache = CacheManager()
        global_cfg = {"request_timeout_sec": 10}
        p = _TestParser(config, cache, global_cfg)

        article = Article(
            title="Test",
            url="https://example.com",
            summary="长文本" * 200,  # 约 600 字符
        )
        normalized = p._normalize(article)
        self.assertLessEqual(len(normalized.summary), 500)


class TestCacheManager(unittest.TestCase):
    """测试本地缓存管理器的读写和过期逻辑。"""

    def setUp(self):
        self.tmp_dir = tempfile.mkdtemp()
        self.cache = CacheManager(cache_dir=self.tmp_dir)

    def tearDown(self):

        shutil.rmtree(self.tmp_dir, ignore_errors=True)

    def test_set_and_get(self):
        """写入缓存后应立即能读取。"""
        articles = [
            {"title": "AI 新突破", "url": "https://example.com/1", "summary": "测试"},
        ]
        self.cache.set("测试信源", articles)
        result = self.cache.get("测试信源", ttl_hours=24)
        self.assertIsNotNone(result)
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["title"], "AI 新突破")

    def test_cache_miss_when_not_exist(self):
        """未写入的缓存应返回 None。"""
        result = self.cache.get("不存在的信源", ttl_hours=24)
        self.assertIsNone(result)

    def test_cache_expired(self):
        """已过期的缓存应返回 None。"""
        articles = [{"title": "旧数据", "url": "https://example.com/old"}]
        self.cache.set("过期信源", articles)

        # 篡改文件 mtime 到 2 小时前
        cache_path = self.cache._path("过期信源")
        old_time = time.time() - 2 * 3600  # 2 小时前
        os.utime(cache_path, (old_time, old_time))

        result = self.cache.get("过期信源", ttl_hours=1)
        self.assertIsNone(result)

    def test_cache_key_consistent(self):
        """同一个信源名始终生成相同的缓存 key（避免同名不同文件）。"""
        key1 = self.cache._key("MIT Technology Review - AI")
        key2 = self.cache._key("MIT Technology Review - AI")
        self.assertEqual(key1, key2)

    def test_different_sources_different_keys(self):
        """不同信源名应有不同的缓存 key。"""
        key1 = self.cache._key("信源A")
        key2 = self.cache._key("信源B")
        self.assertNotEqual(key1, key2)


class TestRSSParser(unittest.TestCase):
    """测试 RSS Parser 的解析逻辑。"""

    def setUp(self):
        self.cache = CacheManager(cache_dir=tempfile.mkdtemp())
        self.config = {
            "name": "测试 RSS",
            "type": "rss",
            "feed_url": "https://example.com/feed.xml",
            "domain": "example.com",
            "max_items": 5,
        }
        self.global_cfg = {"request_timeout_sec": 10, "cache_ttl_hours": 24}

    def test_parse_standard_rss_entries(self):
        """标准 RSS feed 条目应正确解析为 Article 列表。"""
        parser = RSSParser(self.config, self.cache, self.global_cfg)

        # 模拟 feedparser 返回的数据结构
        mock_raw = {
            "entries": [
                {
                    "title": "GPT-5 发布：推理能力大幅提升",
                    "link": "https://openai.com/blog/gpt-5",
                    "summary": "OpenAI 今日发布 GPT-5 模型，在推理基准测试中表现优异",
                    "published": "2025-06-01T10:00:00Z",
                    "author": "OpenAI",
                    "tags": [{"term": "AI"}],
                },
                {
                    "title": "DeepSeek 开源新模型",
                    "link": "https://example.com/deepseek",
                    "summary": "DeepSeek 开源了最新模型权重",
                    "published": "2025-06-02T08:30:00Z",
                    "tags": [{"term": "open-source"}, {"term": "LLM"}],
                },
            ],
        }

        articles = parser._do_parse(mock_raw)
        self.assertEqual(len(articles), 2)
        self.assertEqual(articles[0].title, "GPT-5 发布：推理能力大幅提升")
        self.assertEqual(articles[0].url, "https://openai.com/blog/gpt-5")
        self.assertEqual(articles[1].source_name, "测试 RSS")

    def test_parse_max_items_limit(self):
        """应遵守 max_items 上限。"""
        parser = RSSParser(self.config, self.cache, self.global_cfg)

        # 模拟 10 条数据，但 max_items 是 5
        mock_raw = {
            "entries": [
                {
                    "title": f"文章 {i}",
                    "link": f"https://example.com/{i}",
                    "summary": "内容",
                }
                for i in range(10)
            ],
        }

        articles = parser._do_parse(mock_raw)
        self.assertEqual(len(articles), 5)

    def test_parse_empty_feed(self):
        """空 feed 应返回空列表而不报错。"""
        parser = RSSParser(self.config, self.cache, self.global_cfg)
        articles = parser._do_parse({"entries": []})
        self.assertEqual(len(articles), 0)

    def test_parse_category_filter(self):
        """配置了 category_filter 时，应只返回匹配分类的文章。"""
        config_with_filter = {
            **self.config,
            "category_filter": ["ai", "llm"],
        }
        parser = RSSParser(config_with_filter, self.cache, self.global_cfg)

        mock_raw = {
            "entries": [
                {
                    "title": "AI 相关",
                    "link": "https://example.com/ai",
                    "summary": "...",
                    "tags": [{"term": "AI"}],
                },
                {
                    "title": "与 AI 无关",
                    "link": "https://example.com/other",
                    "summary": "...",
                    "tags": [{"term": "cooking"}],
                },
                {
                    "title": "LLM 文章",
                    "link": "https://example.com/llm",
                    "summary": "...",
                    "tags": [{"term": "LLM"}],
                },
            ],
        }

        articles = parser._do_parse(mock_raw)
        self.assertEqual(len(articles), 2)
        titles = {a.title for a in articles}
        self.assertIn("AI 相关", titles)
        self.assertIn("LLM 文章", titles)
        self.assertNotIn("与 AI 无关", titles)


class TestXiaohongshuParser(unittest.TestCase):
    """测试小红书 Parser 的内置模拟数据解析。"""

    def setUp(self):
        self.cache = CacheManager(cache_dir=tempfile.mkdtemp())
        self.config = {
            "name": "小红书 AI 话题",
            "type": "xiaohongshu",
            "topics": ["人工智能", "AI工具"],
            "max_items": 10,
        }
        self.global_cfg = {"request_timeout_sec": 10, "cache_ttl_hours": 24}

    def test_builtin_mock_returns_data(self):
        """即使没有模拟文件，内置 mock 也应返回有效数据。"""
        parser = XiaohongshuParser(
            self.config,
            self.cache,
            self.global_cfg,
            mock_dir="/nonexistent/path",
        )
        raw = parser._builtin_mock()
        items = raw["data"]["items"]
        self.assertGreater(len(items), 0)
        # 每条记录应有 display_title
        for item in items:
            self.assertIn("note_card", item)
            self.assertIn("display_title", item["note_card"])

    def test_do_parse_builtin_mock(self):
        """解析内置模拟数据应生成 Article 列表。"""
        parser = XiaohongshuParser(
            self.config,
            self.cache,
            self.global_cfg,
            mock_dir="/nonexistent/path",
        )
        raw = parser._builtin_mock()
        articles = parser._do_parse(raw)
        self.assertGreater(len(articles), 0)
        for article in articles:
            self.assertIsNotNone(article.title)
            self.assertIsNotNone(article.url)
            self.assertTrue(article.url.startswith("https://www.xiaohongshu.com"))


class TestParserManager(unittest.TestCase):
    """测试调度管理器的配置加载和信源匹配。"""

    def setUp(self):
        """创建临时 sources.json 用于测试。"""
        self.tmp_dir = tempfile.mkdtemp()
        self.config_path = os.path.join(self.tmp_dir, "sources.json")
        self.test_config = {
            "sources": [
                {
                    "name": "测试 RSS 源",
                    "type": "rss",
                    "feed_url": "https://example.com/feed.xml",
                    "domain": "example.com",
                    "max_items": 5,
                    "enabled": True,
                },
                {
                    "name": "禁用源",
                    "type": "rss",
                    "feed_url": "https://example.com/disabled.xml",
                    "enabled": False,
                },
                {
                    "name": "未知类型源",
                    "type": "unknown_type",
                    "enabled": True,
                },
            ],
            "global": {
                "request_timeout_sec": 10,
                "cache_dir": os.path.join(self.tmp_dir, "cache"),
                "cache_ttl_hours": 24,
            },
        }
        with open(self.config_path, "w", encoding="utf-8") as f:
            json.dump(self.test_config, f, ensure_ascii=False)

    def tearDown(self):

        shutil.rmtree(self.tmp_dir, ignore_errors=True)

    def test_load_config(self):
        """应正确加载 sources.json 配置。"""
        manager = ParserManager(config_path=self.config_path)
        self.assertEqual(len(manager.sources), 3)
        self.assertEqual(manager.global_config["cache_ttl_hours"], 24)

    def test_create_parser_for_rss(self):
        """RSS 类型应创建 RSSParser 实例。"""
        manager = ParserManager(config_path=self.config_path)
        parser = manager._create_parser(manager.sources[0])
        self.assertIsInstance(parser, RSSParser)
        self.assertEqual(parser.name, "测试 RSS 源")

    def test_create_parser_unknown_type(self):
        """未知信源类型应返回 None 而不崩溃。"""
        manager = ParserManager(config_path=self.config_path)
        parser = manager._create_parser(manager.sources[2])
        self.assertIsNone(parser)

    def test_fetch_all_skips_disabled(self):
        """fetch_all 应跳过 enabled=False 的信源。"""
        manager = ParserManager(config_path=self.config_path)

        # 禁用所有需要网络的源，仅测试跳过逻辑
        # 重写 _create_parser 返回 None 来模拟未知类型
        results = manager.fetch_all()
        # 未知类型源被跳过，禁用源被跳过，仅 RSS 源可能尝试抓取
        # RSS 源会因网络不可达而失败 → cache fallback 也无缓存 → 返回 []
        self.assertIn("测试 RSS 源", results)
        self.assertNotIn("禁用源", results)
        self.assertNotIn("未知类型源", results)


if __name__ == "__main__":
    unittest.main()
