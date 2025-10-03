from __future__ import annotations

from zoneinfo import ZoneInfo
import json
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import networkx as nx
import pandas as pd
from bs4 import BeautifulSoup
from email import policy
from email.parser import BytesParser
from textblob import TextBlob
from textblob.exceptions import MissingCorpusError

from app.core.config import get_settings
from app.schemas.models import (
    EventModel,
    GraphEdge,
    GraphNode,
    GraphResponse,
    IOCModel,
    ReportResponse,
    ReportSection,
    StylometryProfile,
    TimelineEntry,
)
from app.services.rules import Rule, build_rules
from app.utils.ioc import IOC, dedupe_iocs, extract_iocs
from app.utils.time import parse_datetime, to_iso

SEVERITY_ORDER = {"info": 0, "low": 1, "medium": 2, "high": 3, "critical": 4}


@dataclass
class DetectionFinding:
    rule: Rule
    context: str


@dataclass
class ArtifactRecord:
    id: str
    artifact_type: str
    title: str
    body: str
    metadata: Dict[str, str] = field(default_factory=dict)


class DataRepository:
    def __init__(self) -> None:
        self.settings = get_settings()
        self.data_root: Path = self.settings.data_root
        self.rules: List[Rule] = build_rules()
        self.events: List[EventModel] = []
        self.iocs: List[IOCModel] = []
        self.timeline: List[TimelineEntry] = []
        self.graph: Optional[GraphResponse] = None
        self.stylometry: List[StylometryProfile] = []
        self.findings: Dict[str, List[DetectionFinding]] = {}
        self.artifacts: List[ArtifactRecord] = []
        self.loaded_at: Optional[datetime] = None

    # ------------------------------------------------------------------
    # Lifecycle
    # ------------------------------------------------------------------
    def load(self) -> None:
        if not self.data_root.exists():
            raise FileNotFoundError(f"Data root {self.data_root} does not exist")

        # clear previous state
        self.events.clear()
        self.iocs.clear()
        self.timeline.clear()
        self.graph = None
        self.stylometry.clear()
        self.findings.clear()
        self.artifacts.clear()

        for artifact in sorted(self.data_root.rglob('*')):
            if not artifact.is_file():
                continue
            suffix = artifact.suffix.lower()
            if suffix in {'.csv', '.xlsx'}:
                self._ingest_table(artifact)
            elif suffix == '.eml':
                self._ingest_email(artifact)
            elif suffix == '.txt' and 'ransom' in artifact.name.lower():
                self._ingest_ransom_note(artifact)

        self._finalize_iocs()
        self._build_graph()
        self._build_timeline()
        self._compute_stylometry()
        self.loaded_at = datetime.now(tz=ZoneInfo('UTC'))

    # ------------------------------------------------------------------
    # Ingestion helpers
    # ------------------------------------------------------------------
    def _read_csv(self, path: Path) -> pd.DataFrame:
        for encoding in ('utf-8', 'utf-8-sig', 'cp1252'):
            try:
                return pd.read_csv(path, dtype=str, encoding=encoding, on_bad_lines='skip').fillna('')
            except UnicodeDecodeError:
                continue
        raise

    def _read_excel(self, path: Path) -> pd.DataFrame:
        return pd.read_excel(path, dtype=str).fillna('')

    def _ingest_table(self, path: Path) -> None:
        if path.suffix.lower() == '.xlsx':
            df = self._read_excel(path)
        else:
            df = self._read_csv(path)

        for _, row in df.iterrows():
            payload = {k: ('' if pd.isna(v) else str(v)) for k, v in row.to_dict().items()}
            timestamp = parse_datetime(payload.get('TimeCreated', ''), self.settings.timezone)
            if not timestamp:
                continue
            event_id = f"log-{len(self.events)+1}"
            findings = self._evaluate_rules(payload)
            self.findings[event_id] = findings

            risk_score, severity, tactics, techniques = self._summarize_findings(findings)
            summary = self._build_summary(payload, findings)
            details = json.dumps({k: v for k, v in payload.items() if v}, indent=2)

            event_iocs = self._extract_event_iocs(payload, event_id)
            self.iocs.extend(event_iocs)

            event = EventModel(
                id=event_id,
                timestamp=timestamp,
                log_type=payload.get('LogType', 'Unknown'),
                host=payload.get('Host') or None,
                user=payload.get('User') or None,
                process=payload.get('ProcessName') or None,
                command_line=payload.get('CommandLine') or None,
                summary=summary,
                details=details,
                risk_score=risk_score,
                severity=severity,
                tactics=tactics,
                techniques=techniques,
                related_iocs=[IOCModel(**ioc.__dict__) for ioc in event_iocs],
            )
            self.events.append(event)

    def _ingest_email(self, path: Path) -> None:
        with path.open('rb') as handle:
            message = BytesParser(policy=policy.default).parse(handle)
        body = self._extract_email_body(message)
        metadata = {
            'from': message.get('From', ''),
            'to': message.get('To', ''),
            'subject': message.get('Subject', ''),
            'date': message.get('Date', ''),
            'reply_to': message.get('Reply-To', ''),
        }
        artifact_id = f"email-{len(self.artifacts)+1}"
        artifact = ArtifactRecord(
            id=artifact_id,
            artifact_type='email',
            title=metadata['subject'],
            body=body,
            metadata=metadata,
        )
        self.artifacts.append(artifact)

        payload = {'artifact_type': 'email', 'body': body, **metadata}
        findings = self._evaluate_rules(payload)
        self.findings[artifact_id] = findings
        risk_score, severity, tactics, techniques = self._summarize_findings(findings)
        event_iocs = dedupe_iocs(extract_iocs(body, source=artifact_id))
        self.iocs.extend(event_iocs)

        timestamp = parse_datetime(metadata.get('date', ''), self.settings.timezone) or datetime.now(tz=ZoneInfo('UTC'))
        event = EventModel(
            id=artifact_id,
            timestamp=timestamp,
            log_type='Email',
            user=metadata.get('to'),
            summary=f"Email: {metadata.get('subject', 'Unknown subject')}",
            details=json.dumps(metadata, indent=2),
            risk_score=risk_score,
            severity=severity,
            tactics=tactics,
            techniques=techniques,
            related_iocs=[IOCModel(**ioc.__dict__) for ioc in event_iocs],
        )
        self.events.append(event)

    def _ingest_ransom_note(self, path: Path) -> None:
        text = path.read_text(encoding='utf-8', errors='ignore')
        artifact_id = f"ransom-{len(self.artifacts)+1}"
        artifact = ArtifactRecord(
            id=artifact_id,
            artifact_type='ransom_note',
            title=path.name,
            body=text,
            metadata={'path': str(path)},
        )
        self.artifacts.append(artifact)

        payload = {'artifact_type': 'ransom_note', 'body': text}
        findings = self._evaluate_rules(payload)
        self.findings[artifact_id] = findings
        risk_score, severity, tactics, techniques = self._summarize_findings(findings)
        event_iocs = dedupe_iocs(extract_iocs(text, source=artifact_id))
        self.iocs.extend(event_iocs)

        event = EventModel(
            id=artifact_id,
            timestamp=datetime.now(tz=ZoneInfo('UTC')),
            log_type='Artifact',
            summary='Ransom note received',
            details=text,
            risk_score=risk_score,
            severity=severity,
            tactics=tactics,
            techniques=techniques,
            related_iocs=[IOCModel(**ioc.__dict__) for ioc in event_iocs],
        )
        self.events.append(event)

    # ------------------------------------------------------------------
    # Rule evaluation & enrichment
    # ------------------------------------------------------------------
    def _evaluate_rules(self, payload: Dict[str, str]) -> List[DetectionFinding]:
        matches: List[DetectionFinding] = []
        for rule in self.rules:
            try:
                if rule.matcher(payload):
                    matches.append(DetectionFinding(rule=rule, context=rule.context(payload)))
            except Exception:
                continue
        return matches

    def _summarize_findings(self, findings: List[DetectionFinding]) -> Tuple[float, str, List[str], List[str]]:
        if not findings:
            return 2.0, 'info', [], []
        total_weight = sum(f.rule.weight for f in findings)
        severity = max(findings, key=lambda f: SEVERITY_ORDER.get(f.rule.severity, 0)).rule.severity
        tactics = sorted({t for f in findings for t in f.rule.tactics})
        techniques = sorted({t for f in findings for t in f.rule.techniques})
        return total_weight, severity, tactics, techniques

    def _build_summary(self, payload: Dict[str, str], findings: List[DetectionFinding]) -> str:
        if findings:
            rule = findings[0].rule
            actor = payload.get('User') or payload.get('to') or payload.get('artifact_type', 'Activity')
            return f"{rule.name} involving {actor}"
        actor = payload.get('User') or payload.get('artifact_type', 'Activity')
        host = payload.get('Host')
        process = payload.get('ProcessName') or payload.get('LogType', 'Event')
        if host:
            return f"{actor} on {host} executed {process}"
        return f"{actor} triggered {process}"

    def _extract_event_iocs(self, payload: Dict[str, str], source_id: str) -> List[IOC]:
        corpus = ' '.join(str(v) for v in payload.values())
        return dedupe_iocs(extract_iocs(corpus, source=source_id))

    def _finalize_iocs(self) -> None:
        self.iocs = [IOCModel(**ioc.__dict__) for ioc in dedupe_iocs(self.iocs)]

    # ------------------------------------------------------------------
    # Graph & timeline
    # ------------------------------------------------------------------
    def _build_graph(self) -> None:
        graph = nx.MultiDiGraph()
        risk_map: Dict[str, float] = {}

        for event in self.events:
            event_node = f"event:{event.id}"
            graph.add_node(event_node, label=event.summary, type='event', severity=event.severity)
            risk_map[event_node] = max(risk_map.get(event_node, 0.0), event.risk_score)

            if event.user:
                user_id = f"user:{event.user.lower()}"
                graph.add_node(user_id, label=event.user, type='user')
                graph.add_edge(user_id, event_node, relation='initiated')
                risk_map[user_id] = max(risk_map.get(user_id, 0.0), event.risk_score)

            if event.host:
                host_id = f"host:{event.host.lower()}"
                graph.add_node(host_id, label=event.host, type='host')
                graph.add_edge(event_node, host_id, relation='touched_host')
                risk_map[host_id] = max(risk_map.get(host_id, 0.0), event.risk_score)

            if event.process:
                proc_id = f"process:{event.process.lower()}"
                graph.add_node(proc_id, label=event.process, type='process')
                graph.add_edge(event_node, proc_id, relation='executed_process')
                risk_map[proc_id] = max(risk_map.get(proc_id, 0.0), event.risk_score)

            for ioc in event.related_iocs:
                ioc_id = f"ioc:{ioc.type}:{ioc.value}"
                graph.add_node(ioc_id, label=ioc.value, type=ioc.type)
                graph.add_edge(event_node, ioc_id, relation='indicator')
                risk_map[ioc_id] = max(risk_map.get(ioc_id, 0.0), event.risk_score)

        nodes: List[GraphNode] = []
        for node_id, data in graph.nodes(data=True):
            nodes.append(GraphNode(
                id=node_id,
                label=data.get('label', node_id),
                type=data.get('type', 'unknown'),
                risk_score=risk_map.get(node_id, 0.0),
                properties=data,
            ))

        edges: List[GraphEdge] = []
        for idx, (src, dst, data) in enumerate(graph.edges(data=True)):
            risk = (risk_map.get(src, 0.0) + risk_map.get(dst, 0.0)) / 2
            edges.append(GraphEdge(
                id=f"edge-{idx+1}",
                source=src,
                target=dst,
                relation=data.get('relation', 'related'),
                risk_score=risk,
                properties=data,
            ))

        self.graph = GraphResponse(nodes=nodes, edges=edges)

    def _build_timeline(self) -> None:
        entries: List[TimelineEntry] = []
        for event in sorted(self.events, key=lambda e: e.timestamp):
            entries.append(TimelineEntry(
                id=f"timeline:{event.id}",
                timestamp=event.timestamp,
                title=event.summary,
                subtitle=(event.details or '')[:140],
                category=event.severity,
                risk_score=event.risk_score,
                severity=event.severity,
                event_ids=[event.id],
            ))
        self.timeline = entries

    # ------------------------------------------------------------------
    # Stylometry
    # ------------------------------------------------------------------
    def _compute_stylometry(self) -> None:
        profiles: List[StylometryProfile] = []
        for artifact in self.artifacts:
            tokens = [token for token in artifact.body.replace('\n', ' ').split(' ') if token]
            keyword_candidates = [token.strip('.,:;"\'').lower() for token in tokens if len(token) > 6]
            keywords = sorted(set(keyword_candidates))[:15]
            try:
                sentiment = float(TextBlob(artifact.body).sentiment.polarity)
            except MissingCorpusError:
                sentiment = 0.0
            lexical_signature = {
                'word_count': len(tokens),
                'sentence_count': max(1, artifact.body.count('.') + artifact.body.count('!') + artifact.body.count('?')),
                'avg_word_length': sum(len(token) for token in tokens) / max(len(tokens), 1),
            }
            profiles.append(StylometryProfile(
                source=artifact.id,
                lexical_signature=lexical_signature,
                sentiment=sentiment,
                keywords=keywords,
                comparison=None,
            ))
        for profile in profiles:
            overlaps = []
            for other in profiles:
                if other is profile:
                    continue
                overlap = set(profile.keywords) & set(other.keywords)
                if overlap:
                    overlaps.append(f"{other.source}: {', '.join(sorted(overlap))}")
            profile.comparison = '; '.join(overlaps) if overlaps else None
        self.stylometry = profiles
    def _extract_email_body(self, message) -> str:
        if message.is_multipart():
            for part in message.walk():
                if part.get_content_type() == 'text/html':
                    return BeautifulSoup(part.get_content(), 'html.parser').get_text('\n')
                if part.get_content_type() == 'text/plain':
                    return part.get_content()
        body = message.get_body(preferencelist=('html', 'plain'))
        if body:
            if body.get_content_type() == 'text/html':
                return BeautifulSoup(body.get_content(), 'html.parser').get_text('\n')
            return body.get_content()
        return ''

    # ------------------------------------------------------------------
    # Accessors
    # ------------------------------------------------------------------
    def get_events(self) -> List[EventModel]:
        if not self.events:
            self.load()
        return self.events

    def get_timeline(self) -> List[TimelineEntry]:
        if not self.timeline:
            self.load()
        return self.timeline

    def get_graph(self) -> GraphResponse:
        if not self.graph:
            self.load()
        return self.graph

    def get_iocs(self) -> List[IOCModel]:
        if not self.iocs:
            self.load()
        return self.iocs

    def get_stylometry(self) -> List[StylometryProfile]:
        if not self.stylometry:
            self.load()
        return self.stylometry

    # ------------------------------------------------------------------
    # Reporting
    # ------------------------------------------------------------------
    def generate_report(self) -> ReportResponse:
        if not self.events:
            self.load()
        sections = [
            ReportSection(title='Executive Summary', body=self._build_exec_summary()),
            ReportSection(title='Incident Details', body=self._build_incident_details()),
            ReportSection(title='Impact Assessment', body=self._build_impact_assessment()),
            ReportSection(title='Response Recommendations', body=self._build_recommendations()),
        ]
        return ReportResponse(
            sections=sections,
            timeline=self.timeline,
            iocs=self.iocs,
            recommendations=self._list_prioritized_actions(),
            control_gaps=self._identify_control_gaps(),
        )

    def _build_exec_summary(self) -> str:
        if not self.events:
            return 'No data ingested.'
        critical_events = [e for e in self.events if SEVERITY_ORDER.get(e.severity, 0) >= SEVERITY_ORDER['high']]
        first = critical_events[0] if critical_events else self.events[0]
        last = critical_events[-1] if critical_events else self.events[-1]
        return (
            f"WidgetCo detected a coordinated intrusion spanning {to_iso(first.timestamp)} to {to_iso(last.timestamp)} "
            f"including phishing, credential abuse, privilege escalation, and extortion communications by threat actor 'Unit Sparky'."
        )

    def _build_incident_details(self) -> str:
        lines = []
        for event in self.events[:12]:
            lines.append(f"- {to_iso(event.timestamp)} â€” {event.summary} (Risk {event.risk_score:.1f})")
        return '\n'.join(lines)

    def _build_impact_assessment(self) -> str:
        hosts = sorted({e.host for e in self.events if e.host})
        users = sorted({e.user for e in self.events if e.user})
        return (
            f"Hosts impacted: {', '.join(hosts)}\n"
            f"Users impacted: {', '.join(users)}\n"
            "Evidence suggests potential data staging and exfiltration via external domains referenced in proxy logs."
        )

    def _build_recommendations(self) -> str:
        return '\n'.join(self._list_prioritized_actions())

    def _list_prioritized_actions(self) -> List[str]:
        return [
            "Disable accounts jhipps, jsmith, svc_backup, svc_admin pending credential rotation.",
            "Isolate hosts WIN-HOST01, WIN-HOST06, MAIL-GW01 for forensic acquisition.",
            "Audit and reset Kerberos tickets; enforce MFA on privileged accounts.",
            "Implement detections for encoded PowerShell, temp directory rundll32, Domain Admin group changes.",
            "Coordinate communications plan for extortion threat; prepare legal notification workflow.",
        ]

    def _identify_control_gaps(self) -> List[str]:
        return [
            "Service accounts lack MFA and behavioral analytics coverage, enabling privilege escalation.",
            "Outbound proxy controls insufficient to block data staging to public cloud services.",
            "Privilege change alerts not integrated with escalation workflow, delaying response.",
        ]


repository = DataRepository()





