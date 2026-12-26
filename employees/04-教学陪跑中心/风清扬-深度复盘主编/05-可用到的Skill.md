# 星野 · 可用到的 Skill

> 星野本体是一个 Skill；它还会调用下面这些 Skill 与工具。装齐了才能一次跑通。

---

## 一、必备 Skill

| Skill | 干什么 | 状态 |
|---|---|---|
| **星野（星稿官）** | 本包主文件，三步流水线 | 本包提供 |
| **minutes-review-sop** | 深度复盘 SOP（v1.4.0）：定档、13 步流程、画板基类、8 张样板 | 本包 `references/minutes-review-sop/` |
| **爆款标题生成助手** | 9 大公式 + S 级词汇 + 596 篇对标，起 20 个标题选 TOP5 | 领航知识库 `skills/标题生成/SKILL.md` |
| **孵化营SOP整理官** | 需要教学 SOP 版复盘时调用（画板更密、零人名） | `~/.workbuddy/skills/孵化营SOP整理官/` |
| **知识星球发帖官** | 星球帖的文案口径补充 | `~/.workbuddy/skills/知识星球发帖官/` |

## 二、必备命令行工具

| 工具 | 用途 | 检查 |
|---|---|---|
| `lark-cli` | 建/读/改飞书文档、开放权限、画板导入导出 | `lark-cli doctor` |
| `zsxq-cli` | 知识星球：建专栏、发帖、搜索、评论、专栏收录 | `zsxq-cli auth status` |
| `python3` | 跑画板生成脚本与校验脚本 | `python3 -V` |
| Playwright（Python） | 浏览器富文本粘贴发布 | `python3 -c "import playwright"` |
| Chrome 开着远程调试端口 9223 | 供 Playwright 接管登录态 | `curl http://127.0.0.1:9223/json/version` |

## 三、必备文件与目录

```
~/.dongge-planet/dongge_column.py     专栏编号与收录脚本（dongge column 命令）
~/.dongge-planet/config               星球 group_id 配置
~/.workbuddy/skills/星野/SKILL.md     星野主文件
~/.workbuddy/skills/星野/references/  两份 SOP 原文 + 提示词库
```

## 四、安装顺序（照做即可）

```bash
# 1 星野本体
mkdir -p ~/.workbuddy/skills/星野/references
cp "星野·复盘主编-SKILL.md" ~/.workbuddy/skills/星野/SKILL.md
cp references/*.md ~/.workbuddy/skills/星野/references/

# 2 复盘 SOP 技能包
cp -R references/minutes-review-sop ~/.workbuddy/skills/

# 3 专栏脚本
mkdir -p ~/.dongge-planet
cp scripts/dongge_column.py ~/.dongge-planet/

# 4 校验
source ~/.dongge-planet/dongge-planet.sh
dongge doctor        # 登录与星球配置
zsxq-cli auth status # 知识星球登录态
```

## 五、登录与授权

- **知识星球**：`zsxq-cli auth login`（扫码），或 `zsxq-cli api call create_topic` 前需已登录
- **飞书**：`lark-cli` 默认用户态（`--as user`）；建文档、开放权限都需要用户态
- **浏览器富文本**：用已登录知识星球的 Chrome 开远程调试端口，然后
  ```bash
  "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --remote-debugging-port=9223
  ```
  登录状态检查：打开 `https://example.com/YOUR_DOCUMENT` 看是否出现星球列表

## 六、要不要装桌面版

不用。本包只需要上面四样：星野本体、两份 SOP 原文、提示词库、专栏脚本；其余按需从领航知识库取。
