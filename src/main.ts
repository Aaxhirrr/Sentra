async function get<T>(path: string): Promise<T> {
  const res = await fetch(path)
  if (!res.ok) throw new Error(`${path} ${res.status}`)
  return res.json()
}

function el(id: string) {
  return document.getElementById(id) as HTMLElement
}

function li(text: string) {
  const li = document.createElement('li')
  li.textContent = text
  return li
}

async function load() {
  try {
    const status = await get<any>('/api/status')
    el('focus').textContent = status.highlight ?? 'Ready'
    el('eventsCount').textContent = String(status.events ?? status.event_count ?? 0)
    el('iocsCount').textContent = String(status.iocs ?? 0)

    const timeline = await get<any[]>('/api/timeline')
    const tl = el('timeline')
    tl.innerHTML = ''
    timeline.forEach(t => tl.appendChild(li(`${t.timestamp} — ${t.title}`)))

    const events = await get<any[]>('/api/events')
    const ev = el('events')
    ev.innerHTML = ''
    events.forEach(e => ev.appendChild(li(`${e.timestamp} — ${e.summary}`)))

    const iocs = await get<any[]>('/api/iocs')
    const ic = el('iocs')
    ic.innerHTML = ''
    iocs.forEach(i => ic.appendChild(li(`${i.type}: ${i.value}`)))

    const report = await get<any>('/api/report')
    const body = (report.sections?.[0]?.body) ?? ''
    el('report').textContent = body
  } catch (e) {
    el('focus').textContent = `Error: ${(e as Error).message}`
  }
}

load()

