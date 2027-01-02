# PR #40133: fix(server): signed URLs are logged and traced with the token redacted

## Problem

Signed asset, attachment upload and webhook URLs carry their bearer token in the path. [#39464](https://github.com/pingdotgg/t3code/pull/39464) kept them out of traces and request logs with a hand-kept prefix list, and every new signed route had to remember to update that list. Those requests were also dropped from traces and logs entirely.

## Change

Effect 4.1.5 (layer below) lets a route declare which path params are secret. Once the route matches, Effect records them as `REDACTED` in `url.path`, `url.full` and the request logger's `http.url`. The handler still sees the raw URL.

- `GET /api/assets/*` and `POST /api/attachments/upload/*` set `redactedParams: ["*"]`.
- The webhooks HttpApi group annotates `HttpApi.RedactedNames` with `params: ["token"]`.
- Removes the prefix predicate, the logger-disabling middleware and the signed prefixes in `TracerDisabledWhen`. The OTLP proxy entry stays.

These requests now appear as `/api/assets/REDACTED`, `/api/hooks/<id>/REDACTED` and so on, instead of being dropped.

**Limit:** redaction applies only once a route matches. A request that matches no route (404, wrong method, a CORS preflight answered before routing) is still recorded with its raw path. Asset URLs are plain GETs, and upload and webhook URLs are called by agents and outside services rather than cross-origin browser code, so in practice a token only shows up there if its own holder sends it wrong.

## Scope

Maintainer-authored follow-up to #39464, built on the Effect API requested in [Effect-TS/effect#10788](https://github.com/Effect-TS/effect/issues/10788). The relay's hook-path redaction moves in a separate PR.
