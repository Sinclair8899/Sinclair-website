import json,unittest,tempfile,shutil
from pathlib import Path
from datetime import date,datetime
from unittest.mock import patch
import taiwan as tw, update as u, daily
class DailyTests(unittest.TestCase):
 def setUp(self):
  self.cal={'2026':['20261225'],'2027':['20270101','20270202','20270203','20270204','20270205','20270208','20270209','20270210']}
  self.x={}
  for i,(url,h) in tw.SOURCES.items():
   self.x[i]=json.dumps({'result':{'datasetId':i,'license':'1','distribution':[{'resourceFormat':'CSV','resourceDownloadUrl':url}]}}).encode()
  self.x['11755.csv']='日期,收盤指數\n1160104,105'.encode()
  self.x['11391.csv']='資料日期,收市\n20270104,92'.encode()
  self.old={'boundary':'20261201','values':[['202612%02d'%i,100,100] for i in range(1,32) if tw.is_open(date(2026,12,i),self.cal)]}
 def calc(self):
  return tw.collect_tw(lambda k,url:self.x[k],date(2027,1,4),self.old,self.cal)
 def test_full_window(self):
  a=self.calc()
  self.assertEqual(a['boundary'],'20261201')
  self.assertEqual(len(a['values']),23)
  self.assertEqual(a['values'][-2][0],'20261231')
  for n in (5,10,20):
   self.assertEqual(a['values'][-1-n][0],{5:'20261224',10:'20261217',20:'20261203'}[n])
 def test_missing_month_end(self):
  self.old['values'].pop()
  self.assertEqual(self.calc()['boundary'],'20270104')
 def test_long_history(self):
  from datetime import timedelta
  self.old['boundary']='20260901'
  self.old['values']=[[(date(2026,9,1)+timedelta(days=i)).strftime('%Y%m%d'),100,90] for i in range(91) if (date(2026,9,1)+timedelta(days=i)).weekday()<5]+self.old['values']
  self.assertGreater(len(self.calc()['values']),65)
 def test_holiday(self):
  # A routine holiday skips retrieval only if the last session is present.
  with tempfile.TemporaryDirectory() as d:
   dest=Path(d)
   (dest/'state.json').write_text(json.dumps({'data':{'markets':self.old}}))
   (dest/'tw-history.json').write_text(json.dumps({'values':self.old['values'],'closed':self.cal}))
   with patch.object(u,'R',dest),patch.object(u,'now',datetime(2027,1,1,16,15)),patch.object(u,'get') as f:
    daily.run()
    f.assert_not_called()
 def test_split(self):
  with tempfile.TemporaryDirectory() as tmp:
   dest=Path(tmp)
   for f in ['assets/market_brief_status.json','research/view.html','research/state.json','docs/market-brief/index.html','layouts/market-brief/list.html']:
    (dest/f).parent.mkdir(exist_ok=True,parents=True)
    shutil.copy(u.root/f,dest/f)
   state=dest/'research/state.json'
   x=json.loads(state.read_text())
   x['data']['markets']=dict(self.old,date='2026-12-31')
   state.write_text(json.dumps(x))
   archive=dest/'research/tw-history.json'
   archive.write_text(json.dumps(dict(closed=self.cal,values=self.old['values'])))
   with patch.object(u,'root',dest),patch.object(u,'R',dest/'research'),patch.object(u,'now',datetime(2027,1,4,16,15)),patch.object(daily,'calendar_update',return_value=self.cal),patch.object(u,'get',side_effect=lambda k,url:self.x[k]) as get,patch.object(u,'collect') as weekly:
    daily.run()
    weekly.assert_not_called()
    y=json.loads(state.read_text())
    self.assertEqual(y['data']['markets']['date'],'2027-01-04')
    x['data']['markets']=y['data']['markets']
    self.assertEqual(x,y)
    get.reset_mock()
    daily.run(True)
    get.assert_not_called()
    weekly.return_value={k:v for k,v in x['data'].items() if k!='markets'}
    u.run()
    get.assert_not_called()
    self.assertEqual(json.loads(state.read_text())['data']['markets'],x['data']['markets'])
if __name__=='__main__':unittest.main()

