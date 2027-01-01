import unittest,json,shutil,tempfile
from datetime import datetime,date
from pathlib import Path
from unittest.mock import patch
import daily,update as u
class Delayed(unittest.TestCase):
 def test_midnight(self):
  for hour in [0,2]:
   self.assertEqual(daily.due(datetime(2027,1,1,hour,25),{'2027':['20270101'],'2026':[]}),date(2026,12,31))
 def test_monday(self):
  cal={'2027':['20270101'],'2026':[]}
  self.assertEqual(daily.due(datetime(2027,1,4,7),cal),date(2026,12,31))
  self.assertEqual(daily.due(datetime(2027,1,4,16,15),cal),date(2027,1,4))
 def test_unknown_year(self):
  with self.assertRaises(ValueError): daily.due(datetime(2028,1,3,17),{})
 def simulate(self,ready):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d)
   for f in ['assets/market_brief_status.json','research/tw-history.json','research/state.json','research/view.html','layouts/market-brief/list.html','docs/market-brief/index.html']:
    (root/f).parent.mkdir(parents=True,exist_ok=True);shutil.copy(u.root/f,root/f)
   path=root/'research/state.json'
   prev=json.loads(path.read_text())
   m=prev['data']['markets']
   m.update(date='2026-12-30',boundary='20261229',values=[['20261229',98,88],['20261230',99,89]])
   path.write_text(json.dumps(prev))
   (root/'research/tw-history.json').write_text(json.dumps(dict(closed={'2026':[], '2027':['20270101']},values=m['values'])))
   result=dict(m,date='2026-12-31',values=m['values']+[['20261231',100,90]]) if ready else m
   with patch.object(u,'root',root),patch.object(u,'R',root/'research'),patch.object(u,'now',datetime(2027,1,1,0,25)),patch.object(daily,'calendar_update',side_effect=lambda g,c:c),patch.object(daily,'collect_tw',return_value=result) as fetch:
    if ready:
     daily.run();daily.run(True);self.assertEqual(fetch.call_count,1)
     m.update(result);self.assertEqual(prev,json.loads(path.read_text()))
     self.assertEqual(json.loads((root/'research/tw-history.json').read_text())['values'][-1][0],'20261231')
     for f in ['layouts/market-brief/list.html','docs/market-brief/index.html']:self.assertIn('"date":"2026-12-31"',(root/f).read_text())
    else:
     with self.assertRaises(ValueError):daily.run(True)
     self.assertEqual(prev,json.loads(path.read_text()))
 def test_recover(self):self.simulate(True)
 def test_no_false_success(self):self.simulate(False)

 def test_month_end_source(self):
  urls=[]
  def fake(get,day,prev,calendar):
   from taiwan import SOURCES
   for k,(url,_) in SOURCES.items():get(k+'.csv',url)
   return dict(prev,date=day.isoformat())
  with patch.object(u,'get',side_effect=lambda k,url:urls.append(url)),patch.object(daily,'collect_tw',side_effect=fake):
   daily.close_for(date(2026,12,31),{'boundary':'20261201'}, {})
  self.assertIn('date=20261231&response=open_data',urls[0])
  self.assertIn('date=2026%2F12%2F31&response=data',urls[1])

 def test_month_rollover(self):
  self.assertEqual(daily.previous_session(date(2027,1,1),{'2026':[]}), date(2026,12,31))

 def test_recover_before_new_month(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d)
   (root/'state.json').write_text(json.dumps({'data':{'markets':{'boundary':'20261230','date':'2026-12-30','values':[['20261230',95,90]]}}}))
   archive=root/'tw-history.json'
   archive.write_text(json.dumps({'closed':{'2026':[],'2027':['20270101']},'values':[['20261230',95,90]]}))
   def add(day,prev,calendar):
    return dict(prev,date=day.isoformat(),values=prev['values']+[[day.strftime('%Y%m%d'),99,93]])
   with patch.object(u,'R',root),patch.object(u,'now',datetime(2027,1,4,17)),patch.object(daily,'calendar_update',side_effect=lambda get,c:c),patch.object(daily,'close_for',side_effect=add) as load,patch.object(u,'publish') as publish:
    daily.run()
    self.assertEqual([c.args[0] for c in load.call_args_list],[date(2026,12,31),date(2027,1,4)])
    publish.assert_called_once()
    self.assertEqual([x[0] for x in json.loads(archive.read_text())['values']],['20261230','20261231','20270104'])
