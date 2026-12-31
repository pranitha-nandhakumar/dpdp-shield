# Architecture

```
React ─┐
       ├─> Express (trust boundary) ─> LLM provider (protected text only)
Apps ──┘        ├─> FastAPI detection (private, stateless)
                └─> MongoDB replica set (private)
```

| Service | Owns | Never does |
|---|---|---|
| React (`frontend/`, Antigravity) | UI | Hold secrets, call Python or an LLM |
| Express (`backend/`) | Auth, consent, masking, vault, firewall, audit, erasure, analytics | Store raw prompts or chat history |
| FastAPI (`ai-service/`) | Detection and evaluation | Persist or log text, use a database, call an LLM |
| MongoDB | Accounts, consent, encrypted mappings, metadata | Hold plaintext detected values |

## Enforced in Phase 1
- Error handlers never return or log parser messages or submitted input.
- The logger keeps only allow-listed fields and logs route patterns, not URLs.
- In Compose, the AI service and MongoDB have no published port and sit on an internal network with no internet access.
- The AI container has a read-only filesystem and no access log.

## Firewall design (Phase 8, not built yet)
1. Only `backend/src/llm/` holds provider code and credentials.
2. Providers accept only a `SanitizedPrompt`: a class with a private field, created solely by the firewall after detect, mask and re-scan. It is frozen, and checked with a private-field test at runtime, so look-alike objects are refused. JavaScript has no compile-time types to rely on.
3. Any detector error, timeout or remaining finding blocks the request.
4. Required tests: raw strings and forged objects are refused; seeded PII never reaches a spy provider; detector failure means zero provider calls; no file outside `llm/` imports a provider SDK.

A detector miss can still let PII through. These controls stop bypasses, not misses.

## Later phases
2 dataset (about 1,500, 60/20/20 by template family) · 3 pattern detector and evaluation · 4 Hinglish, Devanagari, NLP · 5 authentication · 6 consent and audit · 7 masking and vault · 8 firewall and LLM · 9 eraser · 10 analytics · 11 middleware · 12 hardening

Service-to-service authentication arrives with `/internal/detect` in Phase 3.
