from __future__ import annotations

from dataclasses import dataclass
from typing import Callable, Dict, List


@dataclass
class Rule:
    id: str
    name: str
    description: str
    severity: str
    weight: float
    tactics: List[str]
    techniques: List[str]
    matcher: Callable[[Dict[str, str]], bool]
    context: Callable[[Dict[str, str]], str]


def _contains(value: str | None, *needles: str) -> bool:
    if not value:
        return False
    lowered = value.lower()
    return any(needle in lowered for needle in needles)


def build_rules() -> List[Rule]:
    rules: List[Rule] = []

    rules.append(Rule(
        id='R001',
        name='Foreign Mail Gateway Login',
        description='Login to mail gateway from foreign IP address detected by UBA.',
        severity='high',
        weight=8.0,
        tactics=['TA0001', 'TA0003'],
        techniques=['T1078'],
        matcher=lambda row: row.get('Host', '').lower() == 'mail_gw01' and row.get('ClientAddress', '').startswith('66.'),
        context=lambda row: f"Foreign IP {row.get('ClientAddress')} accessed {row.get('Host')} as {row.get('User')}"
    ))

    rules.append(Rule(
        id='R002',
        name='Encoded PowerShell Execution',
        description='PowerShell launched with encoded command.',
        severity='critical',
        weight=9.5,
        tactics=['TA0002', 'TA0008'],
        techniques=['T1059.001'],
        matcher=lambda row: _contains(row.get('ProcessName'), 'powershell') and _contains(row.get('CommandLine'), '-enc', '-encodedcommand'),
        context=lambda row: row.get('CommandLine', '')[:200]
    ))

    rules.append(Rule(
        id='R003',
        name='Rundll32 Persistence',
        description='Rundll32 executed from temporary directory.',
        severity='high',
        weight=8.5,
        tactics=['TA0003', 'TA0004'],
        techniques=['T1112'],
        matcher=lambda row: _contains(row.get('ProcessName'), 'rundll32') and _contains(row.get('CommandLine'), 'temp'),
        context=lambda row: row.get('CommandLine', '')
    ))

    rules.append(Rule(
        id='R004',
        name='Domain Admins Modification',
        description='Net group command modifying Domain Admins group.',
        severity='critical',
        weight=9.8,
        tactics=['TA0004', 'TA0006'],
        techniques=['T1098'],
        matcher=lambda row: _contains(row.get('CommandLine'), 'net group', 'domain admins'),
        context=lambda row: row.get('CommandLine', '')
    ))

    rules.append(Rule(
        id='R005',
        name='Suspicious External Domain Access',
        description='Outbound proxy connection to suspicious domain/IP.',
        severity='medium',
        weight=6.5,
        tactics=['TA0010'],
        techniques=['T1041'],
        matcher=lambda row: row.get('LogType', '').lower() in {'webproxy', 'firewall'} and not row.get('ClientAddress', '').startswith('10.'),
        context=lambda row: f"Outbound request to {row.get('Host')} from {row.get('ClientAddress')}"
    ))

    rules.append(Rule(
        id='R006',
        name='Service Account Ticket Spike',
        description='Service account performing unusual Kerberos operations.',
        severity='high',
        weight=7.5,
        tactics=['TA0003'],
        techniques=['T1550.003'],
        matcher=lambda row: row.get('LogType', '').lower() == 'kerberosaudit' and 'svc_' in row.get('User', '').lower(),
        context=lambda row: f"Kerberos ticket for {row.get('User')} from {row.get('ClientAddress')}"
    ))

    rules.append(Rule(
        id='R007',
        name='Suspicious Email URL',
        description='Phishing email with suspicious domain.',
        severity='medium',
        weight=6.0,
        tactics=['TA0001'],
        techniques=['T1566.002'],
        matcher=lambda row: row.get('artifact_type') == 'email' and _contains(row.get('body', ''), 'widgettco.acme'),
        context=lambda row: row.get('body', '')[:200]
    ))

    rules.append(Rule(
        id='R008',
        name='Ransom Note Discovery',
        description='Ransom note detected indicating data exfiltration.',
        severity='critical',
        weight=10.0,
        tactics=['TA0010', 'TA0040'],
        techniques=['T1657'],
        matcher=lambda row: row.get('artifact_type') == 'ransom_note',
        context=lambda row: row.get('body', '')[:200]
    ))

    return rules
