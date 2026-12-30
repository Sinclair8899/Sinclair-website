"""Only public TWSE/TPEx open CSVs. Keep observations across monthly file resets."""
import csv,io,json,math
from datetime import date, timedelta
SOURCES={'11755':('https://www.twse.com.tw/indicesReport/MI_5MINS_HIST?response=open_data','收盤指數'),'11391':('https://www.tpex.org.tw/www/zh-tw/indexInfo/inx?response=data','收市')}
def collect_tw(get,today,previous=None):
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
 if old and max(old)<min(x) and max(old)[:6]!=end[:6]:
  # Current-month feed cannot fill the intervening prior-month sessions.
  # Keep an explicit boundary and never call a gapped comparison N trading days.
  boundary=min(x)
 else: boundary=(previous or {}).get('boundary',min(x))
 old.update({k:[x[k],y[k]] for k in x})
 return {'date':date.fromisoformat(end).isoformat(),'boundary':boundary,'values':[[k,*old[k]] for k in sorted(old)[-65:]]}
