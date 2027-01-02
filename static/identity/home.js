const site='/',caseURL='research/ai-diagnosis-evidence-gates/'
let en=false,step=0,angle=0,choice=-1
const L=(x,y)=>en?y:x, ext=(url,label,c='')=>'<a target="_blank" rel="noopener noreferrer" class="'+c+'" href="'+(url.startsWith('https')?url:site+url)+'">'+label+'</a>',svg=(s,w=500,h=240)=>'<svg aria-hidden="true" viewBox="0 0 '+w+' '+h+'" preserveAspectRatio="xMidYMid slice">'+s+'</svg>',repeat=(n,fn)=>Array.from({length:n},(_,i)=>fn(i)).join('')
function coil(a=0){return '<g transform="rotate(24 250 235)">'+repeat(660,i=>{let t=i*.065+a,x=250+127*Math.cos(t),y=76+i*.48+37*Math.sin(t);return '<circle cx="'+x.toFixed(1)+'" cy="'+y.toFixed(1)+'" r="13" fill="#0b2c36" stroke="#77fddd" stroke-opacity="'+(.53+.43*Math.sin(t))+'" stroke-width=".9"/>'})+'</g>'}
function spring(){return '<svg viewBox="0 0 500 510" aria-hidden="true"><g stroke="#6ceacf" fill="none" opacity=".45"><circle cx="250" cy="235" r="212"/><path d="M250 0V464 M0 235H500" stroke-dasharray="4 7"/></g>'+coil(angle)+'</svg>'}
function fig(n){return svg(['<rect width="500" height="240" fill="#0b3744"/><g transform="translate(12 -120) rotate(53 250 235)">'+coil()+'</g>','<rect width="500" height="240" fill="#edddbf"/>'+repeat(56,i=>'<path d="M-20 '+(40+i*2.6)+' C180 '+(-170+i*6)+' 315 '+(420-i*7)+' 530 '+(95+i*2)+'" stroke="'+(i<26?'#ad5524':'#1e424b')+'" fill="none"/>'),'<rect width="500" height="240" fill="#10283f"/><g transform="translate(250 118) scale(1 .52) rotate(45)">'+repeat(33,i=>'<rect x="'+(-190+i*5)+'" y="'+(-190+i*5)+'" width="'+(380-i*10)+'" height="'+(380-i*10)+'" stroke="'+(i%5?'#84b8bd':'#ffd299')+'" fill="none" stroke-width="2"/>')+'</g>'][n])}
function decision(){return `<small>${L('決策練習　／　情境改寫','Decision exercise · adapted case')}</small><h3>${L('兩家零件商都沒提出異議，但訂單不能退。您會怎麼做？','Two suppliers raised no objections. The order is final. What would you do?')}</h3><div class="options">${[L('直接下單','Order now'),L('再問一家','Ask another supplier'),L('請技師看實車','Inspect the car')].map((a,i)=>`<button aria-pressed="${choice===i}" onclick="decide(${i})">${a}</button>`).join('')}</div><div id="feedback" aria-live="polite">${choice<0?'':feedback()}</div>`}
function feedback(){return '<p>'+[L('下單就承擔了買錯的成本。這台車實際裝的是鋼製螺旋彈簧，訂單裡卻有氣囊。','The order locks in the cost of a mistake. The car had steel coils, yet the order included air springs.'),L('再多一個意見，也可能沿用同一份型錄。請對方說明，哪項證據能確認這台車的配置？','A third opinion may rely on the same catalogue. Ask for evidence specific to this vehicle.'),L('現場確認能直接檢驗關鍵假設。這台車實際裝的是鋼製螺旋彈簧，足以叫停氣囊採購。','Direct inspection tests the assumption. The steel coils on this car were reason to stop the air spring purchase.')][choice]+'</p>'}
function decide(i){choice=i;document.querySelectorAll('.options button').forEach((b,j)=>b.setAttribute('aria-pressed',i===j));document.getElementById('feedback').innerHTML=feedback()}
function gates(){
let list=[
[L('確認設備配置','Equipment'),L('這台車實際裝的是哪種懸吊？','Which suspension is fitted to this car?'),L('下單前，紀錄中找不到現場確認後懸吊型式的證據。多個來源可能只是沿用同一個假設。','Several sources repeated the same assumption. The record did not establish an inspection before the order.')],
[L('確認觀察條件','Conditions'),L('檢查時，故障出現了嗎？','Was the fault present during testing?'),L('當下讀到正常的輪速，仍可能漏掉間歇性的訊號異常。','A normal wheel speed reading at one instant can miss an intermittent signal fault.')],
[L('區辨不同原因','Alternatives'),L('這項測試能排除哪個解釋？','Which explanation can this test rule out?'),L('更換模組前，要先分辨問題出在模組本身，還是上游傳進來的訊號。','Before replacing a module, distinguish a module fault from an upstream signal problem.')],
[L('授權採取行動','Authorization'),L('誰同意承擔無法退貨的風險？','Who accepts the risk of a nonreturnable order?'),L('「確認後才購買」這項條件，必須留在最後核准的採購清單上。','The condition to verify before buying needs to survive into the final purchase order.')],
[L('查核實際結果','Outcome'),L('多久沒有復發，才算修好？','How long should a repair hold?'),L('9 月 12 日宣布修復，9 月 23 日問題再現。應事先約定觀察期限和重啟調查的條件。','The fault returned on September 23 after a September 12 repair report. Define a follow-up period and reopening criteria.')]]
let [title,q,d]=list[step];return '<div class="tabs">'+repeat(5,i=>'<button aria-label="'+list[i][0]+'" aria-pressed="'+(step===i)+'" onclick="pick('+i+')">0'+(i+1)+'</button>')+'</div><div aria-live="polite"><small>'+title+'</small><h3>'+q+'</h3><p>'+d+'</p></div>'}
function pick(i){step=i;document.querySelector('.panel').innerHTML=gates();document.querySelectorAll('.tabs button')[i].focus({preventScroll:true})}

