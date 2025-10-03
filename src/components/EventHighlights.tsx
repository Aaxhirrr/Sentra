import { useMemo } from 'react'
import { useEvents } from '../hooks/useInvestigation'
import type { EventModel } from '../types'

const severityOrder: Record<string, number> = { info: 0, low: 1, medium: 2, high: 3, critical: 4 }

export function EventHighlights() {
  const { data: events } = useEvents()

  const topEvents = useMemo(() => {
    if (!events) return []
    return [...events]
      .sort((a: EventModel, b: EventModel) => severityOrder[b.severity] - severityOrder[a.severity] || b.risk_score - a.risk_score)
      .slice(0, 6)
  }, [events])

  return (
    <section className="panel event-highlights">
      <div className="panel-header">
        <h3>Priority Findings</h3>
      </div>
      <div className="event-grid">
        {topEvents.map((event) => (
          <article key={event.id} className={`event-card severity-${event.severity}`}>
            <header>
              <span className="event-time">{new Date(event.timestamp).toLocaleString()}</span>
              <span className="event-risk">Risk {event.risk_score.toFixed(1)}</span>
            </header>
            <h4>{event.summary}</h4>
            <p>{event.details?.slice(0, 160)}</p>
            <footer>
              <span>{event.host ?? 'unknown host'}</span>
              <span>{event.user ?? 'unknown user'}</span>
            </footer>
          </article>
        ))}
      </div>
    </section>
  )
}
