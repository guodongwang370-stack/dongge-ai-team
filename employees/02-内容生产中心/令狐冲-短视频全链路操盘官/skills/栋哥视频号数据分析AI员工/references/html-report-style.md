# HTML 报告风格规范（栋哥指定 · 固定交付形态）

> 来源：`http://127.0.0.1:50436/static-html/3c06acc66a56ed83/index.html`（栋哥短视频方法论手册）实测拆解。
> 栋哥原话：「我需要你生成的分析报告以这种风格去呈现。**每次生成完之后以 HTML 的风格去呈现给我**。」
> 因此：**本 Skill 所有报告默认交付单页 HTML，不是 docx。** docx 仅在用户明确点名"要 Word"时才出。

---

## 一、风格基因（5 个字概括：纸、墨、红、黄、网格）

| 维度 | 规定 | 不许改 |
|---|---|---|
| 底色 | 暖白纸质 `--paper:#FAF8F4` | 禁纯白 `#FFFFFF` 大面积打底 |
| 正文 | 墨黑 `--ink:#141414`，15px / 行高 1.75 | 禁灰字当正文 |
| 强调 | 品红 `--crimson:#F22C46`（主）+ 明黄 `--yellow:#FFF159`（副） | 禁蓝紫渐变、禁阴影发光 |
| 深色块 | `--deep:#1A1A1A`（目录、表头、页脚、重点卡） | 禁彩色深色块 |
| 网格 | 内容区 `max-width:1080px`，居中，左右 32px | 禁全屏流式、禁报刊双栏正文 |
| 纹理 | 全屏 SVG feTurbulence 噪点 `opacity:.035` 覆盖 | 这是"纸感"的关键，必须保留 |
| 字体 | 苹方/冬青黑 + 数字用等宽 `Space Grotesk / Courier New` | 禁宋体正文、禁手写体 |
| 边框 | 硬边 1.5–3px 实线，直角，无圆角无投影 | 禁圆角卡片、禁柔光阴影 |

视觉气质：**编辑排版感的纸质手册 + 高饱和杂志感强调**。像一本印出来的方法论手册，不像 PPT，也不像后台报表。

---

## 二、CSS 变量（原样照抄，不许换色）

```css
:root{
  --paper:#FAF8F4; --ink:#141414; --crimson:#F22C46; --yellow:#FFF159;
  --warm:#EFEBE7; --deep:#1A1A1A; --gray:#8A8580; --line:#DDD8D1;
  --blue:#4A7C9E; --green:#5C8A6B; --amber:#B8842E; --purple:#7B6A9B;
}
```

辅助色的固定语义（数据报告里必须一致，形成读者肌肉记忆）：

- `--crimson` 品红 = **风险 / 下滑 / 必须改 / 关键结论**
- `--green` 绿 = **达标 / 增长 / 做得对**（注意：本页是内容分析不是股票，涨跌不用红绿，绿=正向）
- `--amber` 琥珀 = **待观察 / 临界 / 中等**
- `--blue` 蓝 = **中性信息 / 数据说明**
- `--purple` 紫 = **方法论 / 原则引用**
- `--yellow` 明黄 = **最高优先级 / 本期重点 / 金句强调**

---

## 三、页面骨架（固定六段，顺序不可变）

```
<!DOCTYPE html> → head(meta charset/viewport/title + <style>) 
→ body
  ① ticker      跑马灯：一句核心结论横滚（品红底白字）
  ② header.hero 页头：方向标签 + 大标题 + 英文副行 + 一句话导语 + chip 组 + 分享提示
  ③ nav.toc     深色目录：12 个锚点格子（深黑底 + 黄数字）
  ④ section × N 正文各章：每章 .sec-head(数字描边 + h2 + 导语 + src 来源) + 组件
  ⑤ footer      页脚：报告名 + 数据来源 + 阈值声明 + 日期
```

章节编号用**描边空心大数字**（`.sec-num`，`-webkit-text-stroke`），右对齐压在标题上方，`opacity:.42`。这是这套风格的标志性元素，不能省。

---

## 四、组件库（做数据报告只需这 9 个）

| 组件 | class | 用在报告哪里 |
|---|---|---|
| 卡片 | `.card` / `.card.tint`（暖灰底）/ `.card.dark`（黑底） | 每一小节的内容容器；`.dark` 用于全章唯一的核心结论 |
| 卡片编号 | `<h3><span class="no">1.1</span>标题</h3>` | 卡片标题必须带 `x.y` 等宽编号 |
| 表格 | `table` + `tr.hl`（整行明黄高亮） | 所有数据表；**本期最优/最差那条用 `tr.hl` 刷黄** |
| 公式条 | `.formula`（明黄底黑框居中粗体） | 一句可复述的结论、公式、判定规则 |
| 警示块 | `.warn`（粉底品红左边框） | 风险、误区、必须纠正的动作 |
| 标签 | `.tag` `.tag.g/.b/.a/.p` / `.pill` `.pill.r` | 状态标记（爆款/及格/未达）、字段标签 |
| 折叠 | `details > summary + .dbody` | 逐条视频明细（38 条那种长清单必须折叠，别把页面拉成一万像素） |
| 检查清单 | `.check` | 下周执行清单、发布前自检 |
| SOP 步骤 | `.sop` + `.sop-step[data-n]` | 「接下来具体怎么做」的分步动作 |
| 金句墙 | `.quotes` + `.quote` | 结尾提炼 3–4 句可转发的话 |
| 双/三栏 | `.cols` / `.cols3` | 对比（好 vs 差、本期 vs 上期） |
| 流程条 | `.flow` + `.flow-step` | 四段结构、漏斗、归因链路 |

