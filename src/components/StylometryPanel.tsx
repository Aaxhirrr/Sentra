import { useStylometry } from '../hooks/useInvestigation'

export function StylometryPanel() {
  const { data: profiles } = useStylometry()

  if (!profiles?.length) {
    return null
  }

  return (
    <section className="panel stylometry">
      <header className="panel-header">
        <h3>Campaign Fingerprint</h3>
        <span className="tag">Stylometry</span>
      </header>
      <div className="stylometry-grid">
        {profiles.map((profile) => (
          <article key={profile.source}>
            <header>
              <strong>{profile.source}</strong>
              <span>Sentiment {profile.sentiment.toFixed(2)}</span>
            </header>
            <dl>
              {Object.entries(profile.lexical_signature).map(([name, value]) => (
                <div key={name}>
                  <dt>{name}</dt>
                  <dd>{Math.round(value as number)}</dd>
                </div>
              ))}
            </dl>
            <footer>
              <span>Keywords: {profile.keywords.join(', ')}</span>
              {profile.comparison && <span className="overlap">Overlap: {profile.comparison}</span>}
            </footer>
          </article>
        ))}
      </div>
    </section>
  )
}
