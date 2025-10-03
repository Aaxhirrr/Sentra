import ForceGraph3D from 'react-force-graph-3d'
import { useMemo } from 'react'
import { Color } from 'three'
import type { GraphResponse } from '../types'

interface GraphExplorerProps {
  graph?: GraphResponse
}

const colorPalette: Record<string, string> = {
  event: '#5fe2ff',
  user: '#ff9f1c',
  host: '#1e90ff',
  process: '#9b5de5',
  ip: '#ef233c',
  url: '#48cae4',
  domain: '#4cc9f0',
  email: '#ffee32',
}

export function GraphExplorer({ graph }: GraphExplorerProps) {
  const graphData = useMemo(() => {
    if (!graph) return { nodes: [], links: [] }
    return {
      nodes: graph.nodes.map((node) => ({
        ...node,
        name: node.label,
        color: colorPalette[node.type] ?? '#5fe2ff',
        val: 2 + Math.log10(node.risk_score + 10),
      })),
      links: graph.edges.map((edge) => {
        const shade = new Color('#1e90ff').offsetHSL(0, 0, Math.min(edge.risk_score / 25, 0.4))
        return {
          ...edge,
          source: edge.source,
          target: edge.target,
          color: shade.getStyle(),
          value: 1 + edge.risk_score / 10,
        }
      }),
    }
  }, [graph])

  return (
    <div className="graph-explorer">
      <ForceGraph3D
        graphData={graphData}
        backgroundColor="#020409"
        nodeAutoColorBy="type"
        linkOpacity={0.4}
        linkWidth={(link: any) => link.value}
        nodeLabel={(node: any) => `${node.label}\nRisk ${node.risk_score.toFixed(1)}`}
        linkLabel={(link: any) => `${link.relation}\nRisk ${link.risk_score.toFixed(1)}`}
        enableNodeDrag={false}
      />
    </div>
  )
}
