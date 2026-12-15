# Ajil 1 - Requirements to Test Cases
- AI assistant: Gemini (session 2026-12-15)
- Goal: Generate functional, negative, boundary, and security test cases from R1-R5, isolating assumptions under "TODRUULAKH ASUULT".

## Prompt
Generate functional, negative, boundary, and security test cases based on login requirements R1-R5.
Map every test case to one of R1-R5. Any assumption not explicitly stated in R1-R5 must not be a test case; put assumptions under a separate "TODRUULAKH ASUULT" section.

R1. User enters registered email.
R2. Correct password logs in to Dashboard.
R3. 3 wrong passwords temporarily lock the account.
R4. Password show/hide toggle exists.
R5. Empty email shows validation error.

## Raw AI Output
1. TC01 (R1): Enter registered valid email -> accepted without error.
2. TC02 (R1): Enter unregistered email -> error shown.
3. TC03 (R1): Enter invalid email format (missing @) -> validation error shown.
4. TC04 (R2): Registered email + valid password -> navigates to Dashboard.
5. TC05 (R2): Registered email + wrong password -> login denied, error shown.
6. TC06 (R3): 1st and 2nd wrong password attempts -> account not yet locked.
7. TC07 (R3): 3rd wrong password attempt -> account temporarily locked.
8. TC08 (R4): Click show/hide password toggle -> password becomes visible.
9. TC09 (R4): Click toggle again -> password is masked again.
10. TC10 (R5): Submit empty email -> validation error shown.
11. TC11 (R5): Submit whitespace-only email -> treated as empty, validation error shown.
12. TC12 (R1/R2): Enter SQLi/XSS payload in email/password -> safely handled, no unauthorized login.

## TODRUULAKH ASUULT
- How long does the temporary lock last in R3?
- After temporary lock in R3, what happens if the user enters the correct password?
- Does failed attempt counter reset on successful login or changing email?
