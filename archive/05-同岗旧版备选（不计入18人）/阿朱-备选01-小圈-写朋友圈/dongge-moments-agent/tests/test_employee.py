import unittest,tempfile,sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from employee import Employee,init,save,section
class Flow(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name)/'workspace';init(self.root);self.e=Employee(self.root)
  self.source=dict(source_id='a',title='真实练习素材',category='日常灵感',author='测试用户',original_time='2026-01-01',text='测试素材不是用户真实经历。')
 def tearDown(self):self.tmp.cleanup()
 def draft(self):
  v=self.e.ingest(self.source);items=[dict(id=f'T{i:02}',title=f'题目{i}',theme=f'主题{i}',angle='角度',sources=[v['path']],author='测试用户',original_time='2026-01-01') for i in range(1,4)]
  self.e.topics('2026-01-01',items);self.e.select('2026-01-01',['T01'],'测试用户明确单题',explicit_single=True)
  return self.e.draft('2026-01-01','T01','AI测试初稿','2026-01-01T12:30:00+08:00')
 def confirmed(self):
  v=self.draft();p=self.root/v['path'];p.write_text(p.read_text().replace('### 栋哥定稿\n\n\n','### 栋哥定稿\n\n人工定稿第一段。\n\n人工定稿第二段。\n'))
  c=self.e.confirm('2026-01-01/V1','测试用户确认');analysis=self.root/c['analysis_path'];analysis.write_text(analysis.read_text().replace('分析状态：待分析','分析状态：已完成'));return v,p
 def test_install_no_overwrite(self):
  with self.assertRaises(ValueError):init(self.root)
 def test_ingest_dedupe_and_update(self):
  a=self.e.ingest(self.source);b=self.e.ingest(self.source);self.assertEqual(a['path'],b['path']);self.e.ingest(dict(self.source,text='更新原文'));self.assertEqual(len(self.e.state['sources']),2)
 def test_device_attribution(self):
  with self.assertRaises(ValueError):self.e.ingest(dict(self.source,category='飞书录音豆'))
 def test_empty_not_usable(self):
  v=self.e.ingest(dict(self.source,text=''));self.assertEqual(v['status'],'待解析')
  with self.assertRaises(ValueError):self.e.topics('2026-01-01',[dict(id='T01',title='空题',theme='空',angle='空',sources=[v['path']],author='测试',original_time='未知')])
 def test_unselected_draft_blocked(self):
  with self.assertRaises(ValueError):self.e.draft('2026-01-01','T01','初稿')
 def test_batch_requires_three(self):
  self.draft()
  with self.assertRaises(ValueError):self.e.select('2026-01-01',['T01'],'随便确认')
 def test_draft_idempotent(self):
  v=self.draft();w=self.e.draft('2026-01-01','T01','再次写稿');self.assertEqual(v,w)
 def test_empty_final_blocked(self):
  self.draft()
  with self.assertRaises(ValueError):self.e.confirm('2026-01-01/V1','用户确认')
 def test_raw_preserved(self):
  v,p=self.confirmed();self.e.confirm('2026-01-01/V1','用户确认',formatted='仅作测试的整理稿。');self.assertIn('人工定稿第一段',section(p.read_text(),'栋哥定稿'))
 def test_change_after_confirm_blocked(self):
  v,p=self.confirmed();p.write_text(p.read_text().replace('人工定稿第一段','新修改'))
  with self.assertRaises(ValueError):self.e.check_final('2026-01-01/V1')
 def test_send_disabled(self):
  self.confirmed()
  with self.assertRaises(ValueError):self.e.send('2026-01-01/V1')
 def test_send_once_verified(self):
  self.confirmed();self.e.cfg['feishu']=dict(enabled=True,authorization='测试授权',target_chat_id='oc_test',app_id='app_test');calls=[]
  def fake(args,input_text=None):
   calls.append(args[1])
   if args[1]=='+messages-send':return {'ok':True,'data':{'message_id':'om_test'}}
   body=self.e.check_final('2026-01-01/V1')[2];return {'ok':True,'data':{'messages':[dict(message_id='om_test',chat_id='oc_test',content=body)]}}
  self.e.lark=fake;self.e.send('2026-01-01/V1');self.e.send('2026-01-01/V1');self.assertEqual(calls.count('+messages-send'),1)
 def test_ambiguous_send_never_blind_retry(self):
  self.confirmed();self.e.cfg['feishu']=dict(enabled=True,authorization='测试授权',target_chat_id='oc_test',app_id='app_test');calls=[]
  def fake(args,input_text=None):
   calls.append(args[1])
   if args[1]=='+messages-send':raise ValueError('网络超时')
   return {'ok':True,'meta':{'pagination':{'complete':True}},'data':{'messages':[]}}
  self.e.lark=fake
  for _ in range(2):
   with self.assertRaises(ValueError):self.e.send('2026-01-01/V1')
  self.assertEqual(calls.count('+messages-send'),1)
 def test_styles_separate(self):
  self.e.learn('a','本人佳作','测试样本','测试人');self.e.learn('b','对标参考','测试样本','外部');self.assertEqual(len(self.e.state['styles']),2)
 def test_comment_wrapped_human_text_stops(self):
  v=self.draft();p=self.root/v['path'];p.write_text(p.read_text().replace('### 栋哥定稿\n\n\n','### 栋哥定稿\n\n<!--人工内容-->\n'))
  with self.assertRaises(ValueError):self.e.confirm('2026-01-01/V1','用户确认')
if __name__=='__main__':unittest.main()
