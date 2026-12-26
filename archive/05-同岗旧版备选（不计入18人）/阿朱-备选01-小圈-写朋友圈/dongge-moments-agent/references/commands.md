# 命令与接入协议

以下命令在安装包根目录执行；把WORKSPACE替换为工作区真实绝对路径。Windows可用python代替python3，macOS/Linux用python3。脚本仅依赖Python 3.10+标准库。

```sh
python3 scripts/employee.py --root WORKSPACE init
python3 scripts/employee.py --root WORKSPACE doctor
python3 scripts/collect_lark.py --root WORKSPACE --days 7
python3 scripts/employee.py --root WORKSPACE ingest --file source.json
python3 scripts/employee.py --root WORKSPACE topics --date 2026-12-26 --file topics.json
python3 scripts/employee.py --root WORKSPACE select-board --date 2026-12-26
python3 scripts/employee.py --root WORKSPACE select --date 2026-12-26 --ids T01 --single --evidence '用户当前聊天确认的原话'
python3 scripts/employee.py --root WORKSPACE draft --date 2026-12-26 --topic T01 --file draft.txt --schedule '2026-12-26T09:30:00+08:00'
python3 scripts/employee.py --root WORKSPACE confirm --key 2026-12-26/V1 --evidence '用户说第1条改好了' --formatted formatted.txt
python3 scripts/employee.py --root WORKSPACE send --key 2026-12-26/V1
python3 scripts/employee.py --root WORKSPACE verify --key 2026-12-26/V1
python3 scripts/employee.py --root WORKSPACE published --key 2026-12-26/V1 --evidence '用户确认已手动发布微信'
python3 scripts/employee.py --root WORKSPACE status
```

选题JSON必须给真实的sources归档相对路径；工具校验原文存在。topic ID稳定不能换题，改角度会产生新指纹；已人工确认条目先保留。topics产生新看板版本但不删除旧勾选。没有新内容不生成新版本。
select-board读取用户实际勾选和每题“用户角度要求”。聊天选择用select；普通批量必须3个ID，只有用户明确一篇时用--single。不要为了绕门槛伪造evidence。

draft不生成文案：宿主先读写作方法和证据写draft.txt，脚本只保存与去重。常规第1/2/3篇采用配置的建议时间，但必须带明确日期和时区。无排期只归档不发送。修订既有稿件先备份至08 历史归档/时间戳/，保持V编号；人工定稿不能被AI初稿覆盖。

confirm始终保留审稿文件中的人工原文，不用发布整理版覆盖它。formatted.txt由宿主按语义分段、去重复生成，不新增事实。若无整理需求可不传；长文单段时工具会要求先分段。确认后的原稿/说明/AI稿变动会阻止发送，需再次确认。

脚本自动生成差异，但分析仍由模型完成：读取分析文件，引用AI和人工原句，区分事实增补、明确偏好、待验证观察；把分析状态改为已完成，规则更新前备份至08 历史归档或05 运营复盘/skill迭代记录。不能仅运行脚本就声称学会。

## 状态契约
07 自动化/state.json保存sources、topics、selections、drafts、sends、styles、receipts。
发送状态：sending → sent_pending_verification → verified；超时或异常 → needs_verification。再次send不会盲发，而是读回/搜索。查不到不能当作从未发送，停下核验；明确失败需要当前用户决定是否重试。成功后只有用户published指令可标微信发布。
所有CLI变更有进程锁和原子JSON落盘。崩溃留下锁时先确认进程已退出再手动移除，不自动抢锁。不同机器的两份状态文件不能互相去重；迁移需停止旧端并传递完整工作区。

## 风格样本
```sh
python3 scripts/employee.py --root WORKSPACE style --id sample-001 --kind 本人佳作 --file sample.txt --author 栋哥
```
宿主读references/style-learning.md，给每条非空样本生成学习记录，核对证据后更新state.styles对应status与record路径。按kind和内容哈希复用分析但保留来源记录；日文件中---分隔的样本须拆为独立样本，空白不计数。
