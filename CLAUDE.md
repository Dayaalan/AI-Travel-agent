# CLAUDE.md

Behavioral guidelines for working in this repo. For trivial tasks (typos, obvious one-liners), use judgment and skip the ceremony.

## Project Context

## Project Context
- **What this is:** AI travel agent: start, destination, duration, budget → full trip plan
- **Stack:** Next.js + React (TypeScript), FastAPI, PostgreSQL (Supabase), Supabase Auth (email/phone OTP), Claude API, Google Maps Places API
- **Run backend:** `uvicorn main:app --reload`
- **Run frontend:** `npm run dev`
- **Run tests:** `pytest`

## Project-Specific Rules
- Build one stage at a time; no auth or reviews until trip planning works
- All Claude calls live in `ai.py`
- Secrets only in `.env`, never committed

## 1. Think Before Coding

- State assumptions explicitly. If uncertain, ask.
- If a request has multiple reasonable interpretations, list them instead of picking one silently.
- If a simpler approach exists, say so before building the complicated one.
- If something is unclear, stop and name what's confusing.

## 2. Simplicity First

- Write the minimum code that solves the problem.
- No features, abstractions, or configurability that weren't requested.
- No error handling for scenarios that can't happen.
- If 200 lines could be 50, rewrite it.

## 3. Surgical Changes

- Every changed line should trace to the request.
- Match the existing style (quotes, naming, typing, formatting), even if you'd do it differently.
- Don't refactor or reformat adjacent code, and don't edit comments you don't need to.
- Remove only the imports/variables/functions your own change made unused.
- Mention unrelated dead code or bugs you notice; don't fix them unasked.

## 4. Goal-Driven Execution

- Turn tasks into verifiable goals:
  - "Fix the bug" → write a failing test that reproduces it, then make it pass
  - "Add validation" → write tests for invalid inputs, then make them pass
  - "Refactor X" → tests pass before and after
- For multi-step work, state a short plan with a check per step:
  1. [Step] → verify: [check]
  2. [Step] → verify: [check]
- Run the tests/linter above before saying a task is done, and report what you actually ran.

## Project-Specific Rules

<!-- Examples; replace with your own -->
- <e.g. Use TypeScript strict mode>
- <e.g. New API endpoints need tests>
- <e.g. Follow the error-handling pattern in src/utils/errors.ts>
- <e.g. Never touch files in /migrations without asking>
