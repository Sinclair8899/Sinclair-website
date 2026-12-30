import unittest, tempfile, shutil, json
from pathlib import Path
from unittest.mock import patch
import update as u
class Tests(unittest.TestCase):
 def test_licence(self):
  with patch.object(u,'get',return_value=b'{"result":{"datasetId":6845,"license":"2"}}') as get:
   with self.assertRaises(ValueError): u.tw('6845')
   self.assertEqual(get.call_count,1)
 def test_substitution(self):
  with patch.object(u,'get',return_value=b'{"result":{"datasetId":6845,"license":"1","distribution":[{"resourceDownloadUrl":"https://example.org/"}]}}'):
   with self.assertRaises(ValueError): u.tw('6845')
 def test_missing(self):
  i=u.index(u.now.strftime('%Y%m'))
  with self.assertRaises(KeyError): u.recent({i:1,i-2:1},3)
 def test_persistence(self):
  with tempfile.TemporaryDirectory() as t:
   root=Path(t)
   files=['assets/market_brief_status.json','docs/market-brief/index.html','layouts/market-brief/list.html','research/state.json','research/view.html']
   for f in files:
    (root/f).parent.mkdir(parents=True,exist_ok=True)
    shutil.copy(u.root/f,root/f)
   def read():return [(root/f).read_bytes() for f in files]
   initial=read()
   original=json.loads(initial[3])
   data=original['data']
   with patch.object(u,'root',root), patch.object(u,'R',root/'research'),patch.object(u,'collect') as c,patch('taiwan.collect_tw',return_value=data['markets']):
    c.side_effect=TimeoutError()
    with self.assertRaises(TimeoutError):u.run()
    self.assertEqual(read(),initial)
    c.side_effect=None
    c.return_value={**data,'tw':{'date':'1990-01'}}
    with self.assertRaises(ValueError):u.run()
    self.assertEqual(read(),initial)
    c.return_value=data
    u.run()
    self.assertEqual(json.loads(read()[3])['changed'],original['changed'])
    self.assertEqual(read()[0],initial[0])
    self.assertEqual(read()[1].count(b'id="rm"'),1)
    prev=read();u.run();self.assertEqual(prev,read())
    (root/files[0]).write_text('{"state":"active"}')
    c.reset_mock()
    with self.assertRaises(ValueError):u.run()
    c.assert_not_called()
if __name__=='__main__':unittest.main()
