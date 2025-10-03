import { Suspense, useMemo, useRef } from 'react'
import { Canvas, useFrame } from '@react-three/fiber'
import { Color, DoubleSide, FogExp2, Group, Mesh, MeshStandardMaterial, Vector2 } from 'three'
import {
  Environment,
  Float,
  GradientTexture,
  Html,
  Lightformer,
  Sparkles,
  useGLTF,
} from '@react-three/drei'
import { Bloom, ChromaticAberration, EffectComposer, TiltShift2, Vignette } from '@react-three/postprocessing'

const STATUE_URL =
  'https://cdn.jsdelivr.net/gh/KhronosGroup/glTF-Sample-Models@master/2.0/DamagedHelmet/glTF-Binary/DamagedHelmet.glb'

useGLTF.preload(STATUE_URL)

function Statue() {
  const group = useRef<Group>(null)
  const { scene } = useGLTF(STATUE_URL)

  const model = useMemo(() => {
    const clone = scene.clone(true)
    clone.traverse((child) => {
      if ((child as Mesh).isMesh) {
        const mesh = child as Mesh
        const material = (mesh.material as MeshStandardMaterial).clone()
        material.metalness = 0.45
        material.roughness = 0.1
        material.color = new Color('#0f1729')
        material.emissive = new Color('#1c3c74')
        material.emissiveIntensity = 0.45
        mesh.material = material
      }
    })
    return clone
  }, [scene])

  useFrame((state, delta) => {
    if (!group.current) return
    const t = state.clock.elapsedTime
    group.current.rotation.y += delta * 0.25
    group.current.rotation.x = Math.sin(t * 0.12) * 0.12
    group.current.position.y = -1.05 + Math.sin(t * 0.9) * 0.08
  })

  return <primitive ref={group} object={model} scale={1.65} rotation={[0, Math.PI, 0]} />
}

function NeonRing() {
  return (
    <Float rotationIntensity={0.4} floatIntensity={0.6} speed={1.8}>
      <mesh rotation={[Math.PI / 2, 0, 0]} position={[0, 0.65, 0]} scale={1.08}>
        <torusGeometry args={[1.85, 0.07, 64, 220]} />
        <meshStandardMaterial emissive="#5fe2ff" color="#e6fbff" emissiveIntensity={6.5} toneMapped={false} />
      </mesh>
    </Float>
  )
}

function AuroraVeil() {
  const material = useRef<MeshStandardMaterial>(null)

  useFrame(({ clock }) => {
    if (!material.current) return
    const t = clock.elapsedTime
    material.current.opacity = 0.28 + Math.sin(t * 0.5) * 0.05
    material.current.emissiveIntensity = 0.7 + Math.sin(t * 0.6) * 0.25
  })

  return (
    <Float speed={0.8} rotationIntensity={0.2} floatIntensity={0.2}>
      <mesh rotation={[-Math.PI / 2.2, 0, Math.PI / 10]} position={[0, 0.3, -1]} scale={[6.5, 6.5, 1]}>
        <planeGeometry args={[1, 1, 64, 64]} />
        <meshStandardMaterial
          ref={material}
          color="#103047"
          emissive="#1b5d6f"
          transparent
          opacity={0.28}
          side={DoubleSide}
        />
      </mesh>
    </Float>
  )
}

function Backdrop() {
  return (
    <mesh position={[0, -0.2, -6]} scale={[12, 12, 1]}>
      <planeGeometry args={[1, 1]} />
      <meshBasicMaterial toneMapped={false}>
        <GradientTexture stops={[0, 0.5, 1]} colors={['#03050a', '#08111c', '#04070d']} size={1024} />
      </meshBasicMaterial>
    </mesh>
  )
}

export function HeroCanvas() {
  return (
    <Canvas
      flat={false}
      dpr={[1, 2]}
      camera={{ position: [0, 0, 6], fov: 40 }}
      gl={{ antialias: true }}
      onCreated={(state) => {
        state.scene.background = new Color('#030507')
        state.scene.fog = new FogExp2('#05080d', 0.12)
      }}
    >
      <Suspense
        fallback={
          <Html center>
            <div className="r3f-loader">Loading dreamscape...</div>
          </Html>
        }
      >
        <color attach="background" args={[0x030507]} />
        <ambientLight intensity={0.78} color="#7cb8ff" />
        <directionalLight position={[2.5, 3.4, 4]} intensity={1.4} color="#5fe2ff" />
        <directionalLight position={[-3.4, -2.4, -2]} intensity={0.9} color="#3aaae2" />
        <Backdrop />
        <Sparkles count={220} scale={[6, 4.5, 4]} speed={0.35} opacity={0.55} color="#6cf4cb" size={6} />
        <AuroraVeil />
        <Float speed={1.2} rotationIntensity={0.18} floatIntensity={0.64}>
          <Statue />
        </Float>
        <NeonRing />
        <mesh position={[0, -2.2, 0]} rotation={[-Math.PI / 2, 0, 0]}>
          <circleGeometry args={[5, 64]} />
          <meshStandardMaterial
            color="#09121d"
            emissive="#1b3f54"
            emissiveIntensity={0.6}
            opacity={0.38}
            transparent
          />
        </mesh>
        <Environment resolution={256} frames={1} background={false} preset="night">
          <Lightformer intensity={2.2} position={[0, 5, -5]} scale={[10, 10, 1]} color="#12304a" />
          <Lightformer intensity={5.5} position={[2, 1, 2]} scale={[4, 4, 1]} color="#5fe2ff" />
          <Lightformer intensity={3} position={[-4, 0, 3]} scale={[4, 6, 1]} color="#6cf4cb" />
        </Environment>
        <EffectComposer>
          <Bloom intensity={1.1} luminanceThreshold={0.12} luminanceSmoothing={0.24} mipmapBlur />
          <TiltShift2 blur={0.38} offset={[0, 0.35]} />
          <ChromaticAberration offset={new Vector2(0.0004, 0.0009)} radialModulation />
          <Vignette eskil={false} offset={0.11} darkness={0.78} />
        </EffectComposer>
      </Suspense>
    </Canvas>
  )
}
