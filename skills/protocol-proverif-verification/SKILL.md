---
name: protocol-proverif-verification
description: >-
  用 ProVerif 对密码协议做形式化验证：从 Mermaid 时序图生成 .pv 模型，声明 secrecy/authentication/
  前向保密等安全性质，站在 Dolev-Yao 攻击者模型下检查重放与秘密泄露，并解释反例。
  触发词："ProVerif"、"协议验证"、"密码协议"、"secrecy"、"authentication"、"前向保密"、"重放攻击"、"Dolev-Yao"。
source:
  type: derived
  repo: trailofbits/skills
  path: plugins/trailmark/skills/mermaid-to-proverif/SKILL.md
  version: 1.0.0
  updated: 2026-12-02
  upstream: https://github.com/trailofbits/skills/blob/main/plugins/trailmark/skills/mermaid-to-proverif/SKILL.md
  derives_from: "trailofbits mermaid-to-proverif 的时序图→.pv 模型转换、安全性质查询（secrecy/auth/前向保密/重放）与『可达性查询非无用功』反合理化表；本地化重写"
metadata:
  author: skills-repo
  category: 形式化验证
  difficulty: 专家
  version: 1.0.0
---

# 密码协议 / ProVerif 形式化验证

> 协议最贵的错误不是算法实现，而是消息次序与攻击者能力被低估——ProVerif 站在 Dolev-Yao 模型下替你穷举攻击者。

## 何时使用

- 要证明密码协议是否满足 secrecy、authentication、前向保密等安全性质
- 要把 Mermaid `sequenceDiagram` 描述的协议转成 ProVerif 模型（`.pv`）
- 要检查是否存在重放攻击、秘密泄露、认证失败
- 输入是标注了 `Sign`/`Verify`/`DH`/`HKDF`/`Enc`/`Dec` 等密码操作的时序图

## 前置条件

- 若还没有 Mermaid 时序图 → 先生成协议时序图，不要凭记忆画模型。
- ProVerif 验证的是**符号模型**（Dolev-Yao），不是具体密码库实现；实现层仍要做常规安全审计。

## 建模流程

```
1. 时序图     → 角色、消息流、密码操作标注齐全
2. 转成 .pv   → 声明类型、自由名、通道、进程（角色）与事件
3. 加查询     → query attacker(S)、query event 顺序（认证）、前向保密查询
4. 可达性     → 先证关键事件可达（否则其余查询结果无意义）
5. 跑 ProVerif → 检查每个 query 的结果是 true 还是存在反例 trace
6. 读反例     → 把攻击者 trace 翻译为具体攻击路径，回到协议设计修
```

## 安全性质查询表

| 性质 | ProVerif 查询 | 回答的问题 |
|------|--------------|-----------|
| 秘密性 | `query attacker(secret)` | 攻击者能否推出秘密？ |
| 认证 | `query evinj:event(...) ==> event(...)` | 一端以为对端在场时，对端是否真的走了该步？ |
| 前向保密 | 长期密钥泄露后旧会话密钥仍安全 | 密钥泄露是否危及历史会话？ |
| 可达性 | `query event(e)` | 事件是否可达（其余查询的前提） |

## 必须拒绝的合理化（trailofbits 反模式）

| 合理化说法 | 为什么错 | 正确做法 |
|-----------|---------|---------|
| "可达性查询是走形式" | 事件不可达时，其余查询结果全部失真 | 先加并验证可达性查询 |
| "ProVerif 说 true 就绝对安全" | 结论只在符号模型与所列假设下成立 | 声明模型假设与抽象边界 |
| "实现用了标准库就安全" | 符号模型不覆盖实现缺陷与侧信道 | 模型验证 + 实现审计并行 |

模型的信任基与假设登记口径见 [references/claim-boundaries.md](../../references/claim-boundaries.md)。

## 强制门禁

交付前：**可达性查询已加 + 安全性质逐条列出 + 模型假设声明 + 反例已处置**齐全。

> 确定性门禁：[scripts/verification_gate.py](../../scripts/verification_gate.py) 校验性质清单与假设声明，`--strict` 可直做 CI 门禁。

## 常见坑

- 无 Mermaid 图就手写模型 → 消息流与密码操作凭记忆，模型失真。
- 跳过可达性 → 认证查询因事件不可达而"假绿"。
- 把符号模型结论外推到实现 → 忽略侧信道、随机数质量、实现 bug。
- 未声明攻击者能力假设 → 结论边界不清。

## 边界

本技能验证**协议层的符号安全性质**；通用安全审计见 `skills-repo/security-guardian`，
数学定理由 [skills/lean-theorem-proving](../lean-theorem-proving/SKILL.md)，
工具选型见 [skills/verification-target-selection](../verification-target-selection/SKILL.md)。
