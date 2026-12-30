"""Only public TWSE/TPEx open CSVs. Keep observations across monthly file resets."""
import csv,io,json,math
from datetime import date, timedelta
SOURCES={'11755':('https://www.twse.com.tw/indicesReport/MI_5MINS_HIST?response=open_data','收盤指數'),'11391':('https://www.tpex.org.tw/www/zh-tw/indexInfo/inx?response=data','收市')}
def collect_tw(get,today,previous=None,calendar=None):
 pairs=[]
 for k,(url,head) in SOURCES.items():
  m=json.loads(get(k,'https://data.gov.tw/api/v2/rest/dataset/'+k))['result']
  if str(m['datasetId'])!=k or m['license']!='1' or not any(r['resourceDownloadUrl']==url and r['resourceFormat']=='CSV' for r in m['distribution']): raise ValueError('review Taiwan licence or source '+k)
  rows=csv.DictReader(io.StringIO(get(k+'.csv',url).decode('utf-8-sig')))
  a={}
  for row in rows:
   t=row['日期' if k=='11755' else '資料日期'].strip().replace('/','').replace('-','')
   if len(t)==7:t=str(int(t[:3])+1911)+t[3:]
   dt=date.fromisoformat(t)
   if len(t)!=8:raise ValueError("unexpected date format")
   val=float(row[head].replace(',',''))
   if not math.isfinite(val) or not 0<val or dt>today or t in a:raise ValueError('invalid index data')
   a[t]=val
  if not a:raise ValueError('empty index file')
  pairs.append(a)
 x,y=pairs
 if x.keys()!=y.keys():raise ValueError('exchange dates differ')
 end=max(x)
 if (today-date.fromisoformat(end)).days>14:raise ValueError('stale close')
 old={r[0]:r[1:] for r in (previous or {}).get('values',[])}
 if old and max(old)>end:raise ValueError('date regression')
 if any(t not in x for t in old if min(x)<=t<=end):raise ValueError('missing prior observation')
 old.update({k:[x[k],y[k]] for k in x})
 keys=sorted(old)
 boundary=(previous or {}).get('boundary',keys[0])
 for left,right in zip(keys,keys[1:]):
  if right<=boundary: continue
  if calendar is None:
   if left[:6]!=right[:6]:boundary=right
   continue
  cursor=date.fromisoformat(left)+timedelta(days=1)
  while cursor<date.fromisoformat(right):
   if is_open(cursor,calendar):
    boundary=right
    break
   cursor+=timedelta(days=1)
 return {'date':date.fromisoformat(end).isoformat(),'boundary':boundary,'values':[[k,*old[k]] for k in keys]}

def is_open(day,cal):
 if day.weekday()>4:return False
 year=str(day.year)
 if year not in cal:raise ValueError('No verified TWSE calendar for '+year)
 return day.strftime('%Y%m%d') not in cal[year]

CAL_URL='https://www.twse.com.tw/holidaySchedule/holidaySchedule?response=open_data'
def calendar_update(get,cal):
 meta=json.loads(get('11761','https://data.gov.tw/api/v2/rest/dataset/11761'))['result']
 if str(meta['datasetId'])!='11761' or meta['license']!='1' or not any(r['resourceDownloadUrl']==CAL_URL and r['resourceFormat']=='CSV' for r in meta['distribution']):
  raise ValueError('review TWSE calendar licence or source')
 closed=set();years=set()
 for r in csv.DictReader(io.StringIO(get('11761.csv',CAL_URL).decode('utf-8-sig'))):
  t=r['日期'].strip().replace('/','').replace('-','')
  if len(t)==7:t=str(int(t[:3])+1911)+t[3:]
  dt=date.fromisoformat(t)
  years.add(str(dt.year))
  if not any(w in r['名稱'] for w in ('開始交易日','最後交易日')):closed.add(t)
 if len(years)!=1 or not 8<=len(closed)<=50:raise ValueError('bad TWSE calendar')
 return {**cal,years.pop():sorted(closed)}
