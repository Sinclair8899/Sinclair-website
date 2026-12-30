"""Independent, fail-closed research refresh. Python 3.11+, standard library."""
import csv,io,json,math,re,zipfile,sys,os
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
from urllib.request import Request,build_opener,HTTPRedirectHandler
from urllib.parse import quote,urlsplit
from xml.etree import ElementTree
from collections import defaultdict
R=Path(__file__).resolve().parent
root=R.parent
now=datetime.now(ZoneInfo('Asia/Taipei'))
series={'cpi':'CUUR0000SA0','jobs':'CES0000000001','un':'LNS14000000','wage':'CES0500000003'}
products={'6845':'外銷訂單','16362':'電子產品','16361':'資訊通訊產品','88816':'機械','62442':'化學品','62443':'塑橡膠製品'}
urls={'nd':'https://ws.ndc.gov.tw/Download.ashx','6637':'https://ws.dgbas.gov.tw/001/Upload/461/relfile/11525/230038/mp0101a07.xml'}
for k,n in products.items():
 urls[k]='https://service.moea.gov.tw/EE520/opendata/'+('b.csv' if k=='6845' else '經濟部統計處_外銷訂單_'+n+'.csv')
class Fixed(HTTPRedirectHandler):
 def redirect_request(self,*a): raise ValueError('Unexpected redirect')
def get(key,u):
 with build_opener(Fixed()).open(Request(quote(u,safe=':/?=&%'),headers={'User-Agent':'SinclairHuang-ResearchMonitor/1.0'}),timeout=45) as response:
  b=response.read(12000001)
  if not 0<len(b)<=12000000: raise ValueError(key)
  return b
def require(ok,msg):
 if not ok: raise ValueError(msg)
def tw(k):
 i='6099' if k=='nd' else k
 j=json.loads(get(k,'https://data.gov.tw/api/v2/rest/dataset/'+i))['result']
 require(j['license']=='1' and str(j['datasetId'])==i,'review licence '+i)
 u=j['distribution'][0]['resourceDownloadUrl']
 require((u.split('?')[0] if k=='nd' else u)==urls[k],'resource changed '+k)
 return get(k+'.bin',u)
def rows(b): return csv.reader(io.StringIO(b.decode('utf-8-sig')))
def index(d):
 require(re.fullmatch(r'20\d\d(0[1-9]|1[0-2])',d),d)
 return int(d[:4])*12+int(d[4:])-1
def month(x):return f'{x//12}-{x%12+1:02d}'
def recent(a,count=14):
 last=max(a)
 require(0<=index(now.strftime('%Y%m'))-last<=4,'stale or future')
 v=[a[t] for t in range(last-count+1,last+1)]
 require(all(math.isfinite(x) and x>0 for x in v),'invalid number')
 return dict(date=month(last),values=v)
def collect():
 out={}
 for k,s in series.items():
  j=json.loads(get(k,'https://api.bls.gov/publicAPI/v1/timeseries/data/'+s))
  a=j['Results']['series'][0]
  require(j['status']=='REQUEST_SUCCEEDED' and a['seriesID']==s,s)
  out[k]=recent({index(x['year']+x['period'][1:]):float(x['value']) for x in a['data'] if x['period']!='M13' and x['value']!='-'},13 if k in ('wage','cpi') else 8)
 xml=ElementTree.fromstring(tw('6637'))
 out['tw']=recent({index(t.replace('M','')):float(r.findtext('總計_Total_百分比')) for r in xml if re.fullmatch('20[0-9]{2}M[0-9]{2}',t:=r.findtext('年月別_Year_and_month',''))},8)
 with zipfile.ZipFile(io.BytesIO(tw('nd'))) as z:
  name='景氣指標與燈號.csv'
  require(z.getinfo(name).file_size<3000000,name)
  a=list(rows(z.read(name)))
  for k,h in [('lead','領先指標不含趨勢指數'),('co','同時指標不含趨勢指數')]:
   n=a[0].index(h)
   out[k]=recent({index(r[0]):float(r[n]) for r in a[1:] if r and r[0].startswith('20') and r[n]!='-'},8)
 for k in products:
  a={}
  for r in list(rows(tw(k)))[1:]:
   if not r or not r[0].startswith('外銷訂單金額'):continue
   i=1 if k=='6845' else 2
   if r[i+2]!='百萬美元' or int(r[i][:3])<100:continue
   d=index(str(int(r[i])+191100))
   require(d not in a,k)
   a[d]=float(r[i+1])
  out[k]=recent(a,24)
 require(len({out[k]['date'] for k in products})==1,'mixed order months')
 for vals in zip(*(out[k]['values'] for k in products)):
  require(sum(vals[1:])<=vals[0],'inconsistent totals')
 data=get('ep','https://epoch.ai/data/notable_ai_models.csv')
 groups=defaultdict(set); peaks=defaultdict(float)
 for r in csv.DictReader(io.StringIO(data.decode('utf-8-sig'))):
  if not r['Training compute (FLOP)'] or not r['Publication date']:continue
  y=int(r['Publication date'][:4]);v=float(r['Training compute (FLOP)'])
  if not 2018<=y<now.year: continue
  require(math.isfinite(v) and v>0,'compute')
  peaks[y]=max(peaks[y],v)
  org=r['Organization'].strip()
  if v>=1e25 and org:groups[y].add(org)
 require(max(peaks)>=now.year-1 and len(groups[now.year-1])>0,'AI incomplete')
 out['ai']={'date':str(now.year-1),'values':[[y,round(math.log10(peaks[y]),3),len(groups[y])] for y in range(2018,now.year)]}
 return out
def run():
 status=root/'assets/market_brief_status.json'
 require(json.loads(status.read_text())['state']=='paused','price path not paused')
 data=collect()
 from taiwan import collect_tw
 state=R/'state.json'
 data["markets"]=collect_tw(get,now.date(),json.loads(state.read_text())["data"].get("markets") if state.exists() else None)
 print("Taiwan open data 11755 + 11391, latest common close:",data["markets"]["values"][-1])
 if state.exists():
  old=json.loads(state.read_text())
  for k,v in old['data'].items():
   if k=="markets":continue
   require(data[k]['date']>=v['date'],'period regression '+k)
 stamp=now.date().isoformat()
 payload=dict(checked=stamp,data=data)
 if state.exists() and old['data']==data:payload['changed']=old['changed']
 else:payload['changed']=stamp
 raw=json.dumps(payload,ensure_ascii=False,indent=1)
 page=root/'docs/market-brief/index.html'
 fragment=(R/'view.html').read_text().replace('@@JSON@@',json.dumps(payload,separators=(',',':')))
 require('@@' not in fragment and '{{' not in fragment,'unresolved template')
 doc=page.read_text()
 require(doc.count('<main class="main">')==1 and doc.count('</main>')==1,'shell changed')
 doc=doc.split('<main class="main">')[0]+'<main class="main">\n'+fragment+'</main>'+doc.split('</main>')[1]
 layout=root/'layouts/market-brief/list.html'
 s=layout.read_text()
 start='{{- if $paused }}'
 end='{{- else }}\n{{- $d := false }}'
 require(end in s and start in s,'layout changed')
 s=s.split(start)[0]+start+'\n'+fragment+end+s.split(end,1)[1]
 for f,b in [(page,doc),(layout,s),(state,raw)]:
  tmp=f.with_suffix('.tmp');tmp.write_text(b);tmp.replace(f)
 print('Verified',len(data),'research groups',stamp)
if __name__=='__main__':run()
