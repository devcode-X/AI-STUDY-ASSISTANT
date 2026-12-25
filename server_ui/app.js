const notes = document.getElementById('notes')
notes.task.onchange = () => {
  for (const key of ['question','response']) {
    const need = notes.task.value === 'results' || (key === 'question' && notes.task.value === 'answer')
    notes[key].parentElement.hidden = notes[key].disabled = !need
    notes[key].required = need
  }
}
notes.task.onchange()
for (const form of document.forms) form.onsubmit = async event => {
  event.preventDefault()
  const output = form.querySelector('section')
  function add(tag, text, parent=output) {
    const node = document.createElement(tag)
    node.textContent = text
    parent.append(node)
    return node
  }
  const data = new FormData(form), isPhoto = form !== notes
  const buttons = document.querySelectorAll('button')
  buttons.forEach(b => b.disabled = true)
  output.textContent = 'Working… The first request may take a minute.'
  try {
    if (isPhoto && data.get('file').size > 5242880) throw Error('Choose a smaller file.')
    const response = await fetch(isPhoto ? '/predict' : '/api/study', {
      method:'POST', headers:isPhoto ? {} : {'Content-Type':'application/json'},
      body:isPhoto ? data : JSON.stringify(Object.fromEntries(data))
    })
    const obj = await response.json()
    if (!response.ok) throw Error(obj.detail)
    output.replaceChildren()
    if (isPhoto) {
      add('h2', obj.label)
      add('p', 'Fake score ' + (100*obj.fake_score).toFixed(1) + '% · ' + obj.model)
      add('p', obj.notice)
    } else {
      add('p', obj.provider + ' · ' + obj.steps.join(' → '))
      const r = obj.result
      if (r.answer) add('article',r.answer)
      for (const item of r.questions || r.flashcards || r.topics || r.plan || r.results || []) {
        if (item.q) {
          const card = add('article',item.q)
          const details = add('details','',card)
          add('summary','Reveal answer',details)
          add('p',item.a,details)
        } else if (item.name) add('article',item.name + ' — ' + item.description)
        else if (item.day) add('article','Day ' + item.day + ' · ' + item.duration_minutes + ' min · ' + item.topics.join(', '))
        else add('article',(item.is_correct ? 'Match. ' : 'Review. ') + item.feedback)
      }
    }
  } catch (e) { output.textContent = e.message }
  finally { buttons.forEach(b => b.disabled = false) }
}
