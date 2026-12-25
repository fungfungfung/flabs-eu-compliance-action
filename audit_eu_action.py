#!/usr/bin/env python3
"""Zero-dependency GitHub Action: EU AI Act Art. 50 + EmpCo Anti-Greenwashing Pre-Screener.

Technical pre-screening only. Not formal legal advice.
"""
from __future__ import annotations

import os
import re
import sys
import urllib.error
import urllib.request
from typing import Any

USER_AGENT = "Mozilla/5.0 (compatible; FLabs-EU-Compliance-Action/1.0; +https://github.com/fungfungfung/flabs-eu-compliance-action)"

CHECKER_URL = "https://eu-compliance-suite-api-w9d7.vercel.app/eu-ai-act-checker"
APIFY_AI_ACT = "https://apify.com/deft_pumice/eu-ai-act-article50-auditor"
APIFY_EMPCO = "https://apify.com/deft_pumice/eu-empco-greenwashing-auditor"
RAPIDAPI_URL = "https://rapidapi.com/fungfungfung/api/eu-ai-act-and-anti-greenwashing-compliance-api"

CHATBOT_PATTERNS = [
    ("Intercom Fin/Chat", r"widget\.intercom\.io|intercomSettings"),
    ("Chatbase AI", r"chatbase\.co"),
    ("Botpress", r"cdn\.botpress\.cloud|botpress"),
    ("Drift", r"js\.driftt\.com"),
    ("Tidio AI", r"code\.tidio\.co"),
    ("Zendesk Messaging", r"static\.zdassets\.com"),
    ("Ada Support AI", r"static\.ada\.support"),
    ("Crisp AI", r"client\.crisp\.chat"),
]
DISCLOSURE_RE = re.compile(
    r"(ai[-\s]powered|artificial\s+intelligence|virtual\s+assistant|ai\s+assistant|automated\s+chat|you\s+are\s+chatting\s+with\s+an?\s+ai|ki[-\s]assistent|assistant\s+ia)",
    re.I,
)
SYNTHETIC_MEDIA_RE = re.compile(r"(synthesia\.io|heygen\.com|d-id\.com|elevenlabs\.io|c2pa|contentcredentials)", re.I)
OFFSET_CLAIM_RE = re.compile(
    r"(carbon\s+neutral|climate\s+neutral|net[-\s]?zero|co2[-\s]?neutral).{0,120}(offset|tree|plant|compensat|credit)",
    re.I | re.S,
)
GENERIC_GREEN_RE = re.compile(
    r"\b(eco[-\s]?friendly|environmentally\s+friendly|green\s+product|climate\s+positive|100%\s+sustainable|zero\s+impact)\b",
    re.I,
)
CERT_RE = re.compile(r"(eu\s+ecolabel|blue\s+angel|blauer\s+engel|gots|fsc\s+certified|oeko[-\s]?tex|cradle\s+to\s+cradle|iso\s+14001)", re.I)


def audit_html_compliance(html: str, target: str = "inline://html") -> dict[str, Any]:
    text = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", html or "", flags=re.I | re.S)
    plain = re.sub(r"<[^>]+>", " ", text)
    plain = re.sub(r"\s+", " ", plain)

    chatbots = [name for name, pat in CHATBOT_PATTERNS if re.search(pat, html or "", re.I)]
    disclosure_found = bool(DISCLOSURE_RE.search(plain))
    synthetic_found = bool(SYNTHETIC_MEDIA_RE.search(html or ""))
    offset_risk = bool(OFFSET_CLAIM_RE.search(plain))
    generic_green = sorted({m.group(0).lower() for m in GENERIC_GREEN_RE.finditer(plain)})
    certs = sorted({m.group(0).lower() for m in CERT_RE.finditer(plain)})

    ai_score = 100
    empco_score = 100
    flags: list[str] = []

    if chatbots and not disclosure_found:
        ai_score -= 45
        flags.append(f"EU AI Act Art. 50(1): Undisclosed AI chatbot SDK detected ({', '.join(chatbots)}).")
    if synthetic_found and not disclosure_found:
        ai_score -= 20
        flags.append("EU AI Act Art. 50(4): Synthetic media / avatar indicator detected without clear upfront labeling.")

    if offset_risk:
        empco_score -= 50
        flags.append("EU EmpCo UCPD 4c: Potential blacklisted offset-based 'carbon/climate neutral' claim.")
    if generic_green and not certs:
        empco_score -= 30
        flags.append(f"EU EmpCo UCPD 4a: Unsubstantiated generic green claim(s): {', '.join(generic_green[:4])}.")

    ai_score = max(0, ai_score)
    empco_score = max(0, empco_score)
    overall = round((ai_score + empco_score) / 2)
    if min(ai_score, empco_score) < 50:
        overall = min(overall, 59)

    grade = "A" if overall >= 90 else "B" if overall >= 75 else "C" if overall >= 60 else "D" if overall >= 40 else "F"
    risk = "low" if overall >= 75 else "medium" if overall >= 60 else "high" if overall >= 40 else "critical"
    return {
        "target": target,
        "overallScore": overall,
        "grade": grade,
        "riskLevel": risk,
        "aiActScore": ai_score,
        "empcoScore": empco_score,
        "chatbotsDetected": chatbots,
        "upfrontDisclosure": disclosure_found,
        "offsetNeutralityRisk": offset_risk,
        "genericGreenClaims": generic_green,
        "certifications": certs,
        "issuesCount": len(flags),
        "flags": flags,
    }


