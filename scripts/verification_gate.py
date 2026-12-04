#!/usr/bin/env python3
"""形式化验证交付门禁：校验验证记录的必需字段、反例闭环、未决项与结论边界。

确定性、无外部依赖，可直接做 CI 门禁。
用法：
    python3 verification_gate.py --help
    python3 verification_gate.py --selfcheck [--json]
    python3 verification_gate.py --input record.json [--strict] [--json]

退出码：0 = 通过；1 = --strict 下有问题；2 = 参数/文件错误。
"""
import argparse
import json
import sys

REQUIRED_FIELDS = [
    "target", "property", "scope", "tool", "tool_version",
    "claim_level", "boundary_statement", "reproduce_command",
]
VALID_SCOPES = {"bounded", "unbounded", "symbolic"}
VALID_CLAIM_LEVELS = {"L0", "L1", "L2", "L3"}
VALID_TOOLS = {"tla+", "lean", "smt", "proverif"}


def check(record):
    """返回 (errors, warnings)。errors 为阻断项。"""
    errors, warnings = [], []

    # 1. 必需字段非空
    for f in REQUIRED_FIELDS:
        if f not in record or record[f] in (None, "", [], {}):
            errors.append(f"missing_required_field:{f}")

    # 2. 枚举字段取值合法
    scope = str(record.get("scope", "")).lower()
    if scope and scope not in VALID_SCOPES:
        errors.append(f"invalid_scope:{scope}")
    claim = str(record.get("claim_level", "")).upper()
    if claim and claim not in VALID_CLAIM_LEVELS:
        errors.append(f"invalid_claim_level:{claim}")
    tool = str(record.get("tool", "")).lower()
    if tool and tool not in VALID_TOOLS:
        errors.append(f"invalid_tool:{tool}")

    # 3. 范围与结论级别不得越级
    #    bounded → 最高 L2；symbolic → 最高 L1；unbounded → 可到 L3
    level_rank = {"L0": 0, "L1": 1, "L2": 2, "L3": 3}
    scope_cap = {"bounded": 2, "symbolic": 1, "unbounded": 3}
    if claim in level_rank and scope in scope_cap:
        if level_rank[claim] > scope_cap[scope]:
            errors.append(f"claim_exceeds_scope:{claim}>{scope}_cap_L{scope_cap[scope]}")

    # 4. L0（待决）不得作为完成交付
    if claim == "L0":
        errors.append("claim_level_L0_is_pending_not_deliverable")

    # 5. 有界/符号模型必须声明假设
    if scope in {"bounded", "symbolic"} and not record.get("assumptions_declared"):
        errors.append("scope_requires_assumptions_declared")

    # 6. 协议验证必须有可达性检查（否则其余查询假绿）
    if tool == "proverif" and not record.get("reachability_checked"):
        errors.append("proverif_requires_reachability_check")

    # 7. 反例必须闭环，且登记回归
    for i, cex in enumerate(record.get("counterexamples", []) or []):
        if cex.get("disposition") != "fixed":
            errors.append(f"counterexample_{i}_not_closed:{cex.get('disposition')}")
        if not cex.get("regression_filed"):
            errors.append(f"counterexample_{i}_no_regression")

    # 8. 未决项：只要非空就降级为 warning（须声明，但可存在于在途记录）
    open_items = record.get("open_items", []) or []
    if open_items and claim in {"L2", "L3"}:
        warnings.append(f"open_items_present_with_high_claim:{len(open_items)}")

    # 9. 信任基与模型—实现映射（warning 级，完整交付建议填写）
    if not record.get("trusted_base"):
        warnings.append("trusted_base_not_declared")
    if not record.get("model_to_impl_mapping"):
        warnings.append("model_to_impl_mapping_not_declared")

    return errors, warnings


def selfcheck():
    good = {
        "target": "retry state machine", "property": "at-most-once side effect",
        "scope": "bounded", "scope_detail": "3 processes", "tool": "tla+",
        "tool_version": "tlc 1.0.12", "claim_level": "L2",
        "reachability_checked": True, "properties_listed": True,
        "assumptions_declared": True, "counterexamples": [],
        "open_items": [], "trusted_base": ["bound 3"],
        "model_to_impl_mapping": "aligned by hand",
        "reproduce_command": "tlc Spec.tla -config Spec.cfg",
        "boundary_statement": "bounded only",
    }
    bad = dict(good, claim_level="L3", scope="bounded")  # 越级
    bad2 = dict(good, tool="proverif", reachability_checked=False)  # 缺可达性
    ge, gw = check(good)
    be, _ = check(bad)
    b2e, _ = check(bad2)
    ok = (not ge and not gw) and any("claim_exceeds_scope" in e for e in be) \
         and any("proverif_requires_reachability_check" in e for e in b2e)
    print(f"selfcheck: good errors={len(ge)} warnings={len(gw)}; "
          f"bad1 detected={any('claim_exceeds_scope' in e for e in be)}; "
          f"bad2 detected={any('proverif_requires_reachability_check' in e for e in b2e)}")
    return 0 if ok else 1


def main():
    ap = argparse.ArgumentParser(description="形式化验证交付门禁")
    ap.add_argument("--input", help="验证记录 JSON 文件")
    ap.add_argument("--selfcheck", action="store_true", help="跑内置好/坏样本")
    ap.add_argument("--strict", action="store_true", help="有 error 时退出 1")
    ap.add_argument("--json", action="store_true", help="以 JSON 输出结果")
    args = ap.parse_args()

    if args.selfcheck:
        rc = selfcheck()
        if args.json:
            print(json.dumps({"selfcheck": "PASS" if rc == 0 else "FAIL"}))
        return rc

    if not args.input:
        print("error: 需要 --input 或 --selfcheck", file=sys.stderr)
        return 2
    try:
        with open(args.input, encoding="utf-8") as f:
            record = json.load(f)
    except Exception as e:
        print(f"error: 无法读取输入: {e}", file=sys.stderr)
        return 2

    errors, warnings = check(record)
    result = {"errors": errors, "warnings": warnings,
              "pass": not errors, "error_count": len(errors),
              "warning_count": len(warnings)}
    if args.json:
        print(json.dumps(result, ensure_ascii=False))
    else:
        for e in errors:
            print("ERROR:", e)
        for w in warnings:
            print("WARN:", w)
        print(f"errors={len(errors)} warnings={len(warnings)} pass={not errors}")
    if errors and args.strict:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
