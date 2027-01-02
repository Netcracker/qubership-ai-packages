# PR #23532: fix(clients): keep accepted server updates through disconnects

## Problem

A remote server keeps installing an accepted update after its progress WebSocket closes. The client only remembers the terminal `complete` event. A disconnect after download progress makes it report failure and offer Retry update while the server is still installing.

Fixes the false failure in #17899. An Update or Retry clicked while the connection is still reconnecting fails at once, as before. With this change the reported flow no longer offers Retry, so that path is left for a follow-up.

## Change

After progress confirms a boot-service or respawn update started, retain it through transport loss and use the existing lifecycle subscription to wait for the requested version. Reconnecting on the old version does not complete the operation. If target readiness never arrives, for example because the install fails after the disconnect, the existing 32-minute resume timeout reports an unconfirmed outcome. The unary handoff path already works this way.

The protocol-gated outdated-host path also retains progress-confirmed updates and uses its existing four-minute wait for a compatible host.

Explicit server failures and streams without progress still fail. Desktop preparation still requires its terminal commit token. Explicit cancellation still interrupts the command. The shared runtime keeps this state across screen unmounts.

## Scope and approval

This addresses the client tracking gap in [#17899](https://github.com/pingdotgg/t3code/issues/17899). Paired web, native Linux, iOS and Android runs reproduce a progress disconnect and verify the install outcome separately from the UI.
