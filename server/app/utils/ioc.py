from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Iterable, List

IP_REGEX = re.compile(r"\b(?:(?:25[0-5]|2[0-4]\d|[01]?\d\d?)\.){3}(?:25[0-5]|2[0-4]\d|[01]?\d\d?)\b")
DOMAIN_REGEX = re.compile(r"\b(?:(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?)\.)+(?:[a-z]{2,})\b", re.IGNORECASE)
URL_REGEX = re.compile(r"https?://[\w\-./?=&%#]+", re.IGNORECASE)
EMAIL_REGEX = re.compile(r"[a-z0-9_.+-]+@[a-z0-9-]+\.[a-z0-9-.]+", re.IGNORECASE)
HASH_REGEX = re.compile(r"\b[a-fA-F0-9]{32,64}\b")


@dataclass(frozen=True)
class IOC:
    value: str
    type: str
    source: str
    context: str | None = None


def extract_iocs(text: str, source: str) -> List[IOC]:
    found: List[IOC] = []
    for pattern, ioc_type in (
        (URL_REGEX, 'url'),
        (IP_REGEX, 'ip'),
        (EMAIL_REGEX, 'email'),
        (DOMAIN_REGEX, 'domain'),
        (HASH_REGEX, 'hash'),
    ):
        for match in pattern.findall(text or ''):
            found.append(IOC(match.lower(), ioc_type, source))
    return found


def dedupe_iocs(iocs: Iterable[IOC]) -> List[IOC]:
    seen = {}
    for ioc in iocs:
        key = (ioc.value, ioc.type)
        if key not in seen:
            seen[key] = ioc
    return list(seen.values())
