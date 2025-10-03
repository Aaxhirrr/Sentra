import { useReport, useTimeline } from '../hooks/useInvestigation'

export function PitchDeck() {
  const { data: report } = useReport()
  const { data: timeline } = useTimeline()

  return (
    <div className="pitch-mode">
      <section className="panel">
        <header className="panel-header">
          <h2>Pitch Slide · Value Proposition</h2>
        </header>
        <p>
          <strong>Claim:</strong> Real-time DFIR copilot that ingests, correlates, scales, and auto-reports. Evidence-linked, ATT&amp;CK-aware, and
          production-ready within hackathon constraints.
        </p>
        <p>
          <strong>ROI:</strong> What took us under 4 hours here yields reusable playbooks and detection-as-code accelerators for future incidents.
        </p>
      </section>
      <section className="panel">
        <header className="panel-header">
          <h2>Timeline Highlights</h2>
        </header>
        <ol className="timeline-preview">
          {timeline?.slice(0, 5).map((entry) => (
            <li key={entry.id}>
              <span>{new Date(entry.timestamp).toLocaleString()}</span>
              <strong>{entry.title}</strong>
            </li>
          ))}
        </ol>
      </section>
      <section className="panel">
        <header className="panel-header">
          <h2>One-liner Recommendations</h2>
        </header>
        <ul>
          {report?.recommendations.map((rec) => (
            <li key={rec}>{rec}</li>
          ))}
        </ul>
      </section>
    </div>
  )
}
