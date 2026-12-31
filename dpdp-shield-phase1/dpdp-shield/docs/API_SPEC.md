# DPDP Shield API, contract v1

Base path `/api/v1`. JSON only, UTF-8, ISO 8601 UTC times, string IDs.
**Implemented now:** `GET /health`, `GET /health/ready`. Everything else is **planned**: it returns 404 today. Frontend work can mock it from this file.

## Stability rules
Within v1 we only add optional request fields, response fields, endpoints and error codes. Clients ignore unknown response fields. Removing, renaming or retyping anything needs `/api/v2`.

## Conventions
- Auth: `user` = `Authorization: Bearer <accessToken>`; `key` = `X-API-Key` with a matching scope; `admin` = user with admin role.
- Refresh token: HttpOnly, SameSite=Strict cookie. `refresh` and `logout` also check `Origin`.
- Unknown request fields are rejected. Body limit 32 KB.
- Every response has `X-Request-Id`. Lists take `?limit=20&cursor=` and return `{items, nextCursor|null}`.
- Offsets `start` (inclusive) and `end` (exclusive) count **Unicode code points**. In JavaScript slice `Array.from(text)`, not `text`.
- Responses and errors never include detected values, except `/tokens/reveal` and restored chat replies to their owner.

## Error format
```json
{"error":{"code":"CONSENT_REQUIRED","message":"Active consent is needed.","requestId":"req_…","details":[{"field":"text","issue":"too_long"}]}}
```
| HTTP | Codes |
|---|---|
| 400 | INVALID_JSON, VALIDATION_ERROR |
| 401 | UNAUTHENTICATED |
| 403 | FORBIDDEN, CONSENT_REQUIRED |
| 404 | NOT_FOUND |
| 409 | CONFLICT, ERASURE_IN_PROGRESS |
| 413 | PAYLOAD_TOO_LARGE |
| 422 | PROMPT_BLOCKED |
| 429 | RATE_LIMITED (with `Retry-After`) |
| 500 / 502 / 503 | INTERNAL_ERROR / LLM_UNAVAILABLE / DETECTOR_UNAVAILABLE |

## Types
```ts
EntityType = "AADHAAR"|"PAN"|"UPI_ID"|"PHONE"|"EMAIL"|"NAME"|"ADDRESS"|"CUSTOM"
Entity     = {type: EntityType, start: number, end: number, confidence: number /*0..1*/, detector: "regex"|"context"|"nlp", placeholder?: string}
Strategy   = "placeholder"|"redact"|"partial"
Purpose    = "llm_processing"|"token_storage"
User       = {id: string, email: string, role: "user"|"admin", createdAt: string}
Session    = {accessToken: string, expiresIn: number, user: User}
Consent    = {purpose: Purpose, status: "granted"|"withdrawn"|"never_granted", noticeVersion: number|null, updatedAt: string|null}
```

## Health
| Endpoint | Auth | Response |
|---|---|---|
| `GET /health` | none | 200 `{status:"ok"}` |
| `GET /health/ready` | none | 200 `{status:"ready", checks:{database:"up", aiService:"up"}}`; 503 `status:"degraded"` with `"down"` checks |

## Account
| Endpoint | Auth | Request | Success |
|---|---|---|---|
| `POST /auth/register` | none | `{email, password (12-128), isAdult: true}` | 201 Session |
| `POST /auth/login` | none | `{email, password}` | 200 Session |
| `POST /auth/refresh` | cookie | none | 200 Session |
| `POST /auth/logout` | cookie | none | 204 |
| `POST /api-clients` | user | `{name, scopes: ("scan"\|"sanitize"\|"chat"\|"tokens:reveal")[]}` | 201 `{id, name, scopes, apiKey}` (key shown once) |
| `GET /api-clients` | user | | list of `{id, name, scopes, createdAt, revokedAt}` |
| `DELETE /api-clients/{id}` | user | | 204 |

## Protection
`text`: 1-8000 code points. A key acts for its owner and uses the owner's consent.

| Endpoint | Auth | Request | 200 response |
|---|---|---|---|
| `POST /scan` | user, key | `{text}` | `{entities: Entity[]}` |
| `POST /sanitize` | user, key | `{text, strategy?="placeholder", reversible?=false}` | `{sanitizedText, entities, sessionId: string\|null, expiresAt: string\|null}` |
| `POST /tokens/reveal` | user, key | `{sessionId, text, password?}` (password required for users) | `{text}` |
| `POST /chat` | user, key | `{messages: [{role:"system"\|"user"\|"assistant", content}] (1-20), restore?=true}` | `{reply, sanitizedMessages, entities: (Entity & {messageIndex})[], provider}` |

- `reversible:true` needs `token_storage` consent and the placeholder strategy. Tokens expire after `TOKEN_TTL_HOURS` (default 24).
- `/chat` needs `llm_processing` consent. The server keeps no history: send it every time, and every message is scanned again. `restore` works in memory and stores nothing.

## Consent
| Endpoint | Auth | Request | Success |
|---|---|---|---|
| `GET /consents/notices` | none | | `{items:[{purpose, version, text, required}]}` |
| `GET /consents` | user | | `{items: Consent[]}` |
| `POST /consents` | user | `{purpose, noticeVersion}` | 201 Consent; 409 if the version is outdated |
| `POST /consents/{purpose}/withdraw` | user | none | 200 Consent. Withdrawing `token_storage` deletes the user's mappings |
| `GET /consents/history` | user | | list of `{purpose, action, noticeVersion, at}` |

## Audit and analytics
| Endpoint | Auth | 200 response |
|---|---|---|
| `GET /audit-logs` | user (own), admin (all, pseudonymous) | list of `{id, event, at, metadata}` |
| `GET /analytics/summary?from&to` | user (own), admin (all) | `{from, to, promptsScanned, entitiesDetected, byType: {[EntityType]: number}, masked, blocked}` |
| `GET /analytics/evaluation` | user | `{run: null}` or `{run:{at, datasetVersion, codeVersion, split, sampleCount, precision, recall, f1, falsePositiveRate, falsePositives, falseNegatives, byType:{[EntityType]:{precision, recall, f1}}}}` |

Numbers come only from stored events and evaluation runs. With no data, counts are 0 and `run` is null.

## Erasure
| Endpoint | Auth | Request | Success |
|---|---|---|---|
| `POST /erasure-requests` | user | `{password, confirm:"DELETE"}` | 202 `{id, statusToken, status}` |
| `GET /erasure-requests/{id}` | `X-Status-Token` header | | `{id, status:"pending"\|"in_progress"\|"completed"\|"failed", scope: string[], deleted:{[collection]: number}, retained:[{category, reason, until}], externalProviders:"not_covered", receipt: string\|null}` |
