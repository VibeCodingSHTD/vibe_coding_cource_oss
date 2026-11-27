#!/usr/bin/env bash
# validate-slides.sh - 校验 slidet slides 目录中的 .md 文件是否符合约束
#
# 检查：
#   1. 每个 .md 文件恰好 1 个 # H1 标题
#   2. 行数在 5-22 范围内（含标题行）
#   3. 文件名匹配 NN-小写英文短名称.md（NN 是 2 位数字，后跟连字符分隔的小写英文/数字）
#
# 用法：./validate-slides.sh <slides 目录>
# 退出码：0 = 全部通过，1 = 至少一个失败

set -euo pipefail

if [[ $# -lt 1 ]]; then
  echo "用法: $0 <slides 目录>" >&2
  exit 2
fi

dir="$1"

if [[ ! -d "$dir" ]]; then
  echo "错误：目录不存在: $dir" >&2
  exit 2
fi

shopt -s nullglob
files=("$dir"/*.md)
shopt -u nullglob

if [[ ${#files[@]} -eq 0 ]]; then
  echo "错误：目录中没有 .md 文件: $dir" >&2
  exit 2
fi

total=0
passed=0
failed=0

# 文件名正则：NN-小写英文（含数字、连字符）.md
name_re='^[0-9]{2}-[a-z0-9]+(-[a-z0-9]+)*\.md$'

for file in "${files[@]}"; do
  total=$((total + 1))
  base=$(basename "$file")
  reasons=()

  # 检查 1: 文件名格式
  if ! [[ "$base" =~ $name_re ]]; then
    reasons+=("文件名不符合 NN-小写英文短名称.md 格式")
  fi

  # 检查 2: H1 标题数量（行首 "# " 且不是 "## " 等）
  h1_count=$(grep -c '^# [^#]' "$file" || true)
  if [[ "$h1_count" -ne 1 ]]; then
    reasons+=("H1 标题数量为 $h1_count（期望恰好 1 个）")
  fi

  # 检查 3: 行数 5-22
  line_count=$(wc -l < "$file" | tr -d ' ')
  # 如果文件没有以换行结尾，wc -l 可能少算 1，做个补偿
  if [[ -s "$file" ]] && [[ "$(tail -c 1 "$file" | od -An -c | tr -d ' ')" != "\\n" ]]; then
    line_count=$((line_count + 1))
  fi
  if [[ "$line_count" -lt 5 || "$line_count" -gt 22 ]]; then
    reasons+=("行数 $line_count 超出 5-22 范围")
  fi

  if [[ ${#reasons[@]} -eq 0 ]]; then
    echo "PASS  $base  (lines=$line_count, h1=$h1_count)"
    passed=$((passed + 1))
  else
    echo "FAIL  $base"
    for r in "${reasons[@]}"; do
      echo "        - $r"
    done
    failed=$((failed + 1))
  fi
done

echo
echo "----------------------------------------"
echo "总计: $total  通过: $passed  失败: $failed"
if [[ "$total" -gt 0 ]]; then
  rate=$(( passed * 100 / total ))
  echo "通过率: ${rate}%"
fi

if [[ "$failed" -gt 0 ]]; then
  exit 1
fi
exit 0
