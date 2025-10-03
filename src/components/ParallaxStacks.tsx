import { motion, useScroll, useTransform, type MotionStyle, type MotionValue } from 'framer-motion'
import { useRef } from 'react'
import type { CSSProperties, ReactNode } from 'react'

interface ParallaxLayerConfig {
  depth: number
  className?: string
  style?: CSSProperties
  blur?: number
  opacity?: number
  scale?: number
}

interface ParallaxSectionProps {
  id?: string
  className?: string
  children: ReactNode
  layers?: ParallaxLayerConfig[]
  preserve3d?: boolean
}

interface AnimatedLayerProps {
  layer: ParallaxLayerConfig
  progress: MotionValue<number>
  index: number
}

function AnimatedLayer({ layer, progress, index }: AnimatedLayerProps) {
  const y = useTransform(progress, [0, 1], [-layer.depth, layer.depth])
  const scaleValue = useTransform(progress, [0, 1], [layer.scale ?? 1, 1])
  const style: MotionStyle = {
    y,
    scale: scaleValue,
    filter: layer.blur ? `blur(${layer.blur}px)` : undefined,
    opacity: layer.opacity ?? 1,
    ...layer.style,
  }

  return (
    <motion.div
      key={`layer-${index}`}
      className={`parallax-layer ${layer.className ?? ''}`.trim()}
      style={style}
      aria-hidden={true}
    />
  )
}

export function ParallaxSection({ id, className = '', children, layers = [], preserve3d = false }: ParallaxSectionProps) {
  const ref = useRef<HTMLElement>(null)
  const { scrollYProgress } = useScroll({ target: ref, offset: ['start end', 'end start'] })

  return (
    <section ref={ref} id={id} className={`parallax-section ${className}`.trim()} data-preserve-3d={preserve3d}>
      <div className="parallax-section__layers">
        {layers.map((layer, index) => (
          <AnimatedLayer key={index} layer={layer} progress={scrollYProgress} index={index} />
        ))}
      </div>
      <div className="parallax-section__content">{children}</div>
    </section>
  )
}

interface ParallaxGalleryProps {
  items: Array<{ title: string; subtitle: string; description: string }>
}

export function ParallaxGallery({ items }: ParallaxGalleryProps) {
  const container = useRef<HTMLDivElement>(null)
  const { scrollYProgress } = useScroll({ target: container, offset: ['start end', 'end start'] })
  const y = useTransform(scrollYProgress, [0, 1], ['-10%', '10%'])
  const opacity = useTransform(scrollYProgress, [0, 0.5, 1], [0.4, 1, 0.4])

  return (
    <div ref={container} className="parallax-gallery">
      <motion.div className="parallax-gallery__rail" style={{ y, opacity }}>
        {items.map((item) => (
          <motion.article key={item.title} whileHover={{ scale: 1.03 }} className="parallax-gallery__item">
            <span className="subtitle">{item.subtitle}</span>
            <h4>{item.title}</h4>
            <p>{item.description}</p>
          </motion.article>
        ))}
      </motion.div>
    </div>
  )
}
