# 外部连接器与素材规范

## 支持级别
本地文件、状态、版本、差异、排期门禁可直接运行。飞书需要安装并登录lark-cli，账号具备对应群/妙记可见权限；本包不携带CLI二进制、账号会话或访问令牌。Get笔记优先用宿主已连接的官方工具；没有工具则报告未接入。不能用标题列表充当全文。

## 飞书
编辑config.json：collection.minutes_enabled、chats（name/chat_id/category）、inspiration（chat_id/owner_open_id）。运行scripts/collect_lark.py --root 工作区 --days 7。它以user读原文；图片/语音/附件未解析列待解析；不申请更高权限、不更新文档。
灵感入口仅接收本人ID。本人佳作：或对标参考：前缀进入风格库。若要回复“收到”，须配置receipt_enabled=true及当前授权文字；发送不明不自动重复回复。回执只代表存档，不代表转写或写作完成。
默认近7天窗口包含今天；日供由宿主再以原始时间筛选昨天。临时检索今天明确采用今天起止时刻。

## Get笔记
1. 调用list_notes(since_id="0")，后续cursor原样传入。增量结束条件：超过回查窗口且已见来源均未更新；如接口是创建时间排序，不能保证旧笔记修改覆盖，报告该限制。
2. 对候选调用get_note(id)，普通文字原文note.content；链接原文note.web_page.content；录音原文note.audio.original。note.content可能只是总结，须分开。
3. 整理为assets/source.example.json格式，employee.py ingest --file归档。不包含原文的卡片标待解析。不要下载有版权限制的媒体，也不自动转存外部附件。
4. 为当天报告记录检索范围、页数、全文成功数、空转写、权限和附件问题；不能把未接入写成无新增。

## 其他宿主接口
只要能返回同一JSON接口就可替代飞书CLI。输入适配器只读；发送适配器必须实现send、get-by-id、search、幂等键或同等去重，不能绕过确认、排期和正文核对。未实现读回时不得标记verified。

## 账号迁移
本包不携带任何真实群ID、open_id、app_id或令牌。`assets/config.template.json` 是脱敏模板，装机时把占位符换成你自己的 `chat_id` 与 `open_id`，另存为 `config.json`。不同租户的ID不可混用，换账号必须重新核实目标群。默认关闭推送和回执；新的宿主先完成一次授权与收件群确认，再填 `authorization` 并启用。凭证放宿主密钥库，不写入安装包、群消息或日志。
