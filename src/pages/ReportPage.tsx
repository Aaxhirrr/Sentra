import { ReportComposer } from '../components/ReportComposer'
import { useIOCs } from '../hooks/useInvestigation'

export function ReportPage() {
  const { data: iocs } = useIOCs()

  return (
    <div className="page report">
      <ReportComposer />
      <section className="panel">
        <header className="panel-header">
          <h3>IOC Inventory</h3>
          <span className="tag">Evidence</span>
        </header>
        <table className="ioc-table">
          <thead>
            <tr>
              <th>Value</th>
              <th>Type</th>
              <th>Source</th>
            </tr>
          </thead>
          <tbody>
            {iocs?.map((ioc) => (
              <tr key={`${ioc.type}-${ioc.value}`}>
                <td>{ioc.value}</td>
                <td>{ioc.type}</td>
                <td>{ioc.source}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </section>
    </div>
  )
}
