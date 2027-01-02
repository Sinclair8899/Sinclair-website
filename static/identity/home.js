const site='/',caseURL='research/ai-diagnosis-evidence-gates/',money='blog/2026-07-03-ai-capex-money-map-v02-zh/'
let en=false,step=0,angle=0,lens=0,choice=-1
const L=(x,y)=>en?y:x, ext=(url,label,c='')=>'<a target="_blank" rel="noopener noreferrer" class="'+c+'" href="'+(url.startsWith('https')?url:site+url)+'">'+label+'</a>',svg=(s,w=500,h=240)=>'<svg aria-hidden="true" viewBox="0 0 '+w+' '+h+'" preserveAspectRatio="xMidYMid slice">'+s+'</svg>',repeat=(n,fn)=>Array.from({length:n},(_,i)=>fn(i)).join('')
function coil(a=0){return '<g transform="rotate(24 250 235)">'+repeat(660,i=>{let t=i*.065+a,x=250+127*Math.cos(t),y=76+i*.48+37*Math.sin(t);return '<circle cx="'+x.toFixed(1)+'" cy="'+y.toFixed(1)+'" r="13" fill="#0b2c36" stroke="#77fddd" stroke-opacity="'+(.53+.43*Math.sin(t))+'" stroke-width=".9"/>'})+'</g>'}
function spring(){return '<svg viewBox="0 0 500 510" aria-hidden="true"><g stroke="#6ceacf" fill="none" opacity=".45"><circle cx="250" cy="235" r="212"/><path d="M250 0V464 M0 235H500" stroke-dasharray="4 7"/></g>'+coil(angle)+'</svg>'}
function fig(n){return svg(['<rect width="500" height="240" fill="#0b3744"/><g transform="translate(12 -120) rotate(53 250 235)">'+coil()+'</g>','<rect width="500" height="240" fill="#edddbf"/>'+repeat(56,i=>'<path d="M-20 '+(40+i*2.6)+' C180 '+(-170+i*6)+' 315 '+(420-i*7)+' 530 '+(95+i*2)+'" stroke="'+(i<26?'#ad5524':'#1e424b')+'" fill="none"/>'),'<rect width="500" height="240" fill="#10283f"/><g transform="translate(250 118) scale(1 .52) rotate(45)">'+repeat(33,i=>'<rect x="'+(-190+i*5)+'" y="'+(-190+i*5)+'" width="'+(380-i*10)+'" height="'+(380-i*10)+'" stroke="'+(i%5?'#84b8bd':'#ffd299')+'" fill="none" stroke-width="2"/>')+'</g>'][n])}
function idea(){
const [q,p,link,u]=[
[L('如果明天換了供應商，<br>客戶會失去什麼？','What would a customer lose by switching suppliers tomorrow?'),L('假如答案只是「得重新談價錢」，我會懷疑這項優勢能維持多久。拿先進封裝來說，我更想知道，換掉一家供應商，還有哪些材料、製程與良率需要重新驗證？','If the only inconvenience is negotiating a new price, I question how long the advantage will last. In advanced packaging, which materials, processes and yields would need to be qualified again?'),L('讀 HBM 與先進封裝','Explore advanced packaging'),'research/semiconductors/'],
[L('客戶多花了一塊錢，最後誰留得住？','Who keeps the next dollar of customer spending?'),L('看見雲端大廠擴大投資，我會沿著訂單往下追。哪一家只多了營收？哪一家多了毛利？如果還要先蓋一座廠，這筆生意又要做多久才值得？','When cloud providers increase investment, I follow the orders. Who gains revenue? Who earns more gross profit? If a supplier first has to build a plant, how long must those orders last?'),L('讀 AI Capex 錢流地圖','Read the money map in Chinese'),money],
[L('什麼證據會讓我改變判斷？','What evidence would change my mind?'),L('幾個人都同意，可能只是沿用了同一個假設。一次修車的經驗讓我回頭檢查，在一筆不能退貨的訂單送出之前，究竟有誰看過車上裝的是什麼？','Several people can agree because they all inherited the same assumption. A repair forced me to ask who had actually checked the car before a nonreturnable order was placed.'),L('試做一次採購決策','Try the purchase decision'),'#case']][lens]
return '<h3>'+q+'</h3><div><p>'+p+'</p>'+(u[0]==='#'?'<a class="link" href="#case">'+link+' ↓</a>':ext(u,link+' ↗','link'))+'</div>'}
function showLens(i){lens=i;document.querySelectorAll('.lenses button').forEach((b,j)=>b.setAttribute('aria-pressed',i===j));document.querySelector('#idea').innerHTML=idea()}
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
const go=(u,t,c)=>'<a class="'+c+'" href="'+u+'">'+t+'</a>'
let hero=`<div class="hero" id="lead"><div class="wrap"><article>
<div class="by"><strong>${L('黃柏松','Sinclair Huang')}</strong><span>${L('Sinclair Huang','黃柏松')}</span></div>
<h1>${L('一家企業，<br>憑什麼能長久<br>保持競爭力？','What keeps a<br>company competitive<br>over time?')}</h1>
<p>${L('從財務長到總經理，三十多年的經營經驗，讓我在評估一項新技術時，總會先問：客戶為什麼願意為它付錢？','After three decades in executive roles, including CFO and general manager, I still start with one question about a new technology. Why would a customer pay for it?')}</p>
<div class="buttons"><a class="cta" href="#questions">${L('我的思考方式','How I think')}<span>↓</span></a><a href="/about/" class="link">${L('關於我','About me')}　→</a></div></article></div><div class="art"></div></div>`
let cards=[
[caseURL,'Physical AI',L('AI 說得有道理，何時才足以讓我們採取行動？','When is an AI explanation enough to act on?'),L('從 BMW X6 維修現場，追蹤一句「如果確認」如何消失在採購流程裡。','Follow a missing condition from an AI conversation to a BMW repair order.')],
['research/ai-infrastructure/','AI Infrastructure',L('算力有了，AI 還缺什麼？','AI Needs a Place to Land'),L('電力、散熱、整合與驗證，決定買來的算力何時真正能用。','Power, cooling, integration and verification determine when computing capacity can be put to work.')],
['research/semiconductors/','Semiconductors',L('HBM 與 CoWoS，誰掌握難以複製的製造能力？','Where does manufacturing leverage reside?'),L('從高頻寬記憶體到先進封裝，拆解晶片設計背後的製造限制。','Explore how memory and advanced packaging constrain the supply of AI chips.')]]
let head=(tag,title,u,action)=>'<div class="heading"><div><small>'+tag+'</small><h2>'+title+'</h2></div>'+ext(u,action+' ↗','link')+'</div>'
let research='<section id="research">'+head('Selected research',L('精選研究','Research themes'),'research/',L('研究索引','Research index'))+'<div class="grid">'+cards.map(([u,k,t,p],i)=>ext(u,'<figure>'+fig(i)+'</figure><small>0'+(i+1)+'　/　'+k+'</small><h3>'+t+' ↗</h3><p>'+p+'</p>','card')).join('')+'</div></section>'
let questions=`<section id="questions"><div class="persp"><div><small>Sinclair’s perspective</small><h2>${L('做決定前，我會追問','Before I decide')}</h2></div><div class="lenses">${[L('產品','Product'),L('資本','Capital'),L('證據','Evidence')].map((t,i)=>`<button onclick="showLens(${i})" aria-pressed="${i===lens}"><em>0${i+1}</em> ${t}</button>`).join('')}</div></div><div id="idea" aria-live="polite">${idea()}</div></section>`
let test='<section class="split" id="case"><div><small>Field notes　/　BMW X6</small><h2>'+L('從證據到行動','From evidence to action')+'</h2><p>'+L('先選擇您會怎麼做，再逐一檢視五個關卡。這套設計來自單一案例，實際成效仍待驗證。','Make a choice, then explore the five checks. This framework comes from one case and awaits field validation.')+'</p>'+ext(caseURL,L('閱讀完整案例 ↗','Case study in Chinese ↗'),'link')+'<figure class="spring">'+spring()+'<button onclick="rotateSpring(this)">↻ '+L('旋轉彈簧示意圖','Rotate illustration')+'</button></figure></div><div class="practice">'+decision()+'<div class="panel">'+gates()+'</div></div></section>'
let writing='<section id="writing">'+head('Writing',L('論文與產業筆記','Papers & field notes'),'writing/',L('全部文章','All writing'))+[
[money,'中文 · Essay',L('AI Capex 錢流地圖 v0.2｜美國出錢，誰真的收得到毛利？','The AI Capex Money Map v0.2 (Chinese)')],
['https://ssrn.com/abstract=6504361','SSRN','The Architecture of Leverage: Competitive Moats in the AI Compute Supply Chain'],['https://ssrn.com/abstract=6487218','SSRN','Patent Topology as a Leading Indicator of AI Drug Discovery Asset Valuation'],['https://ssrn.com/abstract=6468118','SSRN','The Innovation Premium Multiplier: How Markets Price Scientific Knowledge in Global Biopharma'],['https://doi.org/10.5281/zenodo.18437953','Zenodo','Patent Quality vs. Quantity in the Intangible Economy']].map(([u,k,t])=>ext(u,'<small>'+k+'</small>'+t,'paper')).join('')+'</section>'
let band='<div id="brief" class="band"><article id="market"><small>Market Brief</small><h2>'+L('研究 × 市場觀察','Markets & research')+'</h2><p>'+quoteLine()+'</p>'+go('/market-brief/',L('閱讀市場觀察 →','Market Brief →'),'link')+'</article><article id="lab"><small>Sinclair Lab</small><h2>'+L('把假設放進實驗','Test an assumption')+'</h2><p>'+L('從一個關鍵假設開始，想想哪一項觀察會改變原先的判斷。','Start with a key assumption. Which observation would change your judgment?')+'</p>'+go('https://lab.sinclairhuang.org/',L('前往實驗室 →','Visit Lab →'),'link')+'</article></div>'
let about='<section id="about" class="split"><div><small>About the author</small><h2>'+L('黃柏松','Po-Sung Huang')+'</h2><p>Po-Sung (Sinclair) Huang<br>HEC Liège · EDBA</p></div><div><p>'+L('我在上市公司擔任高階主管超過三十年，從製藥、電子科技到碳黑產業，歷任財務長、執行副總與總經理。工作中常要和業務、研發、工程與製造團隊一起決定，下一筆資金該投入哪一項產品。','Over three decades in listed companies, I worked across pharmaceuticals, electronics and carbon black as CFO, executive vice president and general manager. Product decisions brought finance, engineering, manufacturing and sales to the same table.')+'</p><p>'+L('現在，我透過獨立研究、教學與策略合作，繼續追問新技術如何變成客戶願意買單的產品，以及企業如何留住這份價值。','Through research, teaching and selective strategic engagements, I study how technology becomes a product customers will buy, and how firms retain the value they create.')+'</p>'+ext('about/',L('完整經歷 ↗','Profile ↗'),'link')+'　　 '+ext('advisory/',L('策略參與與合作 ↗','Strategic engagement ↗'),'link')+'</div></section>'

return hero+'<div class="wrap">'+questions+research+test+band+writing+about+'</div>'
}
function showLanguage(next){en=next;let block=document.getElementById('eHome');block.lang=en?'en':'zh-Hant';const latest=document.getElementById('latest')
 block.innerHTML=front()
 if(latest)block.querySelector('#questions').before(latest)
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
