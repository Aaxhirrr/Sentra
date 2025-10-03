import { BrowserRouter, Route, Routes } from 'react-router-dom'
import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { AppShell } from './layouts/AppShell'
import { WarRoomPage } from './pages/WarRoomPage'
import { TimelinePage } from './pages/TimelinePage'
import { AtlasPage } from './pages/AtlasPage'
import { ReportPage } from './pages/ReportPage'
import { PitchPage } from './pages/PitchPage'
import './App.css'

const queryClient = new QueryClient()

function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <BrowserRouter>
        <Routes>
          <Route element={<AppShell />}>
            <Route index element={<WarRoomPage />} />
            <Route path="timeline" element={<TimelinePage />} />
            <Route path="atlas" element={<AtlasPage />} />
            <Route path="report" element={<ReportPage />} />
            <Route path="pitch" element={<PitchPage />} />
          </Route>
        </Routes>
      </BrowserRouter>
    </QueryClientProvider>
  )
}

export default App
