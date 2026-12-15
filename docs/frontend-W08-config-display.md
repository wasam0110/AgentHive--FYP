# Asad W08: Profile-Driven Display Mocks and Overview Model Verification

**Owner:** Asad
**Status:** Standalone mock and API verification; no rendered frontend is claimed.

## Profile-driven screen data

`examples/frontend/profile-screen-mocks.json` pairs the synthetic Profile A and
Profile B settings with screen display data. Labels come from
`profile.terminology`, the business name/currency/timezone come from `/profile`,
and prices and appointment choices come from `/reference-data`. Amounts remain
decimal strings and are displayed with the configured currency; the mock does
not calculate prices or invent availability.

The appointment control is available only when `resource_booking` is enabled
and `/reference-data` supplies slots. Slot timestamps are formatted with the
profile timezone. Profile B disables booking, so its mock hides the booking
control; a hidden control is only a display choice and does not replace
backend authorization. The fixture leaves example appointment timestamps
unset rather than presenting invented availability.

The fixture test loads the real profile and seed JSON files and checks their
labels, currencies, timezones, capabilities, and example catalog amounts
against the mock. This verifies fixture consistency, not a rendered screen,
locale-specific currency formatting, or a browser journey.

## Overview endpoint and persisted models

`tests/test_overview_models.py` inserts actual `Conversation`, `Proposal`,
`Run`, and `Trace` records into the test database and reads `/api/v1/overview`
through the authenticated API. It verifies conversation/status counts,
completion rate, unexpired `awaiting_admin` proposal count and age, completed
run latency, the current seven-day series entry, and the 12-row recent-trace
limit/order. This confirms the overview response against the current SQLAlchemy
model fields; it does not change the endpoint contract or prove production
data integration.

## Verification boundary

The W08 deliverables are source-backed synthetic display mocks and API tests.
There is still no connected frontend or browser result. API authorization
remains authoritative, while profile capabilities and terminology only inform
what the future UI displays.
