# 时间轴字段

参考结构：`../assets/timeline-example.json`，属于示意数据，不能作为真实用户字幕或完整成片直接使用。它是本 skill 的项目中间格式，不声称其他渲染器原生支持。

- duration：剪后总秒数；size：[宽,高]；bilingual：默认true。
- subtitle_style：background=#FFD84D、foreground=#111111、opacity=1。只有用户明确另要求时设置 explicit_subtitle_override 并在验收报告记录依据。
- events：每项唯一id、type、start、end、anchor（text/time）、entry_seconds、exit_seconds；可加text、关键词、布局box和图标引用。box为相对画布归一化坐标x,y,w,h，实际渲染器负责边界、字形和遮挡检查。
- captions：每项唯一id、start、end、zh、en。字幕不可相互重叠；同一条的中文英文同步，共用事件起止时间。
- 七类event见motion-system.md；列表逐项建事件，每项单独语音锚点；数字对比多层揭示由渲染工程显式配置，不能只给一张静态卡。
- 剪切映射单独保存：source_path、source_in、source_out、output_in、output_out和删改理由。变速须记录倍率，输出时间重新映射。

执行 `python3 scripts/validate_timeline.py 项目/timeline.json`。检查时间合法、入退场能容纳、语音锚点、字幕双语字段及默认配色。不检查字体边界、动画轨迹、实际像素颜色、口型或音效，必须对渲染结果另验收。

## 品牌素材扩展

沿用现有事件类型，增加 asset_id、source_path、display_name、version，字段对应素材来源.json；placements起止时间使用剪后秒数。品牌身份、网址及成片可见性检查依 brand-assets.md 执行，内置校验器不会自动证明它们正确。

## 4K与音频记录

默认size和cover_size均[3840,2160]，竖屏[2160,3840]。audio记录source_gain_state、denoise、master_gain=2.0、master_gain_applied、master_gain_application_count及limiter。计划不预填处理成功；渲染完成后按真实执行次数和编码测量写回。显式用户画幅要求可采用其他4K比例，不能自行降为1080p。

## 三次个人标签

正式视频应有三个role=personal_identity事件，placement分别opening/middle/ending，记录placement_reason；每次稳定时长5–6秒，彼此不重叠，结束不越片尾。结构校验器只检时序，实际语义选点、出现次数和稳定时长需按identity-label.md另核验。示例为60秒布局示意，不是强制等距排布模板。
