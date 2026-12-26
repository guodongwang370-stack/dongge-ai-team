#!/usr/bin/env python3
"""Read configured Feishu sources; receipt is explicit opt-in after local archive."""
import argparse, datetime as dt, hashlib, json, sys
from pathlib import Path
from employee import Employee, TZ, now, require, save, lock

def collect(e, days=7):
    cfg=e.cfg.get('collection',{});end=now();start=(dt.datetime.now(TZ)-dt.timedelta(days=days)).replace(hour=0,minute=0,second=0,microsecond=0).isoformat()
    report={'start':start,'end':end,'at':now(),'channels':[]};out=e.root/'07 自动化/采集证据'/dt.datetime.now(TZ).strftime('%Y%m%d-%H%M%S');out.mkdir(parents=True,exist_ok=True)
    if cfg.get('minutes_enabled'):
        try:
            token=None;items=[]
            for page in range(100):
                args=['minutes','+search','--as','user','--start',start,'--end',end,'--page-size','30']
                if cfg.get('minutes_owner_me',True):args+=['--owner-ids','me']
                if token:args+=['--page-token',token]
                d=e.lark(args);save(out/f'minutes-page-{page}.json',d);items+=d['data'].get('items',[])
                if not d['data'].get('has_more'):break
                token=d['data'].get('page_token');require(token,'分页缺少游标')
            else:raise ValueError('达到分页上限，采集不完整')
            success=0;errors=[]
            for item in items:
                key=item['token']
                try:
                    d=e.lark(['minutes','+detail','--as','user','--minute-tokens',key,'--transcript','--output-dir',str(out/key)])
                    save(out/(key+'.json'),d);m=d['data']['minutes'][0];tp=Path(m['artifacts']['transcript_file']);text=tp.read_text(encoding='utf-8')
                    # A file can have metadata but no utterances. Do not claim full text by title alone.
                    spoken=bool(__import__('re').search(r'\d{2}:\d{2}:\d{2}.*\n\S',text))
                    e.ingest(dict(source_id=key,title=m['title'],category='飞书妙记',author='逐段发言人待核实；所有者不等于作者',original_time=text.splitlines()[0] if text else '未知',url=item.get('meta_data',{}).get('app_link','未知'),text=text,status='原文已读取' if spoken else '待核验有效转写'))
                    if spoken:success+=1
                except Exception as ex:errors.append({'id':key,'error':str(ex)})
            report['channels'].append(dict(channel='飞书妙记',listed=len(items),transcripts_with_utterances=success,errors=errors,coverage='近7天时间窗口；时间过滤不保证发现更早记录的修改'))
        except Exception as ex:report['channels'].append(dict(channel='飞书妙记',error=str(ex)))
    else:report['channels'].append(dict(channel='飞书妙记',status='未启用'))
    chats=list(cfg.get('chats',[]));inspiration=cfg.get('inspiration',{})
    if inspiration.get('chat_id'):chats.append(dict(chat_id=inspiration['chat_id'],name='灵感入口',category='日常灵感',inspiration=True))
    for chat in chats:
        try:
            cid=chat['chat_id'];d=e.lark(['im','+chat-messages-list','--as','user','--chat-id',cid,'--start',start,'--end',end,'--page-all','--page-limit','100','--no-reactions'])
            save(out/(cid+'.json'),d);require(d.get('meta',{}).get('pagination',{}).get('complete') is True,'群聊分页未完整')
            messages=d['data'].get('messages',[]);count=0;pending=0
            for m in messages:
                if m.get('deleted'):continue
                if chat.get('inspiration'):
                    require(inspiration.get('owner_open_id'),'灵感入口必须指定已核实本人ID')
                    if m.get('sender',{}).get('id')!=inspiration['owner_open_id']:continue
                text=m.get('content','');text=text if isinstance(text,str) else json.dumps(text,ensure_ascii=False)
                ready=m.get('msg_type') in ['text','post'];kind=None
                if chat.get('inspiration') and ready:
                    for label in ['本人佳作','对标参考']:
                        if text.startswith((label+'：',label+':')):kind=label;break
                if kind:e.learn(m['message_id'],kind,text.split('：',1)[-1] if '：' in text[:6] else text.split(':',1)[-1],m.get('sender',{}).get('name','未知') if kind=='本人佳作' else '未知')
                else:e.ingest(dict(source_id=m['message_id'],title=chat['name']+' '+m['message_id'],category=chat['category'],author=m.get('sender',{}).get('name','未知'),original_time=m.get('create_time','未知'),updated_at=m.get('update_time','未知'),url=m.get('message_app_link','未知'),text=text,status='原文已读取' if ready else '待解析附件'))
                count+=1;pending+=int(not ready)
                # Archive has been persisted before optional receipt.
                if chat.get('inspiration') and inspiration.get('receipt_enabled') and inspiration.get('receipt_authorization'):
                    mid=m['message_id']
                    if mid not in e.state['receipts']:
                        record={'status':'sending','at':now()};e.state['receipts'][mid]=record;e.persist()
                        try:
                            sent=e.lark(['im','+messages-reply','--as','bot','--message-id',mid,'--text','收到','--idempotency-key','receipt-'+hashlib.sha256(mid.encode()).hexdigest()[:35]])
                            record.update(status='sent',result=sent);e.persist()
                        except Exception:record['status']='needs_verification';e.persist()
            report['channels'].append(dict(channel=chat['name'],listed=len(messages),processed=count,unparsed_attachments=pending))
        except Exception as ex:report['channels'].append(dict(channel=chat.get('name','未知群'),error=str(ex)))
    report['channels'].append(dict(channel='Get笔记',status='由宿主连接器按references/connectors.md执行；本脚本不冒充已采集'))
    save(out/'report.json',report);print(json.dumps(report,ensure_ascii=False,indent=2));return report
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--root',required=True);p.add_argument('--days',type=int,default=7);a=p.parse_args()
    with lock(a.root):collect(Employee(a.root),a.days)
