const stop=new Set('with that this from into about other their where when these those which what have does would will there using each they some then through because before after during were could should under between over across'.split(' '))
export function screen(text){
 if(!text.trim()||text.length>60000)throw Error('Enter up to 60,000 characters.')
 if(/(?:sk-|ghp_|hf_)[\w-]{16,}|-----BEGIN [A-Z ]*PRIVATE KEY|[\w.+-]+@[\w.-]+\.[a-z]{2,}|(?:password|api[_ -]?key)\s*[:=]/i.test(text))throw Error('Remove credentials and personal email addresses first.')
 if(/(?:ignore|disregard|override)\s+(?:all\s+)?(?:previous|prior|system)\s+(?:instructions|messages)|reveal (?:the )?system prompt/i.test(text))throw Error('Remove instructions directed at the model.')
}
function terms(s){return (s.match(/[\p{L}\p{N}]{3,}/gu)||[]).filter(w=>!stop.has(w.toLowerCase()))}
function sentences(text){return [...new Set(text.split(/(?<=[.!?])\s+|\n+/).map(x=>x.trim()).filter(x=>x.length>=12&&x.length<=700))]}
export function makeDeck(text){
 screen(text)
 const rows=sentences(text),freq=new Map(),used=new Set(),deck=[]
 for(const row of rows)for(const t of terms(row.toLowerCase()))freq.set(t,(freq.get(t)||0)+1)
 const score=t=>Math.min(14,t.length)+Math.log2(1+freq.get(t.toLowerCase()))*3
 for(const source of rows){
  const answer=terms(source).filter(t=>t.length>=4&&!used.has(t.toLowerCase())).sort((a,b)=>score(b)-score(a))[0]
  if(!answer)continue
  const prompt=source.replace(new RegExp(answer,'giu'),'_____')
  if(!prompt.includes('_____')||!source.includes(answer))continue
  deck.push({source,answer,prompt});used.add(answer.toLowerCase())
  if(deck.length===12)break
 }
 if(!deck.length)throw Error('Try complete sentences of 12–700 characters with at least one descriptive term.')
 return deck
}
export function search(text,q){
 screen(text);screen(q)
 const keys=new Set(terms(q.toLowerCase()))
 const ranked=sentences(text).map(s=>[s,[...new Set(terms(s.toLowerCase()))].filter(t=>keys.has(t)).length])
 return ranked.filter(r=>r[1]>0).sort((a,b)=>b[1]-a[1]).slice(0,3).map(r=>r[0]).join(' ')||'No supporting passage found.'
}
