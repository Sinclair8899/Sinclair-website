import json,unittest
from datetime import date
from taiwan import collect_tw,SOURCES
class Taiwan(unittest.TestCase):
 def setUp(self):
  self.x={}
  for i,(url,h) in SOURCES.items():
   self.x[i]=json.dumps({'result':{'datasetId':i,'license':'1','distribution':[{'resourceFormat':'CSV','resourceDownloadUrl':url}]}}).encode()
  self.x['11755.csv']='日期,收盤指數\n1151229,100\n1151230,110'.encode()
  self.x['11391.csv']='資料日期,收市\n20261229,100\n20261230,90'.encode()
 def calc(self,old=None):return collect_tw(lambda k,u:self.x[k],date(2027,1,5),old)
 def test_cross_month(self):
  old=self.calc();self.assertEqual(old['values'][-1],['20261230',110,90])
  self.x['11755.csv']='日期,收盤指數\n1160104,105'.encode()
  self.x['11391.csv']='資料日期,收市\n20270104,92'.encode()
  self.assertEqual(self.calc(old)['boundary'],'20270104')
 def test_mismatch(self):
  self.x['11391.csv']+=b'\n20261231,85'
  with self.assertRaises(ValueError):self.calc()
 def test_bad_licence(self):
  self.x['11755']=self.x['11755'].replace(b'"1"',b'"2"')
  with self.assertRaises(ValueError):self.calc()
 def test_duplicate(self):
  self.x['11755.csv']+=b'\n1151230,110'
  with self.assertRaises(ValueError):self.calc()
 def test_nan(self):
  self.x['11391.csv']=self.x['11391.csv'].replace(b',90',b',NaN')
  with self.assertRaises(ValueError):self.calc()
if __name__=='__main__':unittest.main()
