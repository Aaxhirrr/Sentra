import { useGraph } from '../hooks/useInvestigation'
import { GraphExplorer } from '../components/GraphExplorer'

export function AtlasPage() {
  const { data: graph, isLoading } = useGraph()

  return (
    <div className="page atlas">
      <section className="panel">
        <header className="panel-header">
          <h2>Digital Forensics Atlas</h2>
          <span className="tag">Graph</span>
        </header>
        {isLoading && <p>Rendering graph…</p>}
        <GraphExplorer graph={graph} />
      </section>
    </div>
  )
}
