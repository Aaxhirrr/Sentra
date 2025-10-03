import { useReport } from '../hooks/useInvestigation'

export function ReportComposer() {
  const { data: report, isLoading } = useReport()

  if (isLoading) {
    return <div className="panel">Generating report…</div>
  }

  if (!report) {
    return <div className="panel">No report data.</div>
  }

  return (
    <div className="report-composer">
      <section className="panel">
        <header className="panel-header">
          <h2>DFIR Report Snapshot</h2>
          <button
            onClick={() => {
              const blob = new Blob([JSON.stringify(report, null, 2)], { type: 'application/json' })
              const url = URL.createObjectURL(blob)
              const link = document.createElement('a')
              link.href = url
              link.download = 'widgetco_dfir_report.json'
              link.click()
              URL.revokeObjectURL(url)
            }}
          >
            Export JSON
          </button>
        </header>
        <div className="report-grid">
          {report.sections.map((section) => (
            <article key={section.title}>
              <h3>{section.title}</h3>
              <pre>{section.body}</pre>
            </article>
          ))}
        </div>
      </section>

      <section className="panel">
        <header className="panel-header">
          <h3>Control Gap Radar</h3>
        </header>
        <ul className="control-gap-list">
          {report.control_gaps.map((gap) => (
            <li key={gap}>{gap}</li>
          ))}
        </ul>
      </section>

      <section className="panel">
        <header className="panel-header">
          <h3>Prioritized Response</h3>
        </header>
        <ol className="response-plan">
          {report.recommendations.map((rec) => (
            <li key={rec}>{rec}</li>
          ))}
        </ol>
      </section>
    </div>
  )
}
