import { useState } from 'react'
import type { FormEvent } from 'react'
import { useScaleMetrics, useStartScale, useStopScale } from '../hooks/useInvestigation'

export function ScaleConsole() {
  const { data: metrics } = useScaleMetrics()
  const startScale = useStartScale()
  const stopScale = useStopScale()
  const [rate, setRate] = useState(120)

  const handleStart = (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault()
    startScale.mutate(rate)
  }

  return (
    <section className="panel scale-console">
      <header className="panel-header">
        <h3>Scale Proof Harness</h3>
        <span className="tag">Replay</span>
      </header>
      <form onSubmit={handleStart} className="scale-form">
        <label>
          Rate (events/sec)
          <input type="number" value={rate} min={1} onChange={(e) => setRate(Number(e.target.value))} />
        </label>
        <div className="actions">
          <button type="submit">Start</button>
          <button type="button" onClick={() => stopScale.mutate()}>Stop</button>
        </div>
      </form>
      <div className="scale-metrics">
        <div>
          <span>Processed</span>
          <strong>{metrics?.events_processed ?? 0}</strong>
        </div>
        <div>
          <span>Latency</span>
          <strong>{metrics?.simulated_latency_ms?.toFixed?.(0) ?? 0} ms</strong>
        </div>
        <div>
          <span>Consumer Lag</span>
          <strong>{metrics?.consumer_lag ?? 0}</strong>
        </div>
      </div>
    </section>
  )
}
