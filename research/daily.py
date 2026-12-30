"""Taipei EOD only. Preserve all weekly research inputs and timestamps."""
from pathlib import Path
from datetime import date
import json,sys
import update as u
from taiwan import collect_tw,is_open,calendar_update

def run(retry=False):
 u.require(json.loads((u.root/'assets/market_brief_status.json').read_text())['state']=='paused','old workflow must stay paused')
 today=u.now.date()
 p=u.R/'tw-history.json'
 payload=json.loads((u.R/'state.json').read_text())
 archive=json.loads(p.read_text())
 rows=archive['values']
 u.require(rows[-65:]==payload['data']['markets']['values'],'archive mismatch')
 calendar=archive['closed']
 if not is_open(today,calendar):
  print('TWSE closed',today)
  return
 if retry and rows[-1][0]==today.strftime('%Y%m%d'):
  print('Already current',today)
  return
 calendar=calendar_update(u.get,calendar)
 if not is_open(today,calendar):return
 prev=dict(payload['data']['markets'],values=rows)
 current=collect_tw(u.get,today,prev,calendar)
 u.require(current['date']==today.isoformat(),'closing files not yet current; retain prior edition')
 print('TWSE/TPEx',current['values'][-1],'history',len(current['values']))
 new={'closed':calendar,'values':current['values']}
 payload['data']['markets']=dict(current,values=current['values'][-65:])
 u.publish(payload)
 if new!=archive:
  tmp=p.with_suffix('.tmp')
  tmp.write_text(json.dumps(new,ensure_ascii=False,indent=1)+'\n')
  tmp.replace(p)
 if current['boundary']>prev['boundary']:
  print('::warning::Trading session missing. Comparison window shortened.')
if __name__=='__main__':run('--retry' in sys.argv)
