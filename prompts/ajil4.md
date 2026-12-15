# Ajil 4 - Synthetic User Data & Quality Check Script
- AI assistant: Gemini (session 2026-12-15)

## Prompt v1
Generate a CSV dataset with header `name,email,age,country,role` and 20 rows of synthetic user records.
Do not include any real PII (no real people's names, emails, or personal data). Make values realistic-looking yet completely fictional.

## Prompt v2 (refined if any issue is found in v1)
Regenerate a clean 20-row CSV with header `name,email,age,country,role`.
Ensure: no PII, realistic yet completely fictional data, unique emails (case-insensitive), valid email format (`user@domain.tld`), integer `age` strictly between 1 and 119 (`0 < age < 120`), and no empty/whitespace-only fields.
