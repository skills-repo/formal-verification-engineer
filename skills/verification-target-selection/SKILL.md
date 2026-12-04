---
name: verification-target-selection
description: >-
  形式化验证的目标选择与工具选型：从代码库里找出"承诺被打破会伤用户、测试又够不到"的高价值性质，
  再按问题类型选择最省成本的工具（模型检查器 / 证明助手 / SMT 求解器 / 协议验证器），
  并在项目内留下可被下一个 Agent 冷启动复用的验证技能。
  触发词："形式化验证目标"、"验证哪块"、"prove this invariant"、"model-check this race"、"验证工具选型"、"证明义务"。
source:
  type: derived
  repo: backnotprop/pstack
  path: skills/create-formal-verification-skill/SKILL.md
  version: 1.0.0
  updated: 2026-12-04
  upstream: https://github.com/backnotprop/pstack/blob/main/skills/create-formal-verification-skill/SKILL.md
  derives_from: "pstack create-formal-verification-skill 的『从代码选目标 / 让问题选工具』决策框架与项目内技能交付范式；本地化重写为中文决策流程并补反例闭环"
metadata:
  author: skills-repo
  category: 形式化验证
  difficulty: 进阶
  version: 1.0.0
---

# 验证目标选择与工具选型

> 测试检查的是"有人写下的用例"，形式化验证检查的是"给定范围内的一切情况"。
> 本技能先选对目标，再让问题的形状决定工具——而不是拿趁手的锤子找钉子。

## 何时使用

- 用户说"证明这个不变量""model-check 这个竞态""这块光靠测试不够"
- 并发、重试、状态机、解析器、unsafe 代码或协议需要比测试更强的保证
- 需要在仓库里留一个项目本地验证技能，让后续改动都能对着同一条性质复查
- 不确定该用 TLA+ / Lean / SMT / ProVerif 中的哪一个

## 目标选择：从代码 observable，不靠提问猜

```
先问：代码对用户做了什么承诺？承诺被打破时谁受害？测试够得到那个反例吗？
└─ 选"承诺最重 × 测试最够不到"的那一处，不是最容易验证的那一处

高价值目标信号：
├── 并发 / 竞态 / 锁顺序        → 状态组合爆炸，测试难穷举
├── 重试 / 幂等 /  Exactly-once → 交错次序决定正确性
├── 状态机 / 协议握手           → 非法状态路径隐蔽
├── 解析器 / 边界条件           → 输入空间大，边界易漏
├── unsafe / FFI / 整数溢出     → 运行期崩溃或内存破坏
└── 加密协议 / 认证流程         → 安全性质（secrecy/auth）不可实测穷尽
```

反模式：挑一个"好证但没用"的性质凑数；或选一个大到无法收敛的系统整体下手。
正确做法：**对系统的一个小模型，验证一条真正重要的性质**。

## 让问题选工具（成本最低优先）

| 问题的形状 | 首选工具 | 理由 |
|-----------|---------|------|
| 事件会不会以坏顺序发生 | **模型检查**（TLA+ / TLC） | 在小模型上穷举所有交错，给最短反例路径 |
| 代码对一切输入是否成立 | **SMT 求解器**（Z3 / CVC5） | 界内自动判定，成本低 |
| 需要可复用、可审计的数学证明 | **证明助手**（Lean 4） | 证明可检查、可维护，适合长期资产 |
| 密码协议的 secrecy / auth / 前向保密 | **协议验证器**（ProVerif） | 内置 Dolev-Yao 攻击者模型 |

工具选型的完整决策树与信任边界见 [references/tool-selection.md](../../references/tool-selection.md)。

## 交付物：项目本地验证技能

一次验证的产出不应是一次性结果，而应是**项目内一个可被冷启动复用的技能**：

1. 写明被验证的性质（一条，精确）与其范围（有界 / 无界）。
2. 写明工具与版本（绑定版本号，写入交接单）。
3. 留下可重跑的命令与配置；下一次改动能对着同一性质复查。
4. 写清楚"用户能信任什么、不能外推到什么"——不要要求用户学验证语言才能用。

## 强制门禁（交付前）

**性质清单、工具版本、反例处置、结论边界四项齐全**才能交付；
未决项（`sorry` / `admit` / `axiom` / `TODO`）必须显式登记，不得静默遗漏。

> 该门禁是确定性的：[scripts/verification_gate.py](../../scripts/verification_gate.py) 会校验这些字段，`--strict` 可直做 CI 门禁。

## 常见坑

- 拿 TLA+ 去证"代码对一切输入成立"——模型检查验的是模型，不是代码本身。
- 拿 Lean 去查竞态次序——证明助手不擅长穷举交错，成本极高。
- 未声明 `axiom` / `sorry` 却声称"已完全证明"——信任基被悄悄放宽。
- 目标选"最容易验证的"，而非"最值得验证的"——产出无人关心。

## 边界

本技能只做**目标判断与工具选型**；TLA+ 建模见 [skills/tla-model-checking](../tla-model-checking/SKILL.md)，
Lean 证明见 [skills/lean-theorem-proving](../lean-theorem-proving/SKILL.md)，
协议验证见 [skills/protocol-proverif-verification](../protocol-proverif-verification/SKILL.md)。
