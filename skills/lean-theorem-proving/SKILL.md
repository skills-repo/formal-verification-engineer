---
name: lean-theorem-proving
description: >-
  Lean 4 定理证明与库设计：自顶向下设计定义与命题、自底向上填充证明，遵循 Mathlib 风格约定，
  用提取阶梯把长 tactic 证明重构成可复用的引理，识别 sorry/maxHeartbeats 等未完成或性能问题。
  触发词："Lean"、"Lean 4"、"定理证明"、"Mathlib"、"证明助手"、"sorry"、"引理"、"形式化数学"、"theorem proving"。
source:
  type: derived
  repo: trailofbits/skills
  path: plugins/writing-lean-proofs/skills/writing-lean-proofs/SKILL.md
  version: 1.0.0
  updated: 2026-12-02
  upstream: https://github.com/trailofbits/skills/blob/main/plugins/writing-lean-proofs/skills/writing-lean-proofs/SKILL.md
  derives_from: "trailofbits writing-lean-proofs 的『自顶向下设计，自底向上证明』核心原则、提取阶梯与 Mathlib 评审约定；本地化重写为中文工作流"
metadata:
  author: skills-repo
  category: 形式化验证
  difficulty: 专家
  version: 1.0.0
---

# Lean 4 定理证明与库设计

> Lean 命题是证明无关的（proof-irrelevant）——只有定理的**陈述**会影响后续声明。
> 因此把设计精力放在定义与陈述上，证明是对着已经编译通过的骨架填充的可替换物。

## 何时使用

- 在 Lean 4 中证明定理（单条引理到多文件开发）
- 形式化数学、协议或软件规格，定义新类型/结构/函数
- 审查 Lean 代码的可读性与 Mathlib 可接纳度
- 把长 tactic 证明重构成引理、填充 `sorry`、设置 CI/linter
- 诊断证明变慢或 `maxHeartbeats` 超时、编写自定义 tactic/macro/linter

## 核心原则：自顶向下设计，自底向上证明

```
设计阶段（人决定，稳定接口）：
├── 先定类型与定义      → 它们是后续一切的基石，错了要趁早改
└── 再定定理陈述        → 陈述是稳定接口，值得反复推敲

证明阶段（可替换，机械填充）：
└── 对着"除 sorry 外已编译"的骨架填证明
    └── 证明慢/长 → 用提取阶梯拆引理
```

反面做法：边写证明边改定义——证明推倒重来，且看不清陈述是否表达对了意图。

## 提取阶梯（proof extraction ladder）

| 层级 | 做法 | 何时升级 |
|------|------|---------|
| L0 | 单条 tactic 序列（`simp`/`omega`/`aesop`） | 证明短且快 |
| L1 | `have` 中间步骤，命名局部事实 | 证明超过约 20 行 |
| L2 | 抽出独立引理（lemma），参数化 | 同一模式重复出现 |
| L3 | 定义新的结构/类型抽象 | 引理间共享不变量 |

规则：**证明能编译就先落地**，再按阶梯逐步重构；不要在证明还没通过时先做抽象。

## 评审清单（Mathlib 风格）

- 陈述是否用了最弱的假设？（过强假设让定理更好证但更没用）
- 命名是否符合约定、是否可被 `simp` 正确利用？
- 是否有未登记的 `sorry` / `admit` / 自定义 `axiom`？
- 是否有 `native_decide` / 依赖编译器的证明步骤？（信任基被放宽）
- 慢证明是否因 `maxHeartbeats` 掩盖了退化？

未决项与信任基的完整登记口径见 [references/claim-boundaries.md](../../references/claim-boundaries.md)。

## 强制门禁

交付前必须：**未决项显式登记 + 信任基声明（axiom/native）+ 陈述假设核对 + 版本绑定**齐全。
不得声称"已完全证明"而存在未登记的 `sorry`/`axiom`。

> 确定性门禁：[scripts/verification_gate.py](../../scripts/verification_gate.py) 校验未决项与信任基字段，`--strict` 可直做 CI 门禁。

## 常见坑

- 证明无关性理解错：反复重写证明却不动陈述，问题其实在陈述表达错了。
- 先抽象后证明：过早引入类型类/结构，证明还未编译，抽象方向被带偏。
- `axiom` 静默引入：等于把想证的东西假设掉。
- `native_decide` 当纯证明：信任基包含编译器与原生代码，需显式声明。

## 边界

本技能做**无界数学/规格证明**；有界状态交错用 [skills/tla-model-checking](../tla-model-checking/SKILL.md)；
密码协议的攻击者模型用 [skills/protocol-proverif-verification](../protocol-proverif-verification/SKILL.md)。
