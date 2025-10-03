import { useMemo } from 'react'
import { useScaleMetrics, useStatus } from '../hooks/useInvestigation'

export function MetricGrid() {
  const { data: status } = useStatus()
  const { data: scale } = useScaleMetrics()

  const metrics = useMemo(
    () => [
      {
        label: 'Events Ingested',
        value: status?.events ?? '—',
        caption: 'Correlated log and artifact entries',
      },
      {
        label: 'Indicators of Compromise',
        value: status?.iocs ?? '—',
        caption: 'Unique IOCs with provenance',
      },
      {
        label: 'Scale Rate (eps)',
        value: scale?.rate_per_second?.toFixed?.(1) ?? '0',
        caption: 'Replay harness throughput',
      },
      {
        label: 'Latency (ms)',
        value: scale?.simulated_latency_ms?.toFixed?.(0) ?? '0',
        caption: 'Detection pipeline latency',
      },
    ],
    [status, scale]
  )

  return (
    <section className="panel metric-grid">
      {metrics.map((metric) => (
        <div key={metric.label} className="metric-card">
          <span className="metric-label">{metric.label}</span>
          <span className="metric-value">{metric.value}</span>
          <span className="metric-caption">{metric.caption}</span>
        </div>
      ))}
    </section>
  )
}