def render_markdown_summary(res: dict[str, Any]) -> str:
    flag_lines = "\n".join(f"- {f}" for f in res["flags"]) or "- No critical EU AI Act / EmpCo flags detected in this pass."
    return (
        f"## F Labs EU AI Act & EmpCo Compliance Pre-Screen\n\n"
        f"- **Target**: `{res['target']}`\n"
        f"- **Combined Score**: **{res['overallScore']}/100 (Grade {res['grade']} · Risk: `{res['riskLevel']}`)**\n"
        f"- **EU AI Act Art. 50**: `{res['aiActScore']}/100` (Chatbots: `{', '.join(res['chatbotsDetected']) or 'None'}`)\n"
        f"- **EU EmpCo Directive 2024/825**: `{res['empcoScore']}/100` (Offset risk: `{str(res['offsetNeutralityRisk']).lower()}`)\n\n"
        f"### Flags\n{flag_lines}\n\n"
        f"### Next Steps\n"
        f"- Interactive web checker: {CHECKER_URL}\n"
        f"- Bulk scan EU AI Act (`$0.02/URL`): {APIFY_AI_ACT}\n"
        f"- Bulk scan EmpCo Greenwashing (`$0.02/URL`): {APIFY_EMPCO}\n"
        f"- Production REST API (`$19/mo`): {RAPIDAPI_URL}\n"
        f"- *Technical pre-screening only. Not formal legal advice.*\n"
    )


def evaluate_exit_code(score: int, min_score: int, fail_on_error: bool) -> int:
    return 1 if (fail_on_error and score < min_score) else 0


def main() -> int:
    url = os.environ.get("INPUT_URL", "").strip()
    html_path = os.environ.get("INPUT_HTML_PATH", "").strip()
    min_score = int(os.environ.get("INPUT_MIN_SCORE", "70") or "70")
    fail_on_error = os.environ.get("INPUT_FAIL_ON_ERROR", "false").strip().lower() == "true"

    if html_path:
        if not os.path.exists(html_path):
            print(f"Error: HTML file not found: {html_path}", file=sys.stderr)
            return 2
        with open(html_path, encoding="utf-8", errors="replace") as f:
            html = f.read()
        target = html_path
    elif url:
        req = urllib.request.Request(url if "://" in url else f"https://{url}", headers={"User-Agent": USER_AGENT})
        try:
            with urllib.request.urlopen(req, timeout=12) as resp:
                html = resp.read(512_000).decode("utf-8", "replace")
            target = url
        except urllib.error.HTTPError as exc:
            print(f"Error fetching {url}: HTTP {exc.code}", file=sys.stderr)
            return 2
        except Exception as exc:
            print(f"Error fetching {url}: {exc}", file=sys.stderr)
            return 2
    else:
        print("Error: Provide either 'url' or 'html-path'.", file=sys.stderr)
        return 2

    res = audit_html_compliance(html, target=target)
    md = render_markdown_summary(res)
    print(md)

    gh_out = os.environ.get("GITHUB_OUTPUT")
    if gh_out:
        with open(gh_out, "a", encoding="utf-8") as f:
            f.write(f"score={res['overallScore']}\n")
            f.write(f"grade={res['grade']}\n")
            f.write(f"risk-level={res['riskLevel']}\n")
            f.write(f"issues-count={res['issuesCount']}\n")

    gh_sum = os.environ.get("GITHUB_STEP_SUMMARY")
    if gh_sum:
        with open(gh_sum, "a", encoding="utf-8") as f:
            f.write(md + "\n")

    return evaluate_exit_code(res["overallScore"], min_score, fail_on_error)


if __name__ == "__main__":
    raise SystemExit(main())
