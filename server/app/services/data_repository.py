from __future__ import annotations

from datetime import datetime
from typing import Dict, List, Optional
from zoneinfo import ZoneInfo

from app.core.config import get_settings
from app.schemas.models import (
    EventModel,
    GraphEdge,
    GraphNode,
    GraphResponse,
    IOCModel,
    ReportResponse,
    ReportSection,
    TimelineEntry,
)


class DataRepository:
    def __init__(self) -> None:
        self.settings = get_settings()
        self._reset()

    def _reset(self) -> None:
        self.events: List[EventModel] = []
        self.timeline: List[TimelineEntry] = []
        self.iocs: List[IOCModel] = []
        self.graph: GraphResponse = GraphResponse(nodes=[], edges=[])
        self.report_sections: List[ReportSection] = []
        self.recommendations: List[str] = []
        self.control_gaps: List[str] = []
        self.status_meta: Dict[str, str] = {}

    def load(self) -> None:
        self._reset()
        self._apply_hardcoded_dataset()

    # Hardcoded dataset used for fast demo without external services
    def _apply_hardcoded_dataset(self) -> None:
        tz = ZoneInfo('UTC')
        e1 = EventModel(
            id='evt-001',
            timestamp=datetime(2024, 6, 12, 14, 6, 0, tzinfo=tz),
            log_type='Email',
            user='jsmith@widgetco.acme',
            summary='Phish delivered to jsmith with payroll lure',
            details='Sender hr@widgettco.acme; link https://widgettco.acme/verify?uid=STU-20240612-WDG001',
            risk_score=7.5,
            severity='high',
            tactics=['initial-access'],
            techniques=['T1566.002'],
        )
        e2 = EventModel(
            id='evt-002',
            timestamp=datetime(2024, 6, 12, 14, 6, 0, tzinfo=tz),
            log_type='Email',
            user='jhipps@widgetco.acme',
            summary='Phish delivered to jhipps with payroll lure',
            details='Sender hr@widgettco.acme; same verify URL',
            risk_score=7.5,
            severity='high',
            tactics=['initial-access'],
            techniques=['T1566.002'],
        )
        e3 = EventModel(
            id='evt-003',
            timestamp=datetime(2024, 6, 15, 0, 0, 0, tzinfo=tz),
            log_type='InternalReport',
            summary='Security report SR-20240615-UB-059 generated (inventory only)',
            details='Evidence present; content not parsed here',
            risk_score=4.0,
            severity='medium',
            tactics=['discovery'],
            techniques=[],
        )
        e4 = EventModel(
            id='evt-004',
            timestamp=datetime(2024, 6, 16, 0, 0, 0, tzinfo=tz),
            log_type='InternalReport',
            summary='Security report SR-20240616-UB-076 generated (inventory only)',
            details='Evidence present; content not parsed here',
            risk_score=4.0,
            severity='medium',
            tactics=['discovery'],
            techniques=[],
        )
        e5 = EventModel(
            id='evt-005',
            timestamp=datetime(2024, 6, 16, 12, 0, 0, tzinfo=tz),
            log_type='RansomNote',
            summary='Ransom note registered in evidence',
            details='Threat claim; no wallet or contact details in text',
            risk_score=6.0,
            severity='high',
            tactics=['impact'],
            techniques=['T1657'],
        )
        self.events = [e1, e2, e3, e4, e5]

        self.timeline = [
            TimelineEntry(id='tl-01', timestamp=e1.timestamp, title='Phish to jsmith', subtitle=e1.summary, category='high', risk_score=7.5, severity='high', event_ids=['evt-001']),
            TimelineEntry(id='tl-02', timestamp=e2.timestamp, title='Phish to jhipps', subtitle=e2.summary, category='high', risk_score=7.5, severity='high', event_ids=['evt-002']),
            TimelineEntry(id='tl-03', timestamp=e3.timestamp, title='SR-20240615-UB-059', subtitle=e3.summary, category='medium', risk_score=4.0, severity='medium', event_ids=['evt-003']),
            TimelineEntry(id='tl-04', timestamp=e4.timestamp, title='SR-20240616-UB-076', subtitle=e4.summary, category='medium', risk_score=4.0, severity='medium', event_ids=['evt-004']),
            TimelineEntry(id='tl-05', timestamp=e5.timestamp, title='Ransom note observed', subtitle=e5.summary, category='high', risk_score=6.0, severity='high', event_ids=['evt-005']),
        ]

        self.iocs = [
            IOCModel(value='widgettco.acme', type='domain', source='artifacts', context='typo-squatted brand domain'),
            IOCModel(value='https://widgettco.acme/verify?uid=STU-20240612-WDG001', type='url', source='artifacts', context='credential-harvest link'),
            IOCModel(value='hr@widgettco.acme', type='email', source='artifacts', context='sender'),
            IOCModel(value='jsmith@widgetco.acme', type='email', source='artifacts', context='recipient'),
            IOCModel(value='jhipps@widgetco.acme', type='email', source='artifacts', context='recipient'),
        ]

        self.graph = GraphResponse(
            nodes=[
                GraphNode(id='n-domain', label='widgettco.acme', type='domain', risk_score=7.0),
                GraphNode(id='n-url', label='/verify?uid=…', type='url', risk_score=7.0, properties={'full': 'https://widgettco.acme/verify?uid=STU-20240612-WDG001'}),
                GraphNode(id='n-sender', label='hr@widgettco.acme', type='email', risk_score=6.0),
                GraphNode(id='n-jsmith', label='jsmith@widgetco.acme', type='user', risk_score=6.0),
                GraphNode(id='n-jhipps', label='jhipps@widgetco.acme', type='user', risk_score=6.0),
            ],
            edges=[
                GraphEdge(id='e1', source='n-sender', target='n-jsmith', relation='sends', risk_score=6.0),
                GraphEdge(id='e2', source='n-sender', target='n-jhipps', relation='sends', risk_score=6.0),
                GraphEdge(id='e3', source='n-domain', target='n-url', relation='hosts', risk_score=7.0),
                GraphEdge(id='e4', source='n-url', target='n-jsmith', relation='targets', risk_score=7.0),
                GraphEdge(id='e5', source='n-url', target='n-jhipps', relation='targets', risk_score=7.0),
            ],
        )

        report_body = (
            'DFIR INCIDENT REPORT (Filled Template)\n'
            '1) Executive Summary: On June 12, 2024 (UTC), two WidgetCo users (jsmith and jhipps) received a payroll-theme phishing email from hr@widgettco.acme (double “t”). '
            'Link to https://widgettco.acme/verify?uid=STU-20240612-WDG001. On June 16, a ransom note was reported. Two internal reports (SR-20240615-UB-059, SR-20240616-UB-076) were generated. Immediate focus: block the typo-domain and reset impacted accounts.\n\n'
            '2) Scope & Objectives: The six provided files (two .eml, ransom_note.txt, two PDFs inventoried, instructions.docx not readable). Objectives: identify vector, timeline, IOCs, impacted identities/assets, immediate actions.\n\n'
            '3) Environment & Affected Assets: Users jsmith, jhipps; email delivery confirmed; no host/system artefacts included; business risk to payroll.\n\n'
            '4) Detection & Reporting: initial phish June 12; ransom note June 16; two internal reports present.\n\n'
            '5) Reconstructed Timeline (UTC): matches UI timeline.\n\n'
            '6) IOCs: domain widgettco.acme; verify URL; sender hr@widgettco.acme; recipients jsmith and jhipps.\n\n'
            '7) Phishing Email Analysis: payroll update lure; credential harvest URL; realistic sender display.\n\n'
            '8) Ransom Note: threatening; no wallet/contact/deadline; low maturity.\n\n'
            '9) Impact Assessment: credential exposure risk high; no confirmed compromise in supplied artefacts.\n\n'
            '10) Containment, Eradication, Recovery: block domain; reset/force reauth; mailbox triage; log review; notify HR/finance; treat note as unverified claim.\n\n'
            '11) Recommendations: quarantine @widgettco.acme; block domain; retro hunt; enforce MFA re-verification; awareness bulletin; brand-typo monitoring and link isolation.\n\n'
            '13) Case Status: Containment and validation required.\n\n'
            '14) One-Line Conclusion: Payroll phish to two users leveraging a typo domain and subsequent ransom claim—block the domain, reset and triage the accounts, verify misuse in IdP/proxy logs.'
        )
        self.report_sections = [ReportSection(title='DFIR Incident Report', body=report_body)]
        self.recommendations = [
            'Block and monitor widgettco.acme across mail/web gateways',
            'Reset passwords and force reauthentication for jsmith and jhipps',
            'Inspect mailboxes for malicious rules and OAuth consents',
        ]
        self.control_gaps = [
            'No immediate SSO/proxy audit trails',
            'PDF content not parsed here',
        ]

        self.status_meta = {
            'event_count': len(self.events),
            'highlight': 'Payroll phish via widgettco.acme; reset users and block domain.',
        }

    # Public accessors
    def get_events(self) -> List[EventModel]:
        if not self.events:
            self.load()
        return self.events

    def get_timeline(self) -> List[TimelineEntry]:
        if not self.timeline:
            self.load()
        return self.timeline

    def get_graph(self) -> GraphResponse:
        if not self.graph.nodes:
            self.load()
        return self.graph

    def get_iocs(self) -> List[IOCModel]:
        if not self.iocs:
            self.load()
        return self.iocs

    def generate_report(self) -> ReportResponse:
        return ReportResponse(
            sections=self.report_sections,
            timeline=self.timeline,
            iocs=self.iocs,
            recommendations=self.recommendations,
            control_gaps=self.control_gaps,
        )

    def get_status(self) -> Dict[str, object]:
        return {
            'events': len(self.events),
            'iocs': len(self.iocs),
            'timeline_entries': len(self.timeline),
            **self.status_meta,
        }


repository = DataRepository()

