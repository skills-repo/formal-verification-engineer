# 形式化验证工程师（formal-verification-engineer）

形式化验证技能库：验证目标选择、TLA+/TLC 模型检查、Lean 4 定理证明、ProVerif 密码协议验证，
以及反例闭环、未决项登记与 L0–L3 结论边界分级。把"测试覆盖若干用例"升级为
"给定范围内一切情况成立"，并守住"证明了什么、没证明什么"的边界。

采用 **superpower 架构**：根 `SKILL.md` 只做路由，`references/` 放深层 playbook（按需加载），
`skills/` 是细粒度可安装单元，`scripts/` 是确定性门禁，`assets/` 是模板。

## 安装

```bash
# 整库安装（推荐）：路由层 + 全部 references/scripts/assets
npx skills add skills-repo/formal-verification-engineer

# 单技能安装：只要某一个细粒度能力
npx skills add skills-repo/formal-verification-engineer@verification-target-selection
npx skills add skills-repo/formal-verification-engineer@tla-model-checking
npx skills add skills-repo/formal-verification-engineer@lean-theorem-proving
npx skills add skills-repo/formal-verification-engineer@protocol-proverif-verification
```

> 单技能亦可用子路径 URL：`https://github.com/skills-repo/formal-verification-engineer/tree/main/skills/<name>`
> （skills CLI 根技能遮蔽下 `@` 语法可能不可用，子路径 URL 已实测有效）。

## 子技能清单

| 子技能 | 类型 | 覆盖 | 上游来源 |
|--------|------|------|----------|
| `verification-target-selection` | derived | 验证目标选择、工具选型、项目内技能交付 | backnotprop/pstack |
| `tla-model-checking` | derived | TLA+ 规格、TLC 模型检查、反例路径 | backnotprop/pstack |
| `lean-theorem-proving` | derived | Lean 4 证明、Mathlib 约定、提取阶梯 | trailofbits/skills |
| `protocol-proverif-verification` | derived | ProVerif 协议验证、安全性质、Dolev-Yao | trailofbits/skills |

derived 4/4 = 100%（≥75%）。

## 目录结构

```
SKILL.md          L1 路由入口
references/       L2 深层 playbook（工具选型 / 规格到证明 / 结论边界）
skills/           L3 四个细粒度子技能
scripts/          L4 确定性门禁（验证记录校验）
assets/           L5 验证记录模板
```

## 脚本用法

```bash
python3 scripts/verification_gate.py --selfcheck
python3 scripts/verification_gate.py --input assets/verification-record.example.json --strict --json
```

## 边界

- 通用软件测试（用例/覆盖率/fuzz）见 `skills-repo/software-tester`。
- 实现层安全审计见 `skills-repo/security-guardian`；智能合约形式化见 `skills-repo/blockchain-developer`。
- 只做模型层的验证与交接，不替用户拍板上线决策；符号/有界结论不越级表述为无界已证。

## License

MIT
