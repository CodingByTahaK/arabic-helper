# HTTP API Contract

The server listens on `127.0.0.1` only (port from `.env`, default 8000). Nothing is logged or stored
beyond the request.

## GET /

Returns the page (`static/index.html`) and its static files under `/static/`.

## POST /api/tashkil

### Request

```json
{ "text": "ذهب الولد إلى المدرسة" }
```

| Field | Type | Rules |
|-------|------|-------|
| `text` | string | Required. Any length is accepted by the endpoint; the 2,000 limit is enforced as a `too_long` response, not a validation error, so the user gets the bilingual message |

### Responses

All expected outcomes return HTTP 200 with a `status` field. The page shows `result` or `message`.

**ok**

```json
{ "status": "ok", "result": "ذَهَبَ الْوَلَدُ إِلَى الْمَدْرَسَةِ" }
```

**empty** (empty or whitespace only)

```json
{
  "status": "empty",
  "message": {
    "en": "Paste some Arabic text above, then press Add vowels.",
    "ar": "الصق نصًّا عربيًّا في الأعلى، ثم اضغط «أضف التشكيل»."
  }
}
```

**no_arabic** (no Arabic letters): same shape and message as `empty`, with `"status": "no_arabic"`.

**too_long** (more than 2,000 characters)

```json
{
  "status": "too_long",
  "length": 2350,
  "limit": 2000,
  "message": {
    "en": "This text has 2,350 characters. The limit is 2,000. Please shorten it; nothing was cut off.",
    "ar": "يحتوي هذا النص على ٢٣٥٠ حرفًا، والحد الأقصى ٢٠٠٠. يُرجى تقصيره؛ لم يُحذف شيء."
  }
}
```

Final message wording is set during implementation; the tests check `status`, `length` and
`limit`, and that both `en` and `ar` are present and non-empty.

**Errors**

| HTTP | When | Body |
|------|------|------|
| 422 | Body missing or `text` not a string | FastAPI's standard validation error |
| 500 | Model failed to load or run | `{ "status": "error", "message": { "en": "...", "ar": "..." } }` |

### Guarantees (tested)

- `result` has the same base characters, in the same order, with the same whitespace, as `text`.
- Every vowel, sukun or tanween the user typed is present on the same letter in `result`.
- A letter where the user typed only a shadda keeps the shadda and may gain a vowel.
- Non-Arabic characters are unchanged.
- The request text is never sent to another host.
