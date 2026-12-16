# LOCALITY Monitor Read-Only Adapter V0.1

**Standing:** INTERNAL ENGINEERING CANDIDATE / NOT RELEASE-RATIFIED  
**Purpose:** expose existing Company Kernel evidence to a Monitor projection without changing native storage.

## Source separation

- `audit/events.jsonl` remains the native five-field Kernel audit stream.
- `receipts/ledger.json` remains the native work-receipt ledger.
- The adapter returns two separate collections: `audit_events` and `work_receipts`.
- Each projection preserves its complete native object under `payload`, its native identifier under `source_record_id`, and a file/record locator under `source_ref`.
- A receipt is not converted into an event. Receipt status is not copied into an event status. A receipt ID is not renamed to an event ID.
- Missing files are reported as `MISSING`; malformed records fail closed.

## Deliberately unknown

The adapter does not synthesize `company_id`, `session_id`, `actor_id`, `actor_type`, `work_id`, `sequence`, `visibility`, `correlation_id`, `idempotency_key`, `correction_of`, or `simulation_flag`. It does not infer a Monitor channel, location, or summary from opaque `details`.

## Security and behavior boundary

- Read-only: no source file is created, changed, or repaired.
- Local only: no network, GitHub, Host, LLM, or external service calls.
- No authentication, authorization enforcement, encryption, tamper-proof logging, or Agent Runtime is added.
- Source order is preserved independently per collection; the adapter does not invent a global sequence or merge the two ledgers into one chronology.
- This is a data adapter candidate, not a Windows UI, not the missing V0.9 ZIP, and not product release evidence.

## Verification

Run:

```bash
python -m unittest discover -s tests -v
python -m compileall -q locality_kernel
```

Tests use synthetic records only. Real workspace integration, Windows interaction, restart/recovery, company isolation, and UI rendering remain separate acceptance items.