let closeLine=''
function quoteLine(){return closeLine||L('台股收盤與總體研究指標','Taiwan market close and macro indicators')}
function rotateSpring(el){angle+=1.4;el.previousElementSibling.outerHTML=spring()}
function front(){
const money=en?'blog/2026-07-03-the-ai-capex-money-map-v02-america-spends-who-actually-keeps/':'blog/2026-07-03-ai-capex-money-map-v02-zh/'
const go=(u,t,c)=>'<a class="'+c+'" href="'+u+'">'+t+'</a>'
const hero=`<div class="hero" id="lead"><div class="wrap"><article>
<div class="by"><strong>${L('黃柏松','Sinclair Huang')}</strong><span>${L('Sinclair Huang','黃柏松')}</span></div>
<div class="role">${L('獨立研究者｜大學兼任副教授','Independent Researcher · Adjunct Associate Professor')}</div>
<h1>${L('一家企業，<br>憑什麼能長久<br>保持競爭力？','What keeps a<br>company competitive<br>over time?')}</h1>
<p>${L('從財務長到總經理，三十多年來，我評估新技術時總會先問一句「客戶為什麼願意付錢？」現在我研究 AI 如何改變產品、成本與競爭優勢。','As a CFO and general manager, I learned to ask why customers would pay. After three decades in industry, I study how AI and other technologies change products, costs and competitive advantage.')}</p>
<div class="buttons"><a class="cta" href="#research">${L('閱讀代表研究','Selected research')}<span>↓</span></a><a href="#decisions" class="link">${L('體驗經營決策','Try a decision')}　↓</a></div></article></div><div class="art"></div></div>`
const head=(tag,title,u,action)=>'<div class="heading"><div><small>'+tag+'</small><h2>'+title+'</h2></div>'+go('/'+u,action+' →','link')+'</div>'
const cards=[
 [2,L('產品','Product'),L('如果明天換了供應商，客戶會失去什麼？','What would a customer lose by switching suppliers tomorrow?'),L('換掉一家先進封裝供應商，材料、製程與良率可能得重新驗證。這段時間，客戶等得起嗎？','A change in advanced packaging may require requalifying materials, processes and yields. Can the customer afford the delay?'),'/research/semiconductors/',L('HBM 與先進封裝','HBM and advanced packaging')],
 [1,L('資本','Capital'),L('客戶多花了一塊錢，最後誰留得住？','Who keeps the next dollar of customer spending?'),L('雲端大廠追加訂單，有人多了毛利，有人得先墊錢蓋廠。訂單要持續多久，這筆投資才划算？','More cloud orders mean margin for some suppliers and a new factory to finance for others. How long must demand last?'),'/'+money,L('AI Capex 錢流地圖','AI Capex Money Map')],
 [0,L('證據','Evidence'),L('什麼證據會讓我改變判斷？','What evidence would change my mind?'),L('幾個人都同意，可能只因沿用同一個假設。下單前，誰看過車上實際裝的零件？','Several people can agree because they share one assumption. Before we place a binding order, who checked the part on the car?'),'/'+caseURL,L('BMW X6 與 AI 判斷','BMW X6 and AI · Chinese')]]
const research='<section id="questions"><div id="research">'+head('Selected research',L('做決定前，我會追問','Before I decide'),'research/',L('研究索引','Research index'))+
 '<div class="grid" id="idea">'+cards.map(([art,k,t,p,u,label],i)=>go(u,'<small>0'+(i+1)+'　/　'+k+'</small><h3>'+t+'</h3><p>'+p+'</p><figure>'+fig(art)+'</figure><span class="link">'+label+' →</span>','card')).join('')+'</div></div></section>'
const scenarios=[
 ['01',L('經營決策 · 約 3 分鐘','Operations · 3 min'),L('大客戶延後拉貨，還要把帳期從 60 天延到 90 天。您會批准嗎？','A customer delays delivery and wants 90 days to pay instead of 60. Would you agree?'),L('試著調整採購與付款條件，看看接下來 13 週的現金、供應和客戶關係。這是虛構情境，以規則試算與示範呈現。','Compare cash, supply and customer relationships over 13 weeks in a fictional, rules-based simulation.'),'https://lab.sinclairhuang.org/decision-lab/case-boss',L('3 分鐘當老闆','Try the exercise · Chinese')],
 ['02',L('技術投資 · 歷史回放','Technology · Historical case'),L('設備達標，現在就該投資量產嗎？','The tool meets its target. Is it time to scale?'),L('從 ASML 的設備測試、三星投片到台積電客戶產品上市，三家公司的公告各能證明什麼？','Compare evidence from three companies at different stages of EUV adoption. A tool test, wafer starts and a product launch answer different questions.'),'https://lab.sinclairhuang.org/research/technology-transitions/euv/',L('回看 EUV 商用歷程','Explore EUV adoption · Chinese')]]
const decisions='<section id="decisions">'+head('Sinclair AI Lab',L('如果由您決定','Your decision'),'research/ai-infrastructure/',L('延伸閱讀 · AI 基礎設施','Related research · AI infrastructure'))+
 '<div class="scenarios">'+scenarios.map(([n,k,q,p,u,label])=>'<article><small>'+n+'　/　'+k+'</small><h3>'+q+'</h3><p>'+p+'</p>'+ext(u,label+' ↗','link')+'</article>').join('')+
 '</div><a class="link practice-next" href="#case">'+L('03　採購決策 · 試做下方的 BMW 案例 ↓','03　Procurement · Try the BMW case ↓')+'</a></section>'
let test='<section class="split" id="case"><div><small>Field notes　/　BMW X6</small><h2>'+L('從證據到行動','From evidence to action')+'</h2><p>'+L('先選擇您會怎麼做，再逐一檢視五個關卡。這套設計來自單一案例，實際成效仍待驗證。','Make a choice, then explore the five checks. This framework comes from one case and awaits field validation.')+'</p>'+ext(caseURL,L('閱讀完整案例 ↗','Case study in Chinese ↗'),'link')+'<figure class="spring">'+spring()+'<button onclick="rotateSpring(this)">↻ '+L('旋轉彈簧示意圖','Rotate illustration')+'</button></figure></div><div class="practice">'+decision()+'<div class="panel">'+gates()+'</div></div></section>'
const notes=[
 L('同一筆雲端投資，如何分清營收、毛利與供應商自己的投資？','Separate revenue, margin and supplier investment.'),
 L('哪些企業的議價能力，可以從客戶預付款與重新認證的成本看出來？','Where do customer prepayments and qualification costs reveal bargaining power?'),
 L('在 AI 新藥研發授權或融資之前，專利引用的速度有何變化？','How do patent citations change before licensing or financing in AI drug discovery?'),
 L('同樣一次科學引用，市場給不同生技公司的評價為何相差這麼大？','Why does the market value a scientific citation differently across biopharma companies?'),
 L('專利件數之外，還能用哪些線索判斷創新價值？','What can patent quality tell us beyond a simple count?')]
let writing='<section id="writing">'+head('Writing',L('論文與產業筆記','Papers & field notes'),'writing/',L('全部文章','All writing'))+[
[money,L('中文 · Essay','English · Essay'),L('AI Capex 錢流地圖 v0.2｜美國出錢，誰真的收得到毛利？','The AI Capex Money Map v0.2')],
['https://ssrn.com/abstract=6504361','SSRN','The Architecture of Leverage: Competitive Moats in the AI Compute Supply Chain'],['https://ssrn.com/abstract=6487218','SSRN','Patent Topology as a Leading Indicator of AI Drug Discovery Asset Valuation'],['https://ssrn.com/abstract=6468118','SSRN','The Innovation Premium Multiplier: How Markets Price Scientific Knowledge in Global Biopharma'],['https://doi.org/10.5281/zenodo.18437953','Zenodo','Patent Quality vs. Quantity in the Intangible Economy']].map(([u,k,t],i)=>ext(u,'<small>'+k+'</small><span>'+t+'<span class="note">'+notes[i]+'</span></span>','paper')).join('')+
 '<div class="more">'+go('/publications/',L('研究發表與版本 →','Publications and versions →'),'link')+go('/writing/#subscribe',L('訂閱新作 →','Subscribe →'),'link')+'</div></section>'
let band='<div id="brief" class="band"><article id="market"><small>Market Brief</small><h2>'+L('研究 × 市場觀察','Markets & research')+'</h2><p>'+quoteLine()+'</p>'+go('/market-brief/',L('閱讀市場觀察 →','Market Brief →'),'link')+'</article><article id="lab"><small>Sinclair Lab</small><h2>'+L('把假設放進實驗','Test an assumption')+'</h2><p>'+L('從一個關鍵假設開始，想想哪一項觀察會改變原先的判斷。','Start with a key assumption. Which observation would change your judgment?')+'</p>'+go('https://lab.sinclairhuang.org/',L('前往實驗室 →','Visit Lab →'),'link')+'</article></div>'
const about=`<section id="about" class="eAuthor">
<img src="/images/sinclair-photo.PNG" alt="${L('黃柏松','Sinclair Huang')}" width="1024" height="1024" loading="lazy" decoding="async">
<div><small>About the author</small><h2>${L('黃柏松','Sinclair Huang')}</h2>
<div class="credentials">${L('獨立研究者｜大學兼任副教授','Independent Researcher · Adjunct Associate Professor')}<br>HEC Liège · EDBA</div></div>
<div><p>${L('我曾在製藥、電子科技與碳黑產業工作，歷任上市公司財務長、執行副總與總經理。決定下一筆資金要投在哪項產品時，我常先問業務、工程與製造團隊，客戶承諾了什麼，還有哪些條件沒有驗證。','My career spans pharmaceuticals, electronics and carbon black. As CFO, executive vice president and general manager at listed companies, I worked with sales, engineering and manufacturing teams to test customer commitments before investing.')}</p>
<p>${L('現在我教授財務管理，研究企業競爭力與技術創新，並把經營上的取捨做成可以動手試的案例。','I now teach financial management, research industrial competitiveness and innovation, and build interactive business cases.')}</p>
<div class="more"><a class="link" href="/about/">${L('完整經歷','Profile')} →</a><a class="link" href="/advisory/">${L('策略參與與合作','Strategic engagement')} →</a></div></div></section>`
const contact=`<section class="dialogue"><div><small>Strategic engagement</small><h2>${L('您正在評估哪一項投入？','What investment are you weighing?')}</h2>
<p>${L('客戶已同意試用，現在值得擴產嗎？您可以從這樣的決定談起，先提供不涉及機密的背景。','Start with a decision. A customer agreed to a trial. Is that enough to expand capacity? Share only non-confidential context.')}</p></div>
<a class="cta" href="/advisory/#start">${L('開始對話','Start a conversation')} →</a></section>`
return hero+'<div class="wrap">'+research+decisions+test+about+writing+band+contact+'</div>'
}
function showLanguage(next){en=next;let block=document.getElementById('eHome');block.lang=en?'en':'zh-Hant';const latest=document.getElementById('latest')
 block.innerHTML=front()
 if(latest)block.querySelector('#brief').before(latest)
 paintClose()
 renderLatestNews()}
