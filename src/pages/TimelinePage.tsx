import { useTimeline } from '../hooks/useInvestigation'
import { TimelineCanvas } from '../components/TimelineCanvas'

export function TimelinePage() {
  const { data: entries, isLoading } = useTimeline()

  return (
    <div className="page timeline">
      <section className="panel">
        <header className="panel-header">
          <h2>Temporal Hologram</h2>
          <span className="tag">Timeline</span>
        </header>
        {isLoading && <p>Loading timeline…</p>}
        {entries && <TimelineCanvas entries={entries} />}
      </section>
    </div>
  )
}
