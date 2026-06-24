#!/usr/bin/env python3
"""
⚠️ 废弃说明（Deprecated）

本脚本原用于计算问题优先级 = 影响度 x 紧急度 x 实现成本系数。
在 AI 评审场景中，优先级排序由 LLM 直接按公式计算并排序，无需外部脚本。
保留此文件仅作历史参考与离线批量处理用途，评审流程中不再调用。

原有逻辑不做删除，以下为原始内容：
=====================================

输入：JSON 问题列表，每个问题包含：
  id, title, impact(1-5), urgency(1-5), cost_factor(0.5-2)
（缺省值：impact=3, urgency=3, cost_factor=1）

用法：
  python prioritize.py problems.json
  python prioritize.py problems.json -o sorted.json
  echo '[{"id":"p1","title":"...","impact":5,"urgency":4,"cost_factor":2}]' | python prioritize.py -

输出：按优先级降序排序的问题列表（JSON），并附 priority 字段。
"""

import argparse
import json
import sys

DEFAULT_IMPACT = 3
DEFAULT_URGENCY = 3
DEFAULT_COST_FACTOR = 1.0


def priority(issue):
    impact = float(issue.get("impact", DEFAULT_IMPACT))
    urgency = float(issue.get("urgency", DEFAULT_URGENCY))
    cost_factor = float(issue.get("cost_factor", DEFAULT_COST_FACTOR))
    return impact * urgency * cost_factor


def validate_range(value, lo, hi, field, issue_id):
    if not (lo <= value <= hi):
        raise ValueError(
            f"{field}={value} for issue {issue_id!r} out of range [{lo}, {hi}]"
        )


def sort_issues(issues):
    for it in issues:
        issue_id = it.get("id", "?")
        validate_range(float(it.get("impact", DEFAULT_IMPACT)), 1, 5, "impact", issue_id)
        validate_range(float(it.get("urgency", DEFAULT_URGENCY)), 1, 5, "urgency", issue_id)
        validate_range(float(it.get("cost_factor", DEFAULT_COST_FACTOR)), 0.5, 2, "cost_factor", issue_id)
        it["priority"] = round(priority(it), 4)
    return sorted(issues, key=priority, reverse=True)


def main():
    parser = argparse.ArgumentParser(description="需求评审问题优先级排序")
    parser.add_argument("input", help="问题列表 JSON 文件路径，或 '-' 表示从 stdin 读取")
    parser.add_argument("-o", "--output", help="输出文件路径，省略则输出到 stdout")
    args = parser.parse_args()

    if args.input == "-":
        raw = sys.stdin.read()
    else:
        with open(args.input, "r", encoding="utf-8") as f:
            raw = f.read()

    issues = json.loads(raw)
    if not isinstance(issues, list):
        sys.exit("输入必须是 JSON 数组")

    sorted_issues = sort_issues(issues)
    out = json.dumps(sorted_issues, ensure_ascii=False, indent=2)

    if args.output:
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(out)
    else:
        print(out)


if __name__ == "__main__":
    main()
