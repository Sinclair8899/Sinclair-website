"""Taipei EOD only. Preserve all weekly research inputs and timestamps."""
from datetime import date,timedelta
import json,sys
import update as u
from taiwan import collect_tw,is_open,calendar_update

def due(now, calendar):
 # now is Asia/Taipei. Determine the last close due even after a delayed job.
 day=now.date()
 if now.hour<16: day-=timedelta(days=1)
 for _ in range(32):
  if is_open(day,calendar): return day
  day-=timedelta(days=1)
 raise ValueError('No verified recent trading day')

def previous_session(day,calendar):
 day-=timedelta(days=1)
 for _ in range(32):
  if is_open(day,calendar):return day
  day-=timedelta(days=1)
 raise ValueError('No verified prior trading day')

def close_for(day,prev,calendar):
 # Keep the original licence and distribution checks. Only the month
 # selector changes; neither provider nor format can be overridden.
 def dated_get(key,url):
  if key=='11755.csv':
   url=url.replace('?response=',day.strftime('?date=%Y%m%d&response='))
  elif key=='11391.csv':
   url=url.replace('?response=','?date='+day.strftime('%Y/%m/%d').replace('/','%2F')+'&response=')
  return u.get(key,url)
 result=collect_tw(dated_get,day,prev,calendar)
 u.require(result['date']==day.isoformat(),'missing close for '+day.isoformat())
 u.require(result['boundary']==prev['boundary'],'missing trading session; retain prior edition')
 return result

def run(retry=False):
 u.require(json.loads((u.root/'assets/market_brief_status.json').read_text())['state']=='paused','old workflow must stay paused')
 today=u.now.date()
 p=u.R/'tw-history.json'
 payload=json.loads((u.R/'state.json').read_text())
 archive=json.loads(p.read_text())
 rows=archive['values']
 u.require(rows[-65:]==payload['data']['markets']['values'],'archive mismatch')
 calendar=archive['closed']
 target=due(u.now,calendar)
 if rows[-1][0]==target.strftime('%Y%m%d') and (retry or target!=today):
  print('Already current',target)
  return
 calendar=calendar_update(u.get,calendar)
 target=due(u.now,calendar)
 if target!=today and rows[-1][0]==target.strftime('%Y%m%d'):return
 prev=dict(payload['data']['markets'],values=rows)
 # If an entire last session was missed, recover it before loading
 # the new month. Keep both results in memory until all checks pass.
 last=date.fromisoformat(rows[-1][0])
 u.require(last<=target,'archive is ahead of target')
 if (last.year,last.month)!=(target.year,target.month):
  end=previous_session(target.replace(day=1),calendar)
  if last<end:prev=close_for(end,prev,calendar)
 current=close_for(target,prev,calendar)
 print('TWSE/TPEx',current['values'][-1],'history',len(current['values']))
 new={'closed':calendar,'values':current['values']}
 payload['data']['markets']=dict(current,values=current['values'][-65:])
 u.publish(payload)
 if new!=archive:
  tmp=p.with_suffix('.tmp')
  tmp.write_text(json.dumps(new,ensure_ascii=False,indent=1)+'\n')
  tmp.replace(p)
if __name__=='__main__':run('--retry' in sys.argv)
