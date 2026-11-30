# OF1 Stack deck blueprint

Source of truth: `overview.md` and `local-setup.md` in
`C:/Users/OF1VNHAN/Downloads/erp-overview 1/erp-overview/` (the HTML files are renders).
Source snapshot date: 26/11/2026; it is a survey, not a live status page.

## Decisions
- Tree: `10 OF1 Stack` already existed. Fill it; never build a parallel OF1 tree.
- Language: English cards, `JV Basic` model, fields Front/Back/Extra/Source/CardKey/Example.
- Identity: the original 58 notes carry opaque 16-hex CardKeys; they are preserved and
  updated in place. New cards use `sha1(deck|front)[:16]`, the same bare-hex shape.
- Dedupe: normalised Front text is checked against the live tree before writing.
- Source: local Markdown path for project facts, official docs URL for technology facts.
- Every card has a self-contained Extra and a `<pre>` Example. Extras carry the OF1
  landing clause and preserve the source's confirmed / not-confirmed distinction.
- Push: AnkiConnect; shared unlimited config `1795700345239` on every deck in the tree.
- Images: both supplied SVGs are structural; none were needed for this batch.

## Coverage
The original 58 notes (Big Picture, Gradle, PostgreSQL, JPA, Liquibase,
Datasources/Transactions) were repaired: Examples backfilled, D: sources corrected.
93 new notes fill Java 21, JVM bootstrap, Identity/Security, Integration, Frontend and
Delivery. Total tree: 151 notes. Volume follows testable facts, not a target count.

## Regenerate
    python repair_examples.py   # idempotent repair of the original 58 notes
    python push.py              # idempotent push of cards/*.json
