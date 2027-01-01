(()=>{
 const header=document.querySelector('#eBrand'),menu=document.querySelector('.eNav'),toggle=document.getElementById('eMenu'),language=document.getElementById('eLang')
 function show(state){menu.classList.toggle('isOpen',state);toggle.setAttribute('aria-expanded',state)}
 toggle.onclick=()=>show(!menu.classList.contains('isOpen'))
 document.addEventListener('click',e=>{if(!toggle.contains(e.target))show(false)})
 document.addEventListener('keydown',e=>{if(e.key==='Escape'&&menu.classList.contains('isOpen')){show(false);toggle.focus()}})
 function setLang(en){
  language.textContent=en?'中文':'EN'
  document.querySelectorAll('[data-english]').forEach(a=>{if(!a.dataset.original)a.dataset.original=a.textContent;a.textContent=en?a.dataset.english:a.dataset.original})
  if(document.querySelector('#eHome')&&typeof showLanguage==='function')showLanguage(en)
 }
 let english=false
 try{english=localStorage.getItem('sinclair-language')==='en'}catch{}
 if(english)setLang(true)
 language.onclick=()=>{english=!english;setLang(english);try{localStorage.setItem('sinclair-language',english?'en':'zh')}catch{}}
 for(let a of menu.querySelectorAll('a')){if(a.hostname===location.hostname&&location.pathname.startsWith(a.pathname))a.setAttribute('aria-current','page')}
 const finder=document.querySelector('.eFind')
 if(finder){
 const input=finder.querySelector('input'),results=finder.querySelector('div')
 let records=[]
 input.addEventListener('input',()=>{
 const q=input.value.trim().toLowerCase();results.replaceChildren();if(!q)return
 const matches=records.filter(r=>r.join(' ').toLowerCase().includes(q))
 const msg=document.createElement('small');msg.textContent=english?matches.length+' results':'找到 '+matches.length+' 筆';results.append(msg)
 for(let [name,path] of matches){let a=document.createElement('a');a.textContent=name;a.href=path;results.append(a)}
 })
 fetch('/identity/catalog.json').then(r=>r.json()).then(data=>{records=data;input.dispatchEvent(new Event('input'))}).catch(()=>{finder.hidden=true})
 }
 const archive=document.getElementById('eArchive')
 if(archive){
 const reveal=()=>{let id;try{id=decodeURIComponent(location.hash.slice(1))}catch{return}
 const target=document.getElementById(id)
 if(target&&archive.contains(target)){archive.open=true;requestAnimationFrame(()=>target.scrollIntoView())}}
 reveal();window.addEventListener('hashchange',reveal)
 }
})()
