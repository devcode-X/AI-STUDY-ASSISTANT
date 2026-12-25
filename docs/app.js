import {makeDeck,search,screen} from './harness.mjs'
const $=id=>document.getElementById(id)
const notes=$('notes'),out=$('out'),controls=$('controls')
const sample='Photosynthesis converts sunlight into chemical energy stored in sugars. Chlorophyll absorbs light in the chloroplasts of plant cells. The light reactions split water and release oxygen. The Calvin cycle uses carbon dioxide to produce sugars. Cellular respiration breaks down glucose to release energy. Mitochondria generate ATP during aerobic respiration.'
let deck=[],revision=0
function append(parent,tag,text){
 const el=document.createElement(tag);el.textContent=text;parent.append(el);return el
}
function log(text){append($('log'),'li',text);if($('log').children.length>12)$('log').firstChild.remove()}
function button(text,fn){const b=append(controls,'button',text);b.onclick=fn;return b}
function show(title,text){
 $('heading').textContent=title;out.textContent=text;controls.replaceChildren()
}
function invalidate(){
 revision++;deck=[];$('tools').hidden=true;$('state').textContent='Session / ready';$('log').replaceChildren()
 show('Your study deck','Build a session to use the current notes.')
}
notes.oninput=invalidate
$('example').onclick=()=>{invalidate();notes.value=sample;$('file').value=''}
$('reset').onclick=()=>{invalidate();notes.value='';$('file').value=''}
$('file').onchange=async()=>{
 invalidate();notes.value='';const rev=revision,f=$('file').files[0]
 if(!f)return
 show('Reading document…','Processing on this device.')
 try{
  if(f.size>10485760)throw Error('Choose a file under 10 MiB.')
  let text=''
  if(/\.pdf$/i.test(f.name)){
   const pdf=await import('./pdf.min.mjs')
   pdf.GlobalWorkerOptions.workerSrc='./pdf.worker.min.mjs'
   const doc=await pdf.getDocument({data:await f.arrayBuffer(),isEvalSupported:false,disableFontFace:true}).promise
   try{
    if(doc.numPages>50)throw Error('Import at most 50 pages.')
    for(let page=1;page<=doc.numPages;page++){
     if(rev!==revision)return
     const content=await (await doc.getPage(page)).getTextContent()
     text+=content.items.map(i=>i.str).join(' ')+'\n'
     if(text.length>60000)break
    }
   }finally{await doc.destroy()}
  }else if(/\.docx$/i.test(f.name)){
   const data=fflate.unzipSync(new Uint8Array(await f.arrayBuffer()),{filter:e=>e.name==='word/document.xml'&&e.originalSize<4000000})
   if(!data['word/document.xml'])throw Error('Missing or oversized DOCX content.')
   const xml=new DOMParser().parseFromString(new TextDecoder().decode(data['word/document.xml']),'application/xml')
   text=Array.from(xml.getElementsByTagNameNS('*','p'),p=>p.textContent).join('\n')
  }else if(/\.(txt|md)$/i.test(f.name))text=await f.text()
  else throw Error('Unsupported format.')
  if(rev!==revision)return
  if(!text.trim()||text.length>60000)throw Error('Use a shorter document with selectable text.')
  notes.value=text;show('Document ready','Check your notes, then build a session.')
 }catch(e){if(rev===revision)show('Import unavailable',e.message.slice(0,140))}
}
function cards(i=0){
 const c=deck[i];show('Card '+(i+1)+' of '+deck.length,c.prompt)
 button('Reveal answer',()=>{show(c.answer,c.source);button('Next card →',()=>cards((i+1)%deck.length))})
}
function quiz(i=0,score=0,missed=[]){
 if(i===deck.length){
  show('Score · '+score+' / '+deck.length,missed.length?'Review '+missed.join(', '):'All answers correct.')
  button('Retry',()=>quiz());return
 }
 const c=deck[i];show('Question '+(i+1)+' of '+deck.length,c.prompt)
 const input=append(controls,'input','');input.placeholder='Missing term';input.setAttribute('aria-label','Missing term');input.maxLength=80
 const check=button('Check answer',()=>{
  if(!input.value.trim())return
  const ok=input.value.trim().toLowerCase()===c.answer.toLowerCase()
  show(ok?'Correct':'Answer · '+c.answer,c.source)
  button('Continue →',()=>quiz(i+1,score+Number(ok),ok?missed:[...missed,c.answer]))
 })
 input.onkeydown=e=>{if(e.key==='Enter')check.click()};input.focus()
}
function plan(){
 show('Revision plan','Choose an exam date to space your sessions.')
 const date=append(controls,'input','');date.type='date';date.setAttribute('aria-label','Exam date')
 const list=append(controls,'ol','')
 date.onchange=()=>{
  list.replaceChildren();const today=new Date();today.setHours(0,0,0,0)
  const days=Math.round((new Date(date.value+'T00:00:00')-today)/86400000)
  if(!(days>=1)){out.textContent='Choose a future exam date.';return}
  out.textContent='Study before your exam'
  const groups=Math.min(days,deck.length,5)
  for(let i=0;i<groups;i++){
   const d=new Date(today);d.setDate(d.getDate()+Math.floor(i*days/groups))
   append(list,'li',d.toLocaleDateString()+' — '+deck.filter((_,j)=>j%groups===i).map(c=>c.answer).join(', '))
  }
 }
}
function ask(){
 show('Find evidence','Search your notes with a question or keywords.')
 const q=append(controls,'input','');q.placeholder='What absorbs light?';q.maxLength=300;q.setAttribute('aria-label','Question')
 const go=button('Find passage',()=>{try{out.textContent=search(notes.value,q.value);log('Evidence search completed.')}catch(e){out.textContent=e.message}})
 q.onkeydown=e=>{if(e.key==='Enter')go.click()};q.focus()
}
const actions={cards,quiz,plan,ask}
for(const [key,fn] of Object.entries(actions))$(key).onclick=()=>{if(deck.length){log('Selected '+key);fn()}}
$('build').onclick=()=>{
 invalidate()
 try{
  screen(notes.value);log('Source passed size and pattern screening.')
  deck=makeDeck(notes.value);log('Ranked source sentences and verified '+deck.length+' answer spans.')
  $('state').textContent='Local agent / '+deck.length+' cards'
  $('tools').hidden=false;cards()
 }catch(e){log('Stopped before building a deck.');show('Check the source',e.message)}
}
