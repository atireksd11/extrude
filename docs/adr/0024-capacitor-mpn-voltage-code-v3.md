# 0024. Resolve capacitor voltage ratings from Panasonic part numbers

Status: Accepted for this change

## Context

The capacitor derating rule used `volts()` for every value. Its
`(\d+(?:\.\d+)?)\s*V(\d*)` expression reads `1V680` as groups `1`
and `680`, then constructs `1.680`. On `EEE-FN1V680UP`, this gave
a 714.3% derating warning at 12 V. The identifier encodes a 35 V rating,
giving 34.3% at 12 V. The neighboring 16 V explicit rating still gives
75% at 12 V. Both use the existing 70% limit.

V1 introduced a capacitance full-match gate. Its census projected 115
rating changes, including 114 explicit slash-delimited ratings and the
loss of four valid OLIMEX warnings (ESP32-POE C7 and C1, ESP32-EVB C2
and C35). V2 intercepted Panasonic identifiers and retained the
existing `volts()` fallback. It stopped when the two-character pattern
could not resolve the required `EEEFNA331XUL` regression.

## Decision

Match full Panasonic SMD aluminum capacitor tokens in the capacitor
value first, then in normalized MPN, Part Number and Manufacturer
Part Number fields. The token has an `EEE` prefix (optionally followed
by a hyphen), one to three series letters, a voltage code, three
capacitance digits and an alphanumeric suffix. The capacitance digits
establish the boundary. The rating is read from Panasonic's FN series
catalog, dated September 1, 2025.

| Source | Code → rated voltage (V) |
| --- | --- |
| FN catalog R.voltage code table | 0J → 6.3, 1A → 10, 1C → 16, 1E → 25, 1V → 35, 1H → 50, 1J → 63, 1K → 80, 2A → 100 |
| FN catalog omission footnote | J → 6.3, A → 10, C → 16, E → 25, V → 35, H → 50, K → 80 |

The catalog states:

> The text '0' or '1' is omitted when the part number exceeds 12 figures. 0J → J, 1A → A, 1C → C, 1E → E, 1V → V, 1H → H, 1K → K.

The characteristics list and Panasonic's SMD aluminum electrolytic
capacitor models page both list `EEEFNA331XUL` at 10.00 V and
330.00 µF. This confirms the omission rule and refutes the hypothesis
that the missing `1` resulted from a transcription error.

Try the two-character code before the single-letter code. The three
following digits make the boundary unambiguous. `EEEFN1J100P` means
63 V while `EEEFNJ471XUL` means 6.3 V. The latter omits the zero from
`0J`. The catalog gives neither `1J` nor `2A` a short form.

For any other value, retain the original `volts()` call on the value
joined with its voltage properties. An unknown Panasonic code or an
otherwise unavailable rating creates a capacitor coverage entry
starting with “Not checked”. A recognized Panasonic shape with an
unknown code takes precedence over a separate explicit voltage
property, so even `EEE-FN9Z999UP` with `Voltage: 35V` is reported as
unavailable. The pinned census found zero Panasonic-shaped parts
with a separate voltage property.

This lookup is scoped to the Panasonic code system. Special-casing
`1V680` would leave the rest of that system subject to the same
misparse. A new full-match gate would repeat the measured V1
regression. Changing the catalog test case would remove coverage
for a valid manufacturer identifier and leave omitted codes unresolved.
