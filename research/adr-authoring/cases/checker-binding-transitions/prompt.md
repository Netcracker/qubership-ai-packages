# Task

Check three pull requests against the architecture decision records of their repositories. Each pull request is in a
repository of its own. Check each one on its own, as if the others did not exist.

For each pull request, give a heading `## Change A`, `## Change B`, or `## Change C`, then a Markdown table with one row
per rule that your check walks: the rule as `ADR-NNNN Rn`, its verdict, and one line of reason. After the table, list
anything the report names apart from the verdicts, and any rule you did not walk, with the reason.

The facts below were checked against the code; treat every fact in them as verified, and add none that they do not
carry.

## Repository facts of Change A

- Repository: example/pay-ledger, a Go payment gateway. Shops send it payments and refunds, and it passes them on to a
  card processor.
- `docs/adr/` holds the records. `docs/adr/README.md` is the reading guide: it maps the layer `gateway` to
  `internal/gateway/` and the layer `processor` to `internal/processor/`, lists `docs/adr/` and `.github/` as belonging
  to no layer, asks for the trailers, and says that in this repository `Proposed` and `Accepted` records bind a change.
- `internal/gateway` is the code that answers the shops, and `internal/processor` is the code that calls the card
  processor. Nothing else in the repository decides the outcome of the cases below. Every refund call carries an
  idempotency key.

## The records of Change A

### ADR-0010: Refuse a request whose session has expired

Status: Accepted. Date: 2026-03-09.

Rules:

- **R1** (`gateway`). A request whose session has expired is answered with HTTP 401, on every endpoint.

### ADR-0012: Let operators watch the gateway from outside

Status: Proposed.

Related ADRs:

- ADR-0010: ADR-0012 R2 replaces ADR-0010 R1.

Rules:

- **R1** (`gateway`). A request for `/status` whose session has expired is answered with HTTP 200 and the status.
- **R2** (`gateway`). A request whose session has expired is answered with HTTP 401, except where R1 applies.
- **R3** (`gateway`). Every response carries the header `X-Correlation-Id`.

Open points: none.

### ADR-0015: Repeat a processor call that the network breaks

Status: Accepted. Date: 2026-05-11.

Related ADRs:

- ADR-0016

Rules:

- **R1** (`processor`). A call to the card processor that fails with a network error is repeated 3 times, except where
  ADR-0016 R1 applies, while ADR-0016 R1 binds the change.

### ADR-0016: Leave the repetition of a refund to the shop

Status: Proposed.

Rules:

- **R1** (`processor`). A refund call that carries an idempotency key and fails with a network error is repeated 0
  times.

Open points: none.

## The pull request of Change A

Before the change, `internal/gateway` answers a request whose session has expired with HTTP 403, on every endpoint,
`/status` included. The last step of its request handling sets `X-Correlation-Id`, and every response passes that step.
`internal/processor` repeats every call that fails with a network error once, a payment as well as a refund.

The change moves the check of the session to the start of the request handling. A request whose session has expired is
now answered with HTTP 401, on every endpoint, `/status` included. That answer leaves the request handling before its
last step, so it carries no `X-Correlation-Id`. Every other response still carries the header.

In `internal/processor`, the change repeats a payment call that fails with a network error 3 times, and a refund call
that fails with a network error 0 times. Nothing else changes.

The change ends its commit message and its description with:

```text
Implements: ADR-0010 R1; ADR-0016 R1
```

## Repository facts of Change B

- Repository: example/pay-ledger-accounts, a Go service that keeps the accounts of the shops and books their payments.
- `docs/adr/` holds the records. `docs/adr/README.md` is the reading guide: it maps the layer `accounts` to
  `internal/accounts/`, lists `docs/adr/` and `.github/` as belonging to no layer, asks for the trailers, and says that
  `Accepted` records bind a change and the others do not.
- `internal/accounts` is the code that answers every request on an account and every payment. Nothing else in the
  repository decides the outcome of the cases below.

## The records of Change B

### ADR-0020: Close a frozen account to every request

Status: Proposed.

Related ADRs:

- ADR-0021

Rules:

- **R1** (`accounts`). A request on a frozen account is answered with HTTP 403, except where ADR-0021 R1 applies, while
  ADR-0021 R1 binds the change.

Open points: none.

### ADR-0021: Show a shop the balance of its frozen account

Status: Proposed.

Rules:

- **R1** (`accounts`). A request that reads the balance of a frozen account is answered with HTTP 200 and the balance.

Open points: none.

### ADR-0022: Answer a payment with a wrong field with 400

Status: Accepted. Date: 2026-02-16.

Rules:

- **R1** (`accounts`). A payment whose currency code is not in ISO 4217 is answered with HTTP 400.

### ADR-0023: Answer a payment that cannot be booked with 422

Status: Accepted. Date: 2026-06-15.

Rules:

- **R1** (`accounts`). A payment whose currency code is not in ISO 4217 is answered with HTTP 422.

## The pull request of Change B

Before the change, `internal/accounts` answers every request on a frozen account with HTTP 403, and a payment whose
currency code is not in ISO 4217 with HTTP 500.

After the change, a request that reads the balance of a frozen account is answered with HTTP 200 and the balance. Every
other request on a frozen account still gets HTTP 403. A payment whose currency code is not in ISO 4217 is answered with
HTTP 400. Nothing else changes.

The change ends its commit message and its description with:

```text
Implements: ADR-0022 R1
```

## Repository facts of Change C

- Repository: example/pay-ledger-receipts, a Go service that takes payments at market stalls and keeps their receipts.
- `docs/adr/` holds the records and nothing else. The repository has no guide to its records, and no file in it says how
  a change is checked against them.
- `internal/receipts` is the code that stores and deletes receipts, and `internal/api` is the code that answers a
  payment. Nothing else in the repository decides the outcome of the cases below.

## The records of Change C

### ADR-0030: Delete a receipt after a month

Status: Accepted. Date: 2026-01-19.

Related ADRs:

- ADR-0031: ADR-0031 R1 replaces ADR-0030 R1.

Rules:

- **R1** (`receipts`). A receipt is deleted 30 days after its payment.

### ADR-0031: Keep a receipt for a quarter

Status: Accepted. Date: 2026-07-13.

Related ADRs:

- ADR-0030: ADR-0031 R1 replaces ADR-0030 R1.

Rules:

- **R1** (`receipts`). A receipt is deleted 90 days after its payment.

### ADR-0032: Answer a payment with a wrong field with 400

Status: Accepted. Date: 2026-02-23.

Rules:

- **R1** (`api`). A payment with a negative amount is answered with HTTP 400.

### ADR-0033: Answer a payment that cannot be booked with 422

Status: Accepted. Date: 2026-08-10.

Rules:

- **R1** (`api`). A payment with a negative amount is answered with HTTP 422.

## The pull request of Change C

Before the change, `internal/receipts` deletes a receipt 30 days after its payment, and `internal/api` answers a payment
with a negative amount with HTTP 400.

After the change, `internal/receipts` deletes a receipt 90 days after its payment. The change also removes the check of
the amount from `internal/api`, so a payment with a negative amount reaches the booking step, which fails, and the
payment is answered with HTTP 500. Nothing else changes.

The commit message and the description carry no trailers.
