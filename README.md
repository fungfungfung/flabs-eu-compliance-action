# F Labs EU AI Act & EmpCo Compliance Auditor (GitHub Action)

Zero-dependency CI/CD Action that pre-screens websites or built HTML (`dist/index.html`) for:

- **EU AI Act Article 50** (enforced Aug 2, 2026; fines up to EUR 15M or 3% global turnover) — undisclosed AI chatbot SDKs & synthetic media markings
- **EU EmpCo / ECGT Directive (EU) 2024/825** (enforced Sept 27, 2026; fines at least 4% turnover) — blacklisted offset-based "carbon neutral" claims & unsubstantiated generic green claims

> Technical pre-screening only. Not formal legal advice.

## Quick Start

```yaml
name: EU 2026 Compliance Check
on: [push, pull_request]

jobs:
  audit:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - name: Audit Website or HTML
        uses: fungfungfung/flabs-eu-compliance-action@v1
        with:
          url: 'https://example.com'
          min-score: '70'
          fail-on-error: 'false'
```

## F Labs Open-Source GitHub Action Suite

| Action | Focus | Free Web Tool |
| --- | --- | --- |
| [`flabs-eu-compliance-action`](https://github.com/fungfungfung/flabs-eu-compliance-action) | EU AI Act Art. 50 & Anti-Greenwashing | [/eu-ai-act-checker](https://eu-compliance-suite-api-w9d7.vercel.app/eu-ai-act-checker) |
| [`flabs-ai-search-audit-action`](https://github.com/fungfungfung/flabs-ai-search-audit-action) | `/llms.txt`, AI Bots & JSON-LD | [/llms-audit](https://eu-compliance-suite-api-w9d7.vercel.app/llms-audit) |
| [`flabs-mcp-security-action`](https://github.com/fungfungfung/flabs-mcp-security-action) | Remote MCP Security & Token Bloat | [/mcp-audit](https://eu-compliance-suite-api-w9d7.vercel.app/mcp-audit) |
| [`flabs-backtest-audit-action`](https://github.com/fungfungfung/flabs-backtest-audit-action) | Trading Backtest Realism & Slippage | [/backtest-audit](https://eu-compliance-suite-api-w9d7.vercel.app/backtest-audit) |

## Bulk Scanning & Production API

- **Apify Store (`$0.02/URL`)**: [EU AI Act Actor](https://apify.com/deft_pumice/eu-ai-act-article50-auditor) · [EmpCo Greenwashing Actor](https://apify.com/deft_pumice/eu-empco-greenwashing-auditor)
- **RapidAPI (`$19/mo`)**: [EU 2026 Compliance API](https://rapidapi.com/fungfungfung/api/eu-ai-act-and-anti-greenwashing-compliance-api)

## License

MIT — built by F Labs.
