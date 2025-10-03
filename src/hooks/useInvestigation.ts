import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { api, fetcher } from '../api/client'
import type {
  EventModel,
  GraphResponse,
  IOCModel,
  ReportResponse,
  ScaleMetricsModel,
  StatusResponse,
  StylometryProfile,
  TimelineEntry,
} from '../types'

export const queryKeys = {
  status: ['status'] as const,
  events: ['events'] as const,
  timeline: ['timeline'] as const,
  graph: ['graph'] as const,
  iocs: ['iocs'] as const,
  report: ['report'] as const,
  stylometry: ['stylometry'] as const,
  scale: ['scale-metrics'] as const,
}

export const useStatus = () => useQuery<StatusResponse>({ queryKey: queryKeys.status, queryFn: () => fetcher('/status') })
export const useEvents = () => useQuery<EventModel[]>({ queryKey: queryKeys.events, queryFn: () => fetcher('/events') })
export const useTimeline = () => useQuery<TimelineEntry[]>({ queryKey: queryKeys.timeline, queryFn: () => fetcher('/timeline') })
export const useGraph = () => useQuery<GraphResponse>({ queryKey: queryKeys.graph, queryFn: () => fetcher('/graph') })
export const useIOCs = () => useQuery<IOCModel[]>({ queryKey: queryKeys.iocs, queryFn: () => fetcher('/iocs') })
export const useReport = () => useQuery<ReportResponse>({ queryKey: queryKeys.report, queryFn: () => fetcher('/report') })
export const useStylometry = () => useQuery<StylometryProfile[]>({ queryKey: queryKeys.stylometry, queryFn: () => fetcher('/stylometry') })
export const useScaleMetrics = () =>
  useQuery<ScaleMetricsModel>({ queryKey: queryKeys.scale, queryFn: () => fetcher('/scale/metrics'), refetchInterval: 4000 })

export const useReload = () => {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: async () => {
      const response = await api.post('/reload')
      return response.data
    },
    onSuccess: () => {
      queryClient.invalidateQueries()
    },
  })
}

export const useStartScale = () => {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: async (rate: number) => {
      const response = await api.post('/scale/start', { rate_per_second: rate })
      return response.data
    },
    onSuccess: () => queryClient.invalidateQueries({ queryKey: queryKeys.scale }),
  })
}

export const useStopScale = () => {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: async () => {
      const response = await api.post('/scale/stop')
      return response.data
    },
    onSuccess: () => queryClient.invalidateQueries({ queryKey: queryKeys.scale }),
  })
}
