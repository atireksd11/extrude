# 0031 BOM lifecycle and reference cost

Extrude reads lifecycle and reference costs from the existing CSV/TSV BOM path.
The pinned stack exposes the assembly reference and exclusion readers in
`extrude.electrical_reasoning`, the raw CSV cells and mapped rows in
`extrude.parse.workspace_bom`, and population facts in the electrical graph.
The BOM check consumes those readers and retains the existing assembly scope
gate when a schematic is present. A file with designators and an explicit
manufacturer part column can also serve as a standalone BOM.

The immutable offline table carries five exact MPNs with evidence URLs, the
Dec 5, 2026 read date, and a version. Lookup trims whitespace and ignores case.
Only the recorded `FT232BM-REEL` alias resolves to `FT232BM`. Unknown MPNs are
counted as NOT CHECKED. B7 requires a populated manufacturer MPN field. Aura
yielded 8 populated MPN rows of 29, while ssp, crkbd, BeatBox and Astra yielded
zero in the sampled exports. LCSC supplier identifiers do not satisfy B7.

B6 records `ATMEGA328P-AU` as NRND without a Microchip-published projected EOL
date. The Findchips projection was adjudicated stale. `ATMEGA328PB-AU` is the
migration target and requires review of the signature, pins 3 and 6, and
crystal oscillator. The June 23, 2026 Findchips price breaks are reference
evidence. A line cost comes from a recorded BOM line and never from an
assumption that a historic price is current or available at the line quantity.

The existing pure electrical value parsers normalize resistor and capacitor
values. Differences must exceed the larger of the table tolerance and 5% to
produce a mismatch. The footprint map uses exact, observed size labels and
KiCad names for 0402, 0603 and 0805, plus the literal DIP-40, LQFP-32 and TQFP-32
package labels. Unmapped footprints receive NOT CHECKED coverage.

The existing mapped-row DNP parser, native schematic population flags and
assembly exclusion lists determine which parts are fitted. Excluded lines
produce coverage with their would-be cost, when calculable. The fitted total
is COMPLETE when every fitted line has a usable price and quantity and
otherwise PARTIAL. Priced lines identify source and read date. For an undated
BOM price, the read date is when Extrude reads the snapshot, with the file
path as its source if the row itself provides none. Mixed or unsupported
currencies receive no inferred conversion.

## Live Octopart enrichment

The client uses OAuth 2.0 client credentials and the documented
`supMultiMatch` query. It validates exact MPN matches, lifecycle specs,
datasheet URLs, and offer prices, quantities, currency, stock, MOQ and
factory lead days. A transport error, GraphQL error, plan restriction
or missing required field yields NOT CHECKED for the affected MPNs, with
no retry. The offline table supplies the deterministic verdicts. The audit
records live data in coverage when available.

Live enrichment is default-off so offline analysis, tests and CI do not need
an account or send BOM data externally. Running it requires
`EXTRUDE_BOM_LIVE=1` and both `NEXAR_CLIENT_ID` and `NEXAR_CLIENT_SECRET`
from the environment. Audit identity includes the opt-in and credential
availability booleans. Only Atirek decides whether to provision credentials.
The free Evaluation plan is available, and Octopart documents plan
restrictions on lifecycle, datasheet and lead-time data. No credentials or
live API calls are required to validate v2. Reference-shaped fixtures exercise
both successful and fail-closed behavior.
