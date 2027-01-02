# Performance Backlog

**Status:** `PROPOSED` — explicitly deferred by the team on 2027-01-02. Do not implement these optimizations until picked up later.

## Deferred optimizations

1. Index `user_sessions.token_hash`.
2. Index permission lookups by `user_id`, `unit_id`, and active status (`revoked_at IS NULL`).
3. Load the authenticated user and their relevant permissions efficiently.
4. Use FastAPI dependency caching within each request to avoid repeating the same database work.
5. Use database transactions for permission changes and session revocation.

## Notes

- Current correctness requirements and constraints are already implemented; these are performance improvements to revisit after the functional build is complete.
- Keep existing authentication, authorization, session-revocation, and audit guarantees intact when implementing these changes.
- Performance targets are not yet defined (`OPEN`; see [`../requirements/non-functional-requirements.md`](../requirements/non-functional-requirements.md) and `OQ-08` in [`../requirements/scope-and-limitations.md`](../requirements/scope-and-limitations.md)).
