# Asad W06: Interface, Accessibility, and Urdu Layout Review

**Owner:** Asad
**Status:** Standalone design review; no frontend implementation or runtime accessibility result is claimed.
**Reviewed against:** `docs/PRD.md`, `docs/API.md`, `docs/frontend-W04-plan.md`, `docs/frontend-W05-api-client.md`, and Chapter 4.

## Chapter 4 interface review (W06-A)

Chapter 4 correctly treats the chat, approval, and trace screens as proposed
interfaces rather than implemented features. The W04 screen plan supplies the
information hierarchy; W05 supplies the current REST contract and states that
the frontend and browser journeys do not yet exist. Keep those boundaries clear
in the report.

The interface requirements remain consistent with the shared contracts:

- Persisted conversation, proposal, decision, and receipt data comes from the
  server. An unsent message is local draft state, not a persisted message.
- A queued response, waiting state, empty result, permission denial, and failure
  are distinct outcomes; the UI must not turn errors into empty or successful
  states.
- Customer confirmation and administrator approval are separate decisions
  bound to the exact proposal version.
- The trace shows safe summaries and allowlisted evidence, not hidden reasoning
  or arbitrary internal details.
- Configured business labels affect display only; they do not grant identity,
  permissions, or action capabilities.
- The mixed-language clarification journey remains blocked on a persisted
  backend clarification/follow-up contract. The UI must not fabricate that
  behavior.

Chapter 4 should describe these as design requirements until the connected
screens and their acceptance tests exist. No screenshot, user study, supervisor
approval, or live API journey is evidence of this review.

## Accessibility acceptance checklist (W06-B)

Use this checklist when the frontend is implemented. These are requirements to
verify, not claims about a running UI.

### Names, labels, and state

- Every control has a stable accessible name. Prefer visible text; give
  icon-only controls an explicit accessible name.
- Every form field has a programmatic label; placeholders are examples, not
  replacements for labels.
- Associate help and validation messages with their fields, and expose invalid
  state to assistive technology.
- Convey status with text as well as color or icons. Include textual labels for
  conversation, task, approval, loading, and error states.
- Announce important asynchronous status changes without repeatedly announcing
  an entire refreshed list.

### Keyboard and visual use

- All actions are reachable and operable by keyboard, with a logical focus
  order, visible focus indicator, and no keyboard trap.
- Dialogs (including approval confirmation) have a name, move focus into the
  dialog, keep focus within it while open, and return focus to the opener when
  closed.
- Keep text readable when zoomed and at narrow viewport widths; do not make
  color the only way to distinguish states.
- Record and measure the chosen text and control contrast target before claiming
  conformance. The current PRD asks for readable contrast but does not specify
  a numeric conformance target.

### Urdu, Roman Urdu, and mixed-direction content

- Set the document or localized region language and direction for Urdu-script
  UI (`lang="ur"` and right-to-left direction). Roman Urdu uses Latin script
  and should remain left-to-right unless a separately reviewed UI design says
  otherwise.
- Set direction per message/content block when customer text can mix scripts;
  use automatic direction for untrusted user-authored text rather than
  rewriting or translating it.
- Isolate embedded Latin identifiers, email addresses, plan names, currency,
  amounts, and timestamps inside right-to-left text so punctuation and digits
  stay in the intended order.
- Use direction-neutral layout rules (for example, logical inline-start and
  inline-end properties) instead of hard-coding left/right spacing. Mirror only
  icons whose meaning is directional.
- Select a font stack with Urdu glyph coverage and check line height, wrapping,
  and fallback rendering with real Urdu-script text. A Latin-only font is not
  sufficient.
- Format dates and amounts using the configured locale/currency and the
  project timezone rules; direction handling must not change the stored value.
- Do not infer language or direction from a business name, customer identity,
  or authorization role. Display configuration does not change backend policy.

## Screen-level checks for the future UI

| Area | Acceptance check |
|---|---|
| Overview and conversation list | Counts and statuses have readable text labels; empty, loading, and error states are distinct; keyboard users can reach each conversation. |
| Chat | Message sender and status are not conveyed by color alone; mixed English, Roman Urdu, and Urdu-script messages remain readable; draft text is retained after send failure. |
| Approval | Proposal version, terms, expiry, consent, and admin decision are separately labelled; approve/reject controls state their action and rejection reason errors are associated with the field. |
| Trace/inspector | Task status and safe evidence have meaningful names; failures and waiting states are explicit; internal reasoning is not rendered. |
| Responsive/localized layout | Check English LTR, Roman Urdu LTR, Urdu-script RTL, and mixed-direction values at narrow and wide viewport widths, including keyboard focus and dialog behavior. |

When a frontend exists, turn these checks into component-level accessibility
tests plus a manual keyboard and screen-reader review. Verify actual Urdu font
rendering and bidirectional punctuation in the browser; a static document
review cannot establish runtime accessibility or language quality.

## Verification boundary and handoff

This W06 artifact reviews existing requirements and defines future acceptance
checks. It adds no UI, translation catalog, backend behavior, or new dependency.
No browser, screen reader, or rendered RTL check was possible because this
checkout has no frontend source tree.

Human review of the checklist and the contrast target remain pending. The next
frontend implementation work should apply these checks to real controls and
record actual keyboard, assistive-technology, and Urdu rendering results before
claiming accessibility or localization verification.
