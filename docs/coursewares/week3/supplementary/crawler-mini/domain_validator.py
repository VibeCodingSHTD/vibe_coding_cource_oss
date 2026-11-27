"""
域名白名单验证器

用途：验证爬取的 URL 域名是否匹配预期信源，防止爬偏。
- 白名单机制：仅允许预定义域名的内容通过
- 支持精确匹配、子域名匹配
- 批量验证 + 统计报告

设计背景：
  爬虫在抓取过程中可能被重定向到非预期的域名（广告页、登录页等）。
  白名单机制在每个 URL 入库前做域名校验，确保内容来自预期信源，
  防止脏数据污染下游的信息整合和分析。
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional
from urllib.parse import urlparse


# ---------------------------------------------------------------------------
# 数据结构
# ---------------------------------------------------------------------------

@dataclass
class ValidationResult:
    """单条 URL 的验证结果。"""

    url: str
    domain: str  # 提取到的域名
    is_valid: bool
    matched_whitelist: str = ""  # 匹配到的白名单条目（空表示未匹配）
    reason: str = ""  # 未通过的原因


@dataclass
class BatchReport:
    """批量验证的统计报告。"""

    total: int = 0
    passed: int = 0
    rejected: int = 0
    results: list[ValidationResult] = field(default_factory=list)
    rejected_domains: dict[str, int] = field(default_factory=dict)


# ---------------------------------------------------------------------------
# 域名验证器
# ---------------------------------------------------------------------------

class DomainValidator:
    """域名白名单验证器。

    白名单机制：
    - 支持精确域名匹配：`technologyreview.com` 精确匹配
    - 支持子域名匹配：`blog.research.google` 同时匹配
      `research.google` 和 `google`（如果白名单中有的话）
    - 大小写不敏感

    使用方式：
        validator = DomainValidator(["example.com", "arxiv.org"])
        result = validator.validate("https://www.example.com/page")
        assert result.is_valid is True
    """

    def __init__(self, whitelist: list[str]):
        """初始化白名单。

        Args:
            whitelist: 允许的域名列表，如 ["xiaohongshu.com", "arxiv.org"]
        """
        # 统一转小写，去重
        self.whitelist = list(set(d.lower().strip() for d in whitelist if d.strip()))
        # 按长度降序排列，确保子域名匹配时优先匹配更具体的条目
        self.whitelist.sort(key=len, reverse=True)

    @staticmethod
    def extract_domain(url: str) -> str:
        """从 URL 提取域名（小写，去 www 前缀）。

        处理各种 URL 格式：
        - https://www.example.com/path → example.com
        - http://example.com → example.com
        - https://sub.example.com/page.html → sub.example.com
        - 裸域名 example.com → example.com
        - 无效 URL → 返回原始输入转小写

        Args:
            url: 待提取的 URL 字符串

        Returns:
            规范化后的域名（小写，去 www）
        """
        # 如果不是完整 URL，尝试补全
        if not url.startswith(("http://", "https://")):
            if "." in url:
                url = "https://" + url
            else:
                return url.lower().strip()

        try:
            parsed = urlparse(url)
            hostname = parsed.hostname or ""
            hostname = hostname.lower()
            # 去掉 www. 前缀
            if hostname.startswith("www."):
                hostname = hostname[4:]
            return hostname
        except Exception:
            return url.lower().strip()

    def _is_domain_allowed(self, domain: str) -> tuple[bool, str]:
        """检查域名是否在白名单中。

        匹配逻辑：
        1. 精确匹配：domain == whitelist_entry
        2. 子域名匹配：domain 以 ".whitelist_entry" 结尾
           （如 blog.research.google 匹配 research.google）

        Args:
            domain: 待检查的域名（已规范化）

        Returns:
            (是否允许, 匹配到的白名单条目)
        """
        domain_lower = domain.lower()
        for allowed in self.whitelist:
            # 精确匹配
            if domain_lower == allowed:
                return True, allowed
            # 子域名匹配
            if domain_lower.endswith("." + allowed):
                return True, allowed
        return False, ""

    def validate(self, url: str) -> ValidationResult:
        """验证单条 URL 的域名是否在白名单中。

        Args:
            url: 待验证的 URL

        Returns:
            ValidationResult 包含验证详情
        """
        domain = self.extract_domain(url)
        is_valid, matched = self._is_domain_allowed(domain)

        if is_valid:
            return ValidationResult(
                url=url,
                domain=domain,
                is_valid=True,
                matched_whitelist=matched,
            )
        else:
            return ValidationResult(
                url=url,
                domain=domain,
                is_valid=False,
                reason=f"域名 '{domain}' 不在白名单中",
            )

    def validate_batch(self, urls: list[str]) -> BatchReport:
        """批量验证 URL 列表。

        Args:
            urls: 待验证的 URL 列表

        Returns:
            BatchReport 包含逐条结果 + 汇总统计
        """
        results = [self.validate(url) for url in urls]
        passed = [r for r in results if r.is_valid]
        rejected = [r for r in results if not r.is_valid]

        # 统计被拒域名分布
        rejected_domains: dict[str, int] = {}
        for r in rejected:
            rejected_domains[r.domain] = rejected_domains.get(r.domain, 0) + 1

        return BatchReport(
            total=len(urls),
            passed=len(passed),
            rejected=len(rejected),
            results=results,
            rejected_domains=rejected_domains,
        )

    def filter_urls(self, urls: list[str]) -> list[str]:
        """过滤 URL 列表，仅保留白名单域名的 URL。

        Args:
            urls: 待过滤的 URL 列表

        Returns:
            仅包含白名单域名的 URL 列表
        """
        return [url for url in urls if self.validate(url).is_valid]

    def get_passing_domains(self, urls: list[str]) -> set[str]:
        """获取 URL 列表中所有通过验证的域名集合。

        用于调试：检查实际抓到的域名分布。
        """
        return {r.domain for r in self.validate_batch(urls).results if r.is_valid}

    @property
    def whitelist_count(self) -> int:
        """白名单条目数。"""
        return len(self.whitelist)


# ---------------------------------------------------------------------------
# 工具函数：从 sources.json 加载白名单
# ---------------------------------------------------------------------------

def load_whitelist_from_config(config_path: str = "sources.json") -> list[str]:
    """从 sources.json 配置文件加载域名白名单。

    sources.json 中应包含 `domain_whitelist` 字段。
    """
    import json

    with open(config_path, encoding="utf-8") as f:
        config = json.load(f)
    return config.get("domain_whitelist", [])


# ---------------------------------------------------------------------------
# CLI 入口
# ---------------------------------------------------------------------------

def main():
    """命令行快速验证工具。

    用法：
        python3 domain_validator.py https://arxiv.org/abs/1234.5678
        python3 domain_validator.py --batch urls.txt
    """
    import argparse

    parser = argparse.ArgumentParser(description="域名白名单验证工具")
    parser.add_argument(
        "urls", nargs="*", help="待验证的 URL（可多个）"
    )
    parser.add_argument(
        "--batch", type=str, help="从文件读取 URL（每行一个）"
    )
    parser.add_argument(
        "--config", type=str, default="sources.json", help="配置文件路径"
    )
    parser.add_argument(
        "--show-passed", action="store_true", help="也显示通过的 URL"
    )
    args = parser.parse_args()

    # 加载白名单
    whitelist = load_whitelist_from_config(args.config)
    validator = DomainValidator(whitelist)
    print(f"加载白名单（{validator.whitelist_count} 条）: {validator.whitelist}\n")

    # 收集 URL
    urls: list[str] = list(args.urls)
    if args.batch:
        with open(args.batch, encoding="utf-8") as f:
            urls.extend(line.strip() for line in f if line.strip())

    if not urls:
        print("请提供 URL 作为参数，或使用 --batch 参数指定文件")
        return

    # 批量验证
    report = validator.validate_batch(urls)

    # 输出结果
    for r in report.results:
        if r.is_valid and args.show_passed:
            print(f"[PASS] {r.url}  → {r.domain} (匹配: {r.matched_whitelist})")
        elif not r.is_valid:
            print(f"[REJECT] {r.url}")
            print(f"        域名: {r.domain} → {r.reason}")

    # 统计汇总
    print(f"\n=== 验证统计 ===")
    print(f"  总计: {report.total}")
    print(f"  通过: {report.passed} ({report.passed / max(report.total, 1) * 100:.1f}%)")
    print(f"  拒绝: {report.rejected}")
    if report.rejected_domains:
        print(f"  被拒域名分布:")
        for domain, count in sorted(
            report.rejected_domains.items(), key=lambda x: -x[1]
        ):
            print(f"    {domain}: {count} 条")


if __name__ == "__main__":
    main()