function paintClose(){
 if(!last)return
 let fmt=x=>x.toLocaleString('en-US',{minimumFractionDigits:2,maximumFractionDigits:2})
 closeLine=last.date+L(' 收盤',' close')+'<br>'+L('加權 ','TAIEX ')+fmt(last.tw)+'　·　'+L('櫃買 ','TPEx ')+fmt(last.otc)
 document.querySelector('#market p').innerHTML=closeLine
 stamp('latest-market',last.date)
}
let last=null,timeRead=0,edition=null,latestGuide=null,failedNews=false
function stamp(id,date){
 const row=document.getElementById(id)
 if(!row)return
 const t=row.querySelector('time')
 t.dateTime=date
 t.textContent=date.replaceAll('-','.')
}
function renderLatestNews(){
 const row=document.querySelector('#latest-news span')
 if(!row)return
 if(!edition){
  if(failedNews)row.textContent=L('暫時無法取得日期，前往新聞頁查看','Date unavailable · Open the news page')
  return
 }
 const {date,hm,total}=edition
 stamp('latest-news',date)
 const today=new Date(Date.now()+8*3600000).toISOString().slice(0,10)
 const label=today===date?L('今日','Today · '):L('本期','Latest · ')
 row.textContent=total?label+L('精選 '+total+' 則',''+total+' stories')+L('　·　台北時間 ',' · Taipei ')+hm:L('本期未選出符合條件的新聞','No qualifying stories this edition')
 if(failedNews)row.textContent+=L('（上次取得）',' (last available)')
 const note=document.getElementById('latest-note')
 if(latestGuide&&note&&latestGuide.date>=note.querySelector('time').dateTime){
  stamp('latest-note',latestGuide.date)
  note.href='/news/#brief-'+latestGuide.date
  note.querySelector('span').textContent=latestGuide.headline
 }
}
let newsPending=false,newsRead=0
async function refreshLatest(){
 const section=document.getElementById('latest')
 if(!section||newsPending||Date.now()-newsRead<60000)return
 newsPending=true;newsRead=Date.now()
 try{
  const r=await fetch(section.dataset.feed,{cache:'no-store',credentials:'omit',referrerPolicy:'no-referrer',signal:AbortSignal.timeout(15000)})
  if(!r.ok)throw Error('feed')
  const a=await r.json(),d=a.days[0]
  if(a.schema_version!==1||!Array.isArray(a.days)||!d||!Array.isArray(d.categories)||!['published','empty'].includes(d.status))throw Error('edition')
  const taipei=new Date(Date.parse(d.generated_utc)+8*3600000).toISOString()
  const total=d.categories.reduce((n,c)=>n+(Array.isArray(c.items)?c.items.length:NaN),0)
  if(taipei.slice(0,10)!==d.date||!Number.isFinite(total)||(total===0)!==(d.status==='empty')||(edition&&d.date<edition.date))throw Error('date')
  edition={date:d.date,hm:taipei.slice(11,16),total}
  const guide=a.readings?.[0]
  if(guide&&[guide.body,guide.fact,guide.watch,guide.source,guide.url].every(t=>typeof t==='string'&&t)&&guide.url.startsWith('https://')&&/^\d{4}-\d{2}-\d{2}$/.test(guide.date)&&guide.date<=d.date&&typeof guide.headline==='string'&&guide.headline.length<=48)latestGuide=guide
  failedNews=false
 }catch{failedNews=true}
 finally{newsPending=false;renderLatestNews()}
}
refreshLatest()
async function refreshClose(){
 if(Date.now()-timeRead<60000)return
 timeRead=Date.now()
 try{
 const res=await fetch('/market-brief/',{cache:'no-store',credentials:'omit'})
 if(!res.ok)return
 const m=(await res.text()).match(/const snapshot=(\{[^\n]+\});/)
 const item=JSON.parse(m[1]).data.markets,[d,tw,otc]=item.values.at(-1)
 if(!/^\d{4}-\d{2}-\d{2}$/.test(item.date)||d!==item.date.replaceAll('-','')||!Number.isFinite(tw)||!Number.isFinite(otc)||last&&last.date>item.date)return
 last={date:item.date,tw,otc};paintClose()
 }catch{}
}
refreshClose()
function refreshVisible(){if(!document.hidden){refreshClose();refreshLatest();renderLatestNews()}}
document.addEventListener('visibilitychange',refreshVisible)
setInterval(refreshVisible,300000)
