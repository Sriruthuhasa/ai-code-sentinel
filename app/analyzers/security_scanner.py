"""Pattern-based security scanner for multi-language PR diffs."""
import re
from dataclasses import dataclass

@dataclass
class SecurityFinding:
    line: int
    severity: str
    pattern_id: str
    description: str
    snippet: str

PATTERNS = [
    (r'password\s*=\s*["\'][^"\']{4,}["\']', "HIGH", "SEC001", "Hardcoded password detected"),
    (r'api[_-]?key\s*=\s*["\'][^"\']{8,}["\']', "HIGH", "SEC002", "Hardcoded API key detected"),
    (r'secret\s*=\s*["\'][^"\']{8,}["\']', "HIGH", "SEC003", "Hardcoded secret detected"),
    (r'(BEGIN\s+(RSA|EC|OPENSSH)\s+PRIVATE\s+KEY)', "CRITICAL", "SEC004", "Private key in source code"),
    (r'(?i)(SELECT|INSERT|UPDATE|DELETE).+\+\s*\w', "MEDIUM", "SEC005", "Potential SQL injection via string concat"),
    (r'innerHTML\s*=\s*(?![\"\`])', "MEDIUM", "SEC006", "Potential XSS via innerHTML assignment"),
    (r'verify\s*=\s*False', "HIGH", "SEC007", "SSL certificate verification disabled"),
    (r'DEBUG\s*=\s*True', "MEDIUM", "SEC008", "Debug mode enabled (check before deploy)"),
    (r'(0\.0\.0\.0|ALLOWED_HOSTS\s*=\s*\[[\'"]\*)', "LOW", "SEC009", "Permissive host/bind configuration"),
    (r'(md5|sha1)\s*\(', "MEDIUM", "SEC010", "Weak cryptographic hash function"),
]

def scan_diff(diff_text: str) -> list[SecurityFinding]:
    findings = []
    for i, line in enumerate(diff_text.splitlines(), 1):
        if not line.startswith("+"):
            continue
        clean = line[1:]
        for pattern, severity, pid, desc in PATTERNS:
            if re.search(pattern, clean, re.IGNORECASE):
                findings.append(SecurityFinding(
                    line=i, severity=severity, pattern_id=pid,
                    description=desc, snippet=clean[:120]
                ))
    return findings
