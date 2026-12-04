# AGENTS.md — 形式化验证工程师仓库使用指引

本仓库采用 **superpower 架构**。Agent 使用时按以下顺序与边界操作。

## 加载顺序（渐进式）

1. **先读根 `SKILL.md`**：只做路由，判断任务属于"方法论决策"还是"具体落地动作"。
2. **按需读 `references/`**：
   - 工具选型犹豫时 → [references/tool-selection.md](references/tool-selection.md)
   - 规格写法、反例闭环、交接 → [references/spec-to-proof-workflow.md](references/spec-to-proof-workflow.md)
   - 结论分级、信任基、未决项 → [references/claim-boundaries.md](references/claim-boundaries.md)
3. **具体落地调 `skills/`**：四个子技能是独立可安装单元，各写自己那一份能力，不重复根路由内容。
4. **确定性任务跑 `scripts/`**：验证记录门禁优先用脚本，不手写校验逻辑。
5. **模板取 `assets/`**：验证记录从模板复制填写，不凭记忆造字段。

## 目录约定

- `SKILL.md`（L1）：触发条件 + 能力索引表 + 脚本清单 + 核心原则，≤150 行，不写长篇方法论。
- `references/`（L2）：完整 playbook（决策树/命令/坑/检查清单），带增量信息，非子技能复制。
- `skills/`（L3）：细粒度子技能，每个含 `source` 字段（type/repo/path 必填）。
- `scripts/`（L4）：确定性、可重复、带 `--help` 的门禁脚本。
- `assets/`（L5）：可复用记录与配置模板。

## 层间引用规则

- 子技能引用 references 用 `../../references/x.md`（从 `skills/<name>/` 出发）。
- references 互引用同目录相对路径（`./x.md`）。
- 不依赖"根 SKILL.md 已被读过"这一前提。

## 硬约束

- 不删除/重命名任何 `skills/<name>/` 目录（保护下游 `skills-lock.json`）。
- 交付任何"已验证"结论前，必须跑 `scripts/verification_gate.py --strict` 并声明结论级别（L0–L3）。
- 存在未决项（`sorry`/`admit`/`axiom`）不得声称"完全证明"，须显式登记。
- 有界/符号结论不得外推为无界已证；信任基假设必须逐条声明。
- 不替用户拍板上线决策，不替代实现层安全审计。

## 门禁

变更前需通过四只正交门禁（退出码均须 0）：

```bash
S=skills-repo-admin/skills/transform-superpower/scripts
python3 $S/audit_architecture.py    --repo formal-verification-engineer --strict
python3 $S/audit_readme_gates.py    --repo formal-verification-engineer --strict
python3 $S/audit_link_integrity.py  --repo formal-verification-engineer --strict
python3 $S/audit_registry.py        --strict
```
