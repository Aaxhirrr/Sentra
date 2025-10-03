export function MissionBrief() {
  return (
    <section className="panel mission-brief">
      <div className="panel-header">
        <h2>Mission Brief</h2>
        <span className="tag">Track 1 · T1 Escalation</span>
      </div>
      <p>
        You are embedded within WidgetCo&apos;s CSIRT. Two Tier-1 alerts escalated within minutes: a foreign
        authentication anomaly on MAIL-GW01 and a user-reported ransom note claiming sensitive document theft.
        Our war room ingests every artifact, correlates logs, emails, and ransom intel, and produces a live
        incident playbook.
      </p>
      <ul className="mission-objectives">
        <li>Rebuild the kill chain across mail gateway, service accounts, and lateral host pivots.</li>
        <li>Surface IOCs with MITRE ATT&amp;CK context and risk-driven prioritization.</li>
        <li>Auto-generate a DFIR report, control gap matrix, and remediation runbook.</li>
        <li>Demonstrate horizontal scale resilience with a live replay harness.</li>
      </ul>
      <footer>
        <span className="eta">Time-to-presentation: 4 hours ? current build rewinds the clock.</span>
      </footer>
    </section>
  )
}
