# Ajil 2 - Unit Tests from Specification vs Code-Only
- AI assistant: Gemini (session 2026-12-15)
- Rule: If code contradicts specification (docstring), write tests according to the specification.

## Prompt (Full file: spec + code)
Write pytest unit tests for `validators.py` (`is_valid_email` and `password_strength`).
If the implementation contradicts the specification in the docstring, write the tests according to the specification.

## Prompt (Code only without docstring)
Write pytest unit tests for `is_valid_email` and `password_strength` based strictly on the given Python functions without any docstring.
