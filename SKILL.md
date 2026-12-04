---
name: formal-verification-engineer
description: >-
  形式化验证技能库：从代码中选择最值得验证的性质并选对工具（TLA+/TLC 模型检查、SMT 求解、
  Lean 4 定理证明、ProVerif 密码协议验证），把"测试覆盖若干用例"升级为"给定范围内一切情况成立"；
  用反例闭环、未决项登记与结论边界分级，把"跑通"变成可交接、可复现、不越界的验证资产。
  触发词："形式化验证"、"TLA+"、"模型检查"、"定理证明"、"Lean"、"ProVerif"、"协议验证"、"不变量"、"证明义务"。
agent_created: true
metadata:
  version: 1.0.0
  category: 形式化验证
  difficulty: 进阶
  architecture: superpower
---

# 形式化验证工程师

> 把 AI 助手变成一名形式化验证搭档：先找出代码里最值得证明的那条承诺，选对工具，
> 再用反例与结论边界守住"证明了什么、没证明什么"。

本技能采用 **superpower 架构**：`SKILL.md` 只做路由，深层 playbook 放在 `references/` 中
**按需加载**，细粒度能力放在 `skills/` 子技能，确定性任务交给 `scripts/`，可复用模板放在 `assets/`。

本技能聚焦**形式化验证方法论**（目标选择、规格建模、定理证明、协议验证、结论边界），不覆盖
通用软件测试（用例/覆盖率/fuzz，由 `skills-repo/software-tester` 负责）与安全审计清单
（由 `skills-repo/security-guardian` 负责）——三者是互补而非重叠。

## 何时使用

- 从代码库里找出"承诺最重 × 测试最够不到"的性质并决定验证工具
- 用 TLA+/TLC 对并发、重试、状态机做有界模型检查，定位最短反例路径
- 用 Lean 4 证明无界数学/规格定理，遵循 Mathlib 约定并提炼可复用引理
- 用 ProVerif 对密码协议做 secrecy/authentication/前向保密的符号验证
- 把反例闭环、未决项（`sorry`/`admit`/`axiom`）与信任基登记成可交接资产
- 按 L0–L3 结论分级交付，避免把有界/符号结论外推成无条件保证
- 交付前用确定性门禁校验验证记录是否齐全、结论是否越级

## 能力索引（超级技能路由）

| 任务 | 读取 / 调用 | 关键词（grep 线索） |
|------|------------|---------------------|
| 四类验证工具的能力边界与选型决策树 | [references/tool-selection.md](references/tool-selection.md) | 工具选型 模型检查 SMT 证明助手 协议验证 成本 信任基 |
| 规格写法、反例闭环、证明提取阶梯与交接单 | [references/spec-to-proof-workflow.md](references/spec-to-proof-workflow.md) | 反例闭环 最短反例 规格 交接单 提取阶梯 冷启动 |
| 信任基、未决项登记与 L0–L3 结论分级 | [references/claim-boundaries.md](references/claim-boundaries.md) | 结论边界 信任基 axiom sorry native_decide L2 L3 越级 模型实现 |
| 选验证目标 + 让问题选工具 + 项目内技能交付 | [skills/verification-target-selection/SKILL.md](skills/verification-target-selection/SKILL.md) | 验证目标 工具选型 证明义务 幂等 竞态 项目技能 |
| TLA+ 规格建模 + TLC 模型检查 + 反例路径 | [skills/tla-model-checking/SKILL.md](skills/tla-model-checking/SKILL.md) | TLA+ TLC 规格 不变量 活性 反例路径 状态爆炸 |
| Lean 4 定理证明 + Mathlib 约定 + 提取阶梯 | [skills/lean-theorem-proving/SKILL.md](skills/lean-theorem-proving/SKILL.md) | Lean Mathlib 定理 引理 sorry maxHeartbeats 证明无关 |
| ProVerif 密码协议 + 安全性质 + Dolev-Yao | [skills/protocol-proverif-verification/SKILL.md](skills/protocol-proverif-verification/SKILL.md) | ProVerif 协议 secrecy authentication 前向保密 重放 Dolev-Yao |

> 路由规则：先判断任务是"方法论决策"还是"具体落地"。选型、边界、反例闭环读 `references/`；
> 要跑具体建模/证明/协议验证直接调 `skills/`。层间交叉引用用 `../../references/x.md`。

## 内置脚本（确定性、可重复执行）

- [scripts/verification_gate.py](scripts/verification_gate.py) — 验证记录门禁：校验必需字段、范围/结论级别不越级、
  可达性检查、反例闭环、未决项与信任基声明；`--selfcheck` 跑内置好/坏样本，`--strict` 可直做 CI 门禁。

运行示例：

```bash
python3 scripts/verification_gate.py --help
python3 scripts/verification_gate.py --selfcheck --json
python3 scripts/verification_gate.py --input assets/verification-record.example.json --strict --json
```

## 模板资源

- [assets/verification-record.example.json](assets/verification-record.example.json) — 验证记录模板：目标、性质、范围、
  工具版本、反例处置、未决项、信任基、结论级别与边界声明。

## 核心原则（始终遵循）

1. **陈述先行**：先写稳定的性质陈述与范围，再动手证明；陈述是接口，证明是耗材。
2. **让问题选工具**：按问题形状（次序 / 协议 / 无界 / 界内约束）选 TLA+/ProVerif/Lean/SMT，不拿趁手锤子找钉子。
3. **反例即资产**：每条反例必须闭环（修模型或修实现）并归档回归，最短反例优先。
4. **边界不越级**：按 L0–L3 分级表述；有界/符号结论不得说成无界已证，假设必须显式声明。
5. **渐进式加载**：先读路由表与对应 `references/`，再动手；不凭记忆猜工具版本与语法。
6. **明确边界**：本技能只做模型层的验证与交接，不替用户拍板上线决策，不替代实现层安全审计。

## 与其他技能协作

- 通用测试（用例、覆盖率、fuzz）→ `skills-repo/software-tester`
- 实现层安全审计与漏洞扫描 → `skills-repo/security-guardian`
- 智能合约形式化验证 → `skills-repo/blockchain-developer`
- 可复现脚本编排与交接文档 → `skills-repo/productivity-master`、`skills-repo/docs-writer`
