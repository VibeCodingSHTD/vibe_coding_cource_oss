"""
Domain Validator 单元测试

测试覆盖：
- 域名提取：各种 URL 格式
- 白名单精确匹配
- 子域名匹配
- 批量验证 + 统计报告
- 过滤功能
- 大小写不敏感
- 无效 / 空 URL 处理
"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from domain_validator import (
    BatchReport,
    DomainValidator,
    ValidationResult,
    load_whitelist_from_config,
)


class TestDomainExtraction(unittest.TestCase):
    """测试各种 URL 格式的域名提取。"""

    def setUp(self):
        self.validator = DomainValidator(["example.com"])

    def test_https_with_www(self):
        """HTTPS + www 前缀 → 去掉 www。"""
        self.assertEqual(
            self.validator.extract_domain("https://www.example.com/page"),
            "example.com",
        )

    def test_https_without_www(self):
        """HTTPS 无 www → 直接返回域名。"""
        self.assertEqual(
            self.validator.extract_domain("https://arxiv.org/abs/1234.5678"),
            "arxiv.org",
        )

    def test_http_protocol(self):
        """HTTP 协议也应正确处理。"""
        self.assertEqual(
            self.validator.extract_domain("http://example.com"),
            "example.com",
        )

    def test_subdomain(self):
        """子域名应保留完整路径。"""
        self.assertEqual(
            self.validator.extract_domain("https://blog.research.google/feeds"),
            "blog.research.google",
        )

    def test_url_with_query_params(self):
        """URL 包含查询参数时域名应正确提取。"""
        self.assertEqual(
            self.validator.extract_domain(
                "https://example.com/search?q=ai&page=2"
            ),
            "example.com",
        )

    def test_url_with_fragment(self):
        """URL 包含 hash fragment。"""
        self.assertEqual(
            self.validator.extract_domain("https://example.com/page#section1"),
            "example.com",
        )

    def test_bare_domain(self):
        """裸域名（无协议前缀）应补全后提取。"""
        self.assertEqual(
            self.validator.extract_domain("example.com"),
            "example.com",
        )

    def test_bare_domain_with_path(self):
        """裸域名带路径。"""
        self.assertEqual(
            self.validator.extract_domain("huggingface.co/blog/123"),
            "huggingface.co",
        )

    def test_empty_string(self):
        """空字符串应安全处理。"""
        result = self.validator.extract_domain("")
        self.assertEqual(result, "")

    def test_invalid_url(self):
        """无域名部分的无效输入应安全处理。"""
        result = self.validator.extract_domain("not-a-url")
        # 至少不应抛出异常
        self.assertIsInstance(result, str)


class TestWhitelistValidation(unittest.TestCase):
    """测试白名单域名匹配逻辑。"""

    def setUp(self):
        """使用课程配置的实际白名单。"""
        self.whitelist = [
            "xiaohongshu.com",
            "technologyreview.com",
            "arxiv.org",
            "huggingface.co",
            "openai.com",
            "blog.research.google",
        ]
        self.validator = DomainValidator(self.whitelist)

    def test_exact_match(self):
        """精确域名匹配应通过。"""
        result = self.validator.validate("https://arxiv.org/abs/1234.5678")
        self.assertTrue(result.is_valid)
        self.assertEqual(result.matched_whitelist, "arxiv.org")

    def test_subdomain_match(self):
        """子域名应匹配父域名白名单条目。"""
        result = self.validator.validate("https://www.technologyreview.com/2025/ai-trends")
        self.assertTrue(result.is_valid)
        self.assertEqual(result.matched_whitelist, "technologyreview.com")

    def test_specific_subdomain_in_whitelist(self):
        """白名单中精确指定的子域名（如 blog.research.google）应精确匹配。"""
        result = self.validator.validate(
            "https://blog.research.google/2025/06/new-paper.html"
        )
        self.assertTrue(result.is_valid)
        self.assertEqual(result.matched_whitelist, "blog.research.google")

    def test_non_whitelist_domain_rejected(self):
        """非白名单域名应被拒绝。"""
        result = self.validator.validate("https://malicious-site.com/phishing")
        self.assertFalse(result.is_valid)
        self.assertIn("不在白名单中", result.reason)

    def test_case_insensitive(self):
        """大小写不敏感的匹配。"""
        result = self.validator.validate("https://ARXIV.ORG/abs/1234")
        self.assertTrue(result.is_valid)

    def test_domain_similar_but_different(self):
        """形似但不同的域名不应混淆（如 arxiv.org.hk）。"""
        result = self.validator.validate("https://arxiv.org.hk/fake")
        self.assertFalse(result.is_valid)

    def test_all_real_sources_pass(self):
        """所有实际配置的信源 URL 都应通过验证。"""
        real_urls = [
            "https://www.xiaohongshu.com/explore/abc123",
            "https://www.technologyreview.com/2025/06/ai-breakthrough",
            "https://arxiv.org/abs/2506.12345",
            "https://huggingface.co/blog/llm-training",
            "https://openai.com/blog/gpt-5",
            "https://blog.research.google/2025/06/transformer-v2",
        ]
        for url in real_urls:
            with self.subTest(url=url):
                result = self.validator.validate(url)
                self.assertTrue(
                    result.is_valid,
                    f"URL {url} 应通过验证，域名: {result.domain}",
                )

    def test_known_bad_urls_rejected(self):
        """已知的不相关 URL 应被拒绝。"""
        bad_urls = [
            "https://www.google.com/search?q=ai",
            "https://github.com/facebook/react",
            "https://twitter.com/OpenAI",
            "https://www.youtube.com/watch?v=ai_video",
            "https://ads.doubleclick.net/track",
        ]
        for url in bad_urls:
            with self.subTest(url=url):
                result = self.validator.validate(url)
                self.assertFalse(
                    result.is_valid,
                    f"URL {url}（域名 {result.domain}）应被拒绝",
                )


class TestBatchValidation(unittest.TestCase):
    """测试批量验证和统计功能。"""

    def setUp(self):
        self.validator = DomainValidator(["arxiv.org", "openai.com"])

    def test_batch_mixed_urls(self):
        """混合合法和非法 URL 的批量验证。"""
        urls = [
            "https://arxiv.org/abs/1234",  # PASS
            "https://openai.com/blog",      # PASS
            "https://evil.com/phish",       # REJECT
            "https://arxiv.org/abs/5678",   # PASS
            "https://spam.net/ad",          # REJECT
        ]
        report = self.validator.validate_batch(urls)
        self.assertEqual(report.total, 5)
        self.assertEqual(report.passed, 3)
        self.assertEqual(report.rejected, 2)
        # 被拒域名统计
        self.assertIn("evil.com", report.rejected_domains)
        self.assertIn("spam.net", report.rejected_domains)

    def test_batch_all_pass(self):
        """全部通过的情况。"""
        urls = [
            "https://arxiv.org/abs/1",
            "https://arxiv.org/abs/2",
            "https://openai.com/blog/1",
        ]
        report = self.validator.validate_batch(urls)
        self.assertEqual(report.passed, 3)
        self.assertEqual(report.rejected, 0)

    def test_batch_all_reject(self):
        """全部拒绝的情况。"""
        urls = [
            "https://bad1.com/a",
            "https://bad2.com/b",
        ]
        report = self.validator.validate_batch(urls)
        self.assertEqual(report.passed, 0)
        self.assertEqual(report.rejected, 2)

    def test_batch_empty_list(self):
        """空列表应返回零统计。"""
        report = self.validator.validate_batch([])
        self.assertEqual(report.total, 0)
        self.assertEqual(report.passed, 0)


class TestFilterFunction(unittest.TestCase):
    """测试 filter_urls 批量过滤功能。"""

    def setUp(self):
        self.validator = DomainValidator(["arxiv.org", "huggingface.co"])

    def test_filter_keeps_only_whitelisted(self):
        """filter_urls 应只保留白名单域名的 URL。"""
        urls = [
            "https://arxiv.org/abs/1",           # 保留
            "https://www.google.com/search",     # 过滤
            "https://huggingface.co/blog/1",     # 保留
            "https://bad.com/test",              # 过滤
        ]
        filtered = self.validator.filter_urls(urls)
        self.assertEqual(len(filtered), 2)
        self.assertIn("https://arxiv.org/abs/1", filtered)
        self.assertIn("https://huggingface.co/blog/1", filtered)

    def test_filter_all_rejected_returns_empty(self):
        """全部被拒绝时应返回空列表。"""
        urls = ["https://bad1.com/a", "https://bad2.com/b"]
        filtered = self.validator.filter_urls(urls)
        self.assertEqual(len(filtered), 0)

    def test_get_passing_domains(self):
        """get_passing_domains 应返回通过验证的域名集合。"""
        urls = [
            "https://arxiv.org/abs/1",
            "https://arxiv.org/abs/2",
            "https://huggingface.co/blog/1",
            "https://bad.com/test",
        ]
        domains = self.validator.get_passing_domains(urls)
        self.assertEqual(domains, {"arxiv.org", "huggingface.co"})


class TestWhitelistManagement(unittest.TestCase):
    """测试白名单管理功能。"""

    def test_whitelist_deduplication(self):
        """重复的白名单条目应自动去重。"""
        v = DomainValidator(["a.com", "a.com", "b.com"])
        self.assertEqual(v.whitelist_count, 2)

    def test_whitelist_trims_whitespace(self):
        """白名单条目应自动去除首尾空格。"""
        v = DomainValidator(["  a.com  ", "b.com"])
        self.assertIn("a.com", v.whitelist)

    def test_empty_whitelist_entries_filtered(self):
        """空白条目应被过滤。"""
        v = DomainValidator(["a.com", "", "  ", "b.com"])
        self.assertEqual(v.whitelist_count, 2)

    def test_whitelist_sorted_by_length(self):
        """白名单应按长度降序排列（优先匹配更具体的条目）。"""
        v = DomainValidator(["a.com", "blog.research.google", "arxiv.org"])
        # 最长的应排在最前
        self.assertEqual(v.whitelist[0], "blog.research.google")
        self.assertEqual(v.whitelist[-1], "a.com")


class TestValidationResultDataclass(unittest.TestCase):
    """测试数据类的默认值。"""

    def test_valid_result_defaults(self):
        """通过的验证结果应有合理默认值。"""
        result = ValidationResult(
            url="https://example.com",
            domain="example.com",
            is_valid=True,
        )
        self.assertEqual(result.matched_whitelist, "")
        self.assertEqual(result.reason, "")

    def test_invalid_result_has_reason(self):
        """拒绝的验证结果应包含原因。"""
        result = ValidationResult(
            url="https://bad.com",
            domain="bad.com",
            is_valid=False,
            reason="域名 'bad.com' 不在白名单中",
        )
        self.assertIn("不在白名单中", result.reason)


class TestBatchReportDataclass(unittest.TestCase):
    """测试批量报告数据类。"""

    def test_default_report_empty(self):
        """默认构造的 BatchReport 应为全零。"""
        report = BatchReport()
        self.assertEqual(report.total, 0)
        self.assertEqual(report.passed, 0)
        self.assertEqual(report.rejected, 0)
        self.assertEqual(len(report.results), 0)
        self.assertEqual(len(report.rejected_domains), 0)


if __name__ == "__main__":
    unittest.main()
