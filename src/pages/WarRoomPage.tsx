import { MissionBrief } from '../components/MissionBrief'
import { MetricGrid } from '../components/MetricGrid'
import { EventHighlights } from '../components/EventHighlights'
import { StylometryPanel } from '../components/StylometryPanel'
import { ScaleConsole } from '../components/ScaleConsole'

export function WarRoomPage() {
  return (
    <div className="page warroom">
      <MissionBrief />
      <MetricGrid />
      <EventHighlights />
      <div className="dual-panel">
        <StylometryPanel />
        <ScaleConsole />
      </div>
    </div>
  )
}
