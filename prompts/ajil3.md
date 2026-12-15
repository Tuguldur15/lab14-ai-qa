# Ajil 3 - Self-Healing Locator vs Semantic Locator
- AI assistant: Gemini (session 2026-12-15)
- Goal: Propose a replacement locator for broken `#loginBtn` on `demo-v2.html` with confidence rationale, and compare against semantic locator `getByRole('button', { name: 'Нэвтрэх' })`.

## Prompt
Given the DOM of `demo-v2.html`, `#loginBtn` no longer exists. Propose a replacement locator to click the login submit button and explain the confidence rationale.

## AI Suggestion & Confidence Rationale
- Suggested locator: `locator('button.btn-primary[type="submit"]')` (or `getByRole('button', { name: 'Нэвтрэх' })`).
- Confidence rationale: In `demo-v2.html`, inside `<form class="auth-form">`, there is a single `<button class="btn btn-primary" type="submit">Нэвтрэх</button>`. Combining tag, class, and `type="submit"` reduces accidental matches compared to a generic `.btn` class alone, while `getByRole('button', { name: 'Нэвтрэх' })` relies on accessible role and visible text rather than implementation attributes.
