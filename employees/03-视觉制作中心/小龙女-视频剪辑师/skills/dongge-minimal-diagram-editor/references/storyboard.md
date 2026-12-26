# 分镜与工程交接契约

每个项目保存独立JSON或表格，含源文件、输出画布、字体实际路径、素材来源、剪切映射、字幕事件、语义分镜、封面与音轨策略。

每段字段：`id`、`source_start`、`source_end`、`output_start`、`output_end`、`spoken_text`、`subtitle_events`、`diagram_summary`、`objects`、`relationship`、`active_item`、`motion_events`、`screen_asset`、`evidence_status`。

- 时间全部以秒计，源片时间和输出时间显式区分；多段切片后重新映射字幕、动画与音效。
- subtitle_events包含start/end/text，忠实于剪后口播；图卡可概括。英文有独立translation字段与校对状态。
- motion_events包含target/start/duration/property/from/to/easing及“观察依据或校准建议”。
- 封面配置包含本人照片路径及确认来源、主副标题、3:4构图、视频适配、内嵌时长、是否平移音轨（默认否）。
- 没有取得的资源用缺项状态，不能写不存在的绝对路径冒充可用素材。
- 分镜计划与实际渲染验收分文件记录，避免计划被当成已完成。
