---
name: tla-model-checking
description: >-
  TLA+ 规格建模与 TLC 模型检查：把并发/状态机系统写成 TLA+ 规格与配置，定义不变量与性质，
  用 TLC 穷举状态空间、定位最短反例路径，并把反例读成人话。
  触发词："TLA+"、"TLC"、"模型检查"、"规格建模"、"不变量"、"状态机验证"、"反例路径"、"model checking"。
source:
  type: derived
  repo: backnotprop/pstack
  path: skills/statechart/SKILL.md
  version: 1.0.0
  updated: 2026-12-04
  upstream: https://github.com/backnotprop/pstack/blob/main/skills/statechart/SKILL.md
  derives_from: "pstack statechart 的 TLA+ 模式：scratch 目录建模、SPEC+config 运行 TLC、最短反例路径报告与 Mermaid 可视化；本地化重写并补反例解读流程"
metadata:
  author: skills-repo
  category: 形式化验证
  difficulty: 进阶
  version: 1.0.0
---

# TLA+ 模型检查 / TLC

> 模型检查的价值不在"跑通"，而在**反例**：TLC 找到的每一条反例路径，都是一个测试没覆盖到的真实交错。

## 何时使用

- 验证并发、重试、分布式一致、锁顺序、状态机是否违反不变量
- 需要"所有交错次序下都成立"的保证，而非若干测试用例
- 需要给出导致违背的最短事件序列（供工程复盘）

## 环境与工作区

- 在**仓库外的 scratch 目录**建模与运行——不要把生成的规格、配置和 TLC 产物混进代码库。
- 绑定工具版本：TLC + Java（首次运行需联网安装），写入交接单。
- 规格文件 `Spec.tla` + 配置文件 `Spec.cfg` 成对存在。

## 建模流程

```
1. 圈定范围     → 为状态变量设有限域（有界模型），明确抽象掉什么
2. 写 Init/Next → 初始状态 + 状态转移关系（含并发进程的非确定交错）
3. 写性质       → 不变量（Invariants，安全性质）+ 时序性质（兼顾活性）
4. 写 cfg       → SPECIFICATION / INVARIANT / PROPERTY 指向声明
5. 跑 TLC       → 穷举可达状态，检查性质
6. 读反例       → 把 TLC trace 翻译为人话事件序列，定位是哪条交错出错
```

## 性质分类（别写错类型）

| 性质 | TLA+ 表达 | 回答的问题 |
|------|----------|-----------|
| 安全（Safety） | `Invariant` | "坏事永远不会发生吗？" |
| 活性（Liveness） | `Property`（`<>[]` / `[]<>`） | "好事最终会发生吗？" |

常见坑：把活性写成不变量导致 TLC 无法判定；或只验安全不验活性，遗漏死锁/饥饿。

## 反例闭环（核心）

1. **最短反例优先**：TLC 给出最短路径，先修这条——它通常揭示最小充分致因。
2. **归档反例**：把反例事件序列写入验证记录，作为回归资产。
3. **重跑确认**：修改规格后重跑，确认该反例消失且未引入新的。
4. **映射回代码**：规格的反例要能落到真实代码路径上，否则是模型失真，不是代码 bug。

反例处置与结论边界的账本格式见 [references/spec-to-proof-workflow.md](../../references/spec-to-proof-workflow.md)。

## 强制门禁

**版本绑定 + 范围声明 + 反例归档 + 结论边界**齐全才交付；
模型检查只覆盖**有界模型**——不得把"TLC 跑通"外推成"代码对一切规模成立"。

> 确定性门禁：[scripts/verification_gate.py](../../scripts/verification_gate.py) 校验规格记录字段；`--strict` 可直做 CI 门禁。

## 常见坑

- 状态变量无界 → TLC 状态爆炸，永远跑不完；必须设有限域并声明抽象边界。
- 在代码库里直接生成产物 → 污染 checkout；用 scratch 目录。
- 只验安全性质 → 死锁/饥饿漏检。
- 把模型当代码 → 模型正确不代表实现正确，需单独做实现对齐。

## 边界

模型检查验的是**有界模型**；要无界、可复用的数学证明用 [skills/lean-theorem-proving](../lean-theorem-proving/SKILL.md)；
工具选型与范围判断见 [skills/verification-target-selection](../verification-target-selection/SKILL.md)。
