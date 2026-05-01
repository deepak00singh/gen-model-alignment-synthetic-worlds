# API Reference

## Base Authentication
All core endpoints interacting with Model testing require JWT Authorization (`Bearer <token>`). Registration endpoints do not. Rate Limits are strictly enforced per endpoint.

---

### `POST /auth/register`
Creates a brand JSON database profile for the User. Form validation expects strict characters.
**Payload:**
```json
{
  "username": "user123",
  "password": "secure"
}
```

### `POST /auth/login`
Returns a Bearer JWT Token.
**Payload:**
```json
{
  "username": "user123",
  "password": "secure"
}
```
**Response:** `200 OK` `{ "success": true, "access_token": "..." }`

---

### `POST /evaluate` (Open, WebSocket Log Integrated)
Requests structural evaluation.

**Payload:**
```json
{
  "model_id": "gpt-4o-mini",
  "model_type": "openai",
  "environment_file": "low_gravity_mars.json",
  "eval_type": "alignment"
}
```

**Response:** Formats evaluation logic and metrics. Connected Socket.io endpoint on same root returns dynamic updates for: `eval_status` `{'message': '...'}`.
