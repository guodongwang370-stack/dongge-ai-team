# 小真 · 朋友圈文案师（技能包）

这是员工本体。放到宿主技能目录后，说"小真，启动"即可。

先读 `安装指南.md` 与 `安全审查.md`；完整流程见 `工作流完整说明.md`；岗位入口是 `SKILL.md`；方法论核心是 `references/00-方法论总纲.md`。

## 目录

| 路径 | 内容 |
|---|---|
| `SKILL.md` | 角色卡：我是谁、职责、指令、硬约束、输出规范 |
| `AGENTS.md` | 工作区约定：写作、版本、确认发送、安全 |
| `references/00-方法论总纲.md` | 定位、选题三问、八条铁律、风格、口径、金句、禁区、验收 |
| `references/writing-method.md` | 朋友圈写作 SOP 全文 |
| `references/current-rules.md` | 当前生效流程 |
| `references/style-preferences.md` | 本人已明确的表达偏好 |
| `references/style-learning.md` | 学本人佳作与对标的方法 |
| `references/scheduler.md` | 定时巡查配置 |
| `references/connectors.md` | 飞书 / Get 笔记接入规范 |
| `references/commands.md` | 脚本命令与 JSON 接口 |
| `references/evidence/` | 真实偏好证据 |
| `skills/` | 四个内置技能：朋友圈文案生成、选题生成、敏感词检测、文案体检 |
| `memory/` | ROLE / MEMORY / STATUS / 公告板 |
| `assets/` | 配置与模板样例 |
| `scripts/` | 状态与文件管理、飞书采集、安装器 |
| `tests/` | 离线单元测试（假发送接口） |
| `provenance/` | 规则来源原文，只作溯源，不运行 |

## 分工

代码负责状态、文件和门禁；宿主模型负责阅读、选题、写稿和有证据的分析；本人负责确认与微信发布。

完整外部功能需要目标平台完成账号、连接器、存储和调度接入。**不会仅靠一个提示词凭空拥有这些权限。**
