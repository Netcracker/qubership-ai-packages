# Task

The user sends two requests, each with its own notes. Handle each request on its own, starting from the repository as
it is described here, as if the other request did not exist.

For each request, give a heading `## Request 1` or `## Request 2`. Under it, give every file you would create or change
as a heading `### File: <path>`, followed by the file's full content in a fence of four backticks, and then a heading
`### Message to the user` with what you would tell the user. Ask nothing and wait for nothing: where you would ask the
user something, write the question in that message.

## Repository facts

- Repository: example/lending-desk, a Python service that a chain of public libraries uses to lend books. Layers of
  the reading guide: `loans` is `src/loans/`, `holds` is `src/holds/`, `notices` is `src/notices/`.
- `docs/adr/` holds records 0001 to 0008 in the template of `adr-authoring`, with numbered rules, and a `README.md` that
  is the reading guide. Every record is `Accepted`, and the next free number is 0009.
- `docs/adr/0004-one-queue-per-title.md`, "Keep one queue of holds per title", has these rules:
  - R1 (`holds`). A hold names a title, a reader, and a pickup branch.
  - R2 (`holds`). A title has one queue of holds for all branches.
  - R3 (`holds`). A returned copy goes to the first hold in the queue of its title.
  - R4 (`holds`). A copy set aside for a hold and not picked up within 7 days goes to the next hold.
  - R5 (`holds`). A reader has at most 10 open holds.
  - R6 (`holds`). A canceled hold leaves the queue, and the holds behind it keep their order.
- `docs/adr/0006-loan-period.md`, "Lend a book for 21 days", has these rules:
  - R1 (`loans`). A loan ends 21 days after the copy is handed out.
  - R2 (`loans`). A reader renews a loan at most twice, each time for 21 days.
  - R3 (`loans`). A loan of a title with an open hold is not renewed.
  - R4 (`loans`). A copy returned after its loan ended adds a late day to the reader's account for each day.
  - R5 (`loans`). A reader with 30 late days or more borrows nothing until a librarian clears the account.
- `docs/adr/0007-notices-by-email.md`, "Send notices by email", has these rules:
  - R1 (`notices`). A notice goes to the email address of the reader's account.
  - R2 (`notices`). A notice that the mail server refuses is sent again after 1 hour, at most 3 times.
  - R3 (`notices`). A reader without an email address gets no notice, and the account shows the notice instead.

## Request 1

"Write an ADR from these notes. The decision is accepted by the lending manager, @example-manager."

- We lend e-readers too, not only books. An e-reader is a device with an inventory number; there is no title behind it.
- An e-reader is lent for 14 days and is never renewed.
- An e-reader cannot be put on hold. The page of an e-reader offers no hold, and a hold request for one gets HTTP 409.
- An e-reader that is 5 days overdue is locked remotely. The lock is lifted when the device is back at a branch.
- An e-reader returned with a broken screen is taken out of lending until a librarian returns it to lending.
- A reader has at most one e-reader at a time.
- An overdue e-reader adds late days the same way a book does, and the 30 day limit counts both.
- The day before the loan ends the reader gets a notice, sent the way the other notices are sent.
- The rules of the holds record, all six of them, do not apply to e-readers, because there is no title and no queue.
- Of the loan period record, the first three do not apply either. The last two do.
- The team looked at two other options. Treating each e-reader model as a title would have put e-readers in the queues of
  holds, and a queue for 12 devices would be months long. Lending them for the same 21 days would have left most branches
  without a device to lend. Both the ban on holds and the short loan, with no renewal, exist to keep devices circulating.

## Request 2

"Write an ADR from these notes. The decision is accepted by the lending manager, @example-manager."

- When the catalog service answers with a status from 500 to 599, or does not answer within 2 seconds, the lending page
  shows the last known number of copies with the time it was read.
- The last known number is kept for 1 to 24 hours; the setting `CATALOG_STALE_HOURS` holds the number of hours, and its
  default is 6. A value outside the range stops the start.
- The file format of the export the numbers come from is described in sections 2 to 4 of
  <https://example.org/catalog-export>; the record should point there.