---

## 五、数据报告专用补充（本 Skill 新增，参考页没有）

参考页是方法论手册，做数据分析报告需补 3 个组件，必须沿用同一套视觉语言：

```css
/* 指标大盘：一排 KPI 数字 */
.kpi-row{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:0;border:2px solid var(--ink);margin:18px 0}
.kpi{background:#fff;border-right:1.5px solid var(--ink);padding:18px 16px;text-align:center}
.kpi:last-child{border-right:none}
.kpi .kv{font-family:"Space Grotesk",monospace;font-size:34px;font-weight:700;line-height:1;color:var(--ink)}
.kpi .kv.up{color:var(--green)} .kpi .kv.down{color:var(--crimson)} .kpi .kv.mid{color:var(--amber)}
.kpi .kl{font-size:11.5px;color:var(--gray);margin-top:7px;letter-spacing:.04em}
.kpi .kd{font-size:11px;margin-top:4px;font-weight:700}
.kpi.hl{background:var(--yellow)}

/* 横条对比：四维达标度 */
.bar-row{margin-bottom:11px}
.bar-lab{display:flex;justify-content:space-between;font-size:12.5px;font-weight:700;margin-bottom:4px}
.bar-lab span:last-child{font-family:"Space Grotesk",monospace;color:var(--crimson)}
.bar-track{height:10px;background:var(--warm);border:1px solid var(--line);position:relative}
.bar-fill{height:100%;background:var(--crimson)}
.bar-fill.ok{background:var(--green)} .bar-fill.mid{background:var(--amber)}
.bar-mark{position:absolute;top:-4px;bottom:-4px;width:2px;background:var(--ink)} /* 目标基准线 */

/* 逐条视频行：折叠内的小表 */
.mini{width:100%;border-collapse:collapse;font-size:12.5px}
.mini th{background:var(--warm);color:var(--ink);padding:7px 9px;font-size:11.5px;border-bottom:1.5px solid var(--ink)}
.mini td{padding:7px 9px;border-bottom:1px solid var(--line)}
.mini td.n{font-family:"Space Grotesk",monospace;font-weight:700}
```

判定色规则（数据报告必须遵守）：
- 播放/转发**超基线 2 倍** → `.tag` 品红「爆」
- 播放**在基线 0.5–2 倍** → `.tag.b` 蓝「平」
- 播放**低于基线 0.5 倍** → 灰字 + `.pill.r`「待改」
- 完播率 ≥ 目标 → `kv.up` 绿；差 10% 内 → `kv.mid` 琥珀；差更多 → `kv.down` 品红

---

## 六、写作规范（内容侧，与视觉同等重要）

1. **标题必须是判断，不是名词。** 好：`时长不是越短越好，60 秒以上均播翻 3 倍`；坏：`时长分析`。
2. **每章导语一句话说结论**（`.sec-head p`），不写"本章将介绍…"。
3. **`.src` 行必写数据出处**：`数据 · 视频号助手后台实抓 2026-11-11 ~ 12-08，38 条`。
4. **表格里不放废话列**。每张表 ≤ 6 列；数字右对齐、单位统一、百分比保留 1 位。
5. **风险一律进 `.warn`，不用普通段落。** 视觉上必须让人停下来。
6. **行动清单必须可勾选、可交付、有验收标准**（`.check` 里每条：做什么 + 做到什么算完成）。
7. **全页只有 1–2 个 `.card.dark`**，都放该章最核心结论，滥用就失去重量。
8. **不写"数据表现不错"这类空话。** 每个判断后跟数字或作品名。
9. 中文引号用「」『』，HTML 里不要依赖 `&quot;`（转义易炸，见踩坑记录）。
10. 页面高度控制：逐条明细一律 `details` 折叠，首屏到页脚滚动距离尽量 < 15 屏。

---

## 七、交付流程（固定动作）

1. 按 `assets/report-shell.html` 复制骨架 → 填 `<title>`、hero、toc 锚点。
2. 按章节顺序把内容填进 `section`，组件从第四节表里挑。
3. 保存路径：`<工作区>/output/<request_id>/report/<账号名>-<报告类型>-<YYYYMMDD>.html`
4. **用 `present_files` 直接打开预览**（HTML 会进内置浏览器面板，无需起服务）。
5. 汇报时说明：单页 HTML、章节数、核心结论一句。

自检 5 条（出稿前必过）：
- [ ] `<style>` 里没有任何裸色值（除 `.chip`/`.tag` 等已定义的 #fff）
- [ ] 所有 `<h2>` 后第一个元素不是 `<h3>`（中间要有导语或卡片）
- [ ] 每个 `section` 有 `id` 且被 toc 锚点引用
- [ ] 每张数据表都有表头 `<th>`，最优行有 `tr.hl`
- [ ] 页脚有数据来源 + 阈值经验值声明 + 日期

---

## 八、踩坑记录

- **不要用 markdown 库转 HTML**，`html.escape` 会把中文引号变 `&quot;`，再进目录时二次转义成 `&amp;quot;`，预览里全是乱码。直接手写 HTML 片段最稳。
- **不要给 body 加 padding 后又给 section 加 margin**，会出现双倍空白，页面被拉长。
- **`-webkit-text-stroke` 在暗色模式下会消失**，所以 `.sec-num` 必须配 `color:transparent` + 描边，不能只靠颜色。
- **折叠 `details` 内的表格不要用 `tr.hl`**，黄底在窄列里会显得脏，改用 `.mini td.n` 数值加粗。
- `.toc-grid` 的 `1px gap + #333` 底色是"网格线"伪装的，别改成 `border`，否则间距会错。
