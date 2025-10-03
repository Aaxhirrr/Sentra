export interface IOCModel {
  value: string
  type: string
  source: string
  context?: string | null
}

export interface EventModel {
  id: string
  timestamp: string
  log_type: string
  host?: string | null
  user?: string | null
  process?: string | null
  command_line?: string | null
  summary: string
  details?: string | null
  risk_score: number
  severity: 'info' | 'low' | 'medium' | 'high' | 'critical'
  tactics: string[]
  techniques: string[]
  related_iocs: IOCModel[]
}

export interface TimelineEntry {
  id: string
  timestamp: string
  title: string
  subtitle?: string | null
  category: string
  risk_score: number
  severity: string
  event_ids: string[]
}

export interface GraphNode {
  id: string
  label: string
  type: string
  risk_score: number
  properties: Record<string, unknown>
}

export interface GraphEdge {
  id: string
  source: string
  target: string
  relation: string
  risk_score: number
  properties: Record<string, unknown>
}

export interface GraphResponse {
  nodes: GraphNode[]
  edges: GraphEdge[]
}

export interface ReportSection {
  title: string
  body: string
}

export interface ReportResponse {
  sections: ReportSection[]
  timeline: TimelineEntry[]
  iocs: IOCModel[]
  recommendations: string[]
  control_gaps: string[]
}

export interface StylometryProfile {
  source: string
  lexical_signature: Record<string, number>
  sentiment: number
  keywords: string[]
  comparison?: string | null
}

export interface ScaleMetricsModel {
  started_at?: string | null
  rate_per_second: number
  events_processed: number
  simulated_latency_ms: number
  consumer_lag: number
}

export interface StatusResponse {
  loaded_at?: string | null
  events: number
  iocs: number
  timeline_entries: number
}
