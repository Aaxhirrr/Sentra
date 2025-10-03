import { Canvas } from '@react-three/fiber'
import { OrbitControls, GradientTexture, Html, Float } from '@react-three/drei'
import { Suspense, useMemo } from 'react'
import { Vector3 } from 'three'
import type { TimelineEntry } from '../types'

interface TimelineCanvasProps {
  entries: TimelineEntry[]
}

function EventMarker({ entry, position }: { entry: TimelineEntry; position: Vector3 }) {
  const severityColor = useMemo(() => {
    switch (entry.severity) {
      case 'critical':
        return '#ff4d6d'
      case 'high':
        return '#ff9f1c'
      case 'medium':
        return '#5fe2ff'
      default:
        return '#1e90ff'
    }
  }, [entry.severity])

  return (
    <Float speed={1.2} floatIntensity={0.3} rotationIntensity={0.4}>
      <mesh position={position.toArray()}>
        <sphereGeometry args={[0.45, 32, 32]} />
        <meshStandardMaterial emissive={severityColor} emissiveIntensity={1.3} color="#081119" metalness={0.3} roughness={0.2} />
        <Html position={[0, 1, 0]} center className="timeline-label">
          <div>
            <strong>{entry.title}</strong>
            <span>{new Date(entry.timestamp).toLocaleTimeString()}</span>
          </div>
        </Html>
      </mesh>
    </Float>
  )
}

export function TimelineCanvas({ entries }: TimelineCanvasProps) {
  const positions = useMemo(() => {
    if (!entries.length) return []
    const sorted = [...entries].sort((a, b) => new Date(a.timestamp).valueOf() - new Date(b.timestamp).valueOf())
    const step = 4
    return sorted.map((entry, idx) => ({ entry, position: new Vector3(idx * step, Math.sin(idx) * 0.8, Math.cos(idx / 2) * 2) }))
  }, [entries])

  return (
    <div className="timeline-canvas">
      <Canvas camera={{ position: [8, 6, 12], fov: 55 }}>
        <color attach="background" args={[0x020409]} />
        <ambientLight intensity={0.6} />
        <directionalLight position={[5, 8, 5]} intensity={1.4} color="#5fe2ff" />
        <Suspense fallback={<Html center>Rendering timeline…</Html>}>
          <mesh position={[positions.length * 2, -2, 0]} rotation={[Math.PI / 2, 0, 0]}>
            <planeGeometry args={[positions.length * 5 + 10, positions.length + 6]} />
            <meshBasicMaterial toneMapped={false}>
              <GradientTexture stops={[0, 0.5, 1]} colors={['#0a101b', '#112031', '#05080f']} size={256} />
            </meshBasicMaterial>
          </mesh>
          {positions.map(({ entry, position }) => (
            <EventMarker key={entry.id} entry={entry} position={position} />
          ))}
          <OrbitControls enablePan enableZoom enableRotate />
        </Suspense>
      </Canvas>
    </div>
  )
}
