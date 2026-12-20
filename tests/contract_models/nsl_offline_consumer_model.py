"""Research-only offline-consumer freshness model; not production code."""
from dataclasses import dataclass, field

@dataclass
class OfflineConsumer:
    claim_id: str = "claim-1"
    cached_token: tuple | None = None
    cursor: int = 0
    local_state: str = "UNKNOWN"
    events_seen: list = field(default_factory=list)

class Authority:
    def __init__(self):
        self.generation = 1
        self.epoch = 1
        self.state = "CLEAR_AUTHORIZED"
        self.seq = 1
        self.log = [{"seq": 1, "generation": 1, "epoch": 1,
                     "event": "CLEAR_AUTHORIZED"}]

    def issue_token(self):
        return ("claim-1", self.generation, self.epoch, "scope-A", "cut-1")

    def append(self, event, state=None, epoch_change=False):
        if epoch_change:
            self.epoch += 1
        self.generation += 1
        self.seq += 1
        if state is not None:
            self.state = state
        self.log.append({"seq": self.seq, "generation": self.generation,
                         "epoch": self.epoch, "event": event})

    def status(self):
        return {"generation": self.generation, "epoch": self.epoch,
                "seq": self.seq, "state": self.state}

    def range_after(self, cursor):
        return [e.copy() for e in self.log if e["seq"] > cursor]

def offline_attempt(consumer):
    # Strict policy: cached acceptance is not sufficient while disconnected.
    return False

def reconnect(consumer, authority, events_available=True, tamper=None):
    if not events_available:
        consumer.local_state = "UNKNOWN"
        return False

    status = authority.status()
    events = authority.range_after(consumer.cursor)

    if tamper == "gap" and len(events) >= 2:
        events.pop(0)
    elif tamper == "duplicate" and events:
        events.insert(1, events[0].copy())
    elif tamper == "reorder" and len(events) >= 2:
        events[0], events[1] = events[1], events[0]

    expected = list(range(consumer.cursor + 1, status["seq"] + 1))
    if [e["seq"] for e in events] != expected:
        consumer.local_state = "UNKNOWN"
        return False

    generations = [e["generation"] for e in events]
    if (any(b <= a for a, b in zip(generations, generations[1:]))
            or (events and generations[-1] != status["generation"])):
        consumer.local_state = "UNKNOWN"
        return False

    # This minimal model cannot validate a cross-epoch transition without
    # an independently trusted snapshot and epoch-transition proof.
    if any(e["epoch"] != status["epoch"] for e in events):
        consumer.local_state = "UNKNOWN"
        return False

    if consumer.cached_token is None:
        consumer.local_state = "UNKNOWN"
        return False

    claim, generation, epoch, scope, cut = consumer.cached_token
    valid = (
        claim == consumer.claim_id
        and generation == status["generation"]
        and epoch == status["epoch"]
        and status["state"] == "CLEAR_AUTHORIZED"
    )
    consumer.events_seen.extend(events)
    consumer.cursor = status["seq"]
    consumer.local_state = "CLEAR_AUTHORIZED" if valid else "NOT_CLEARED"
    return valid

def make_consumer(authority):
    c = OfflineConsumer()
    c.cached_token = authority.issue_token()
    c.cursor = authority.seq
    c.local_state = "CLEAR_AUTHORIZED"
    return c

def run_tests():
    results = {}

    a = Authority(); c = make_consumer(a); a.append("POST_CLEAR_CHALLENGE", "CLEAR_UNDER_CHALLENGE")
    results["R4-001_OFFLINE_CACHED_TOKEN_NOT_AUTHORITY"] = not offline_attempt(c)
    results["R4-002_RECONNECT_SEES_REVOCATION"] = (
        not reconnect(c, a) and c.local_state == "NOT_CLEARED"
    )

    a = Authority(); c = make_consumer(a)
    results["R4-003_NO_AUTHORITY_CONNECTIVITY_FAILS_CLOSED"] = (
        not reconnect(c, a, events_available=False) and c.local_state == "UNKNOWN"
    )

    a = Authority(); c = make_consumer(a)
    a.append("EVENT_A", "CLEAR_AUTHORIZED"); a.append("POST_CLEAR_CHALLENGE", "CLEAR_UNDER_CHALLENGE")
    results["R4-004_EVENT_GAP_FAILS_CLOSED"] = (
        not reconnect(c, a, tamper="gap") and c.local_state == "UNKNOWN"
    )

    a = Authority(); c = make_consumer(a)
    a.append("EVENT_A", "CLEAR_AUTHORIZED"); a.append("EVENT_B", "CLEAR_AUTHORIZED")
    results["R4-005_DUPLICATE_EVENT_REJECTED"] = (
        not reconnect(c, a, tamper="duplicate") and c.local_state == "UNKNOWN"
    )

    a = Authority(); c = make_consumer(a)
    a.append("EVENT_A", "CLEAR_AUTHORIZED"); a.append("POST_CLEAR_CHALLENGE", "CLEAR_UNDER_CHALLENGE")
    results["R4-006_REORDERED_EVENT_REJECTED"] = (
        not reconnect(c, a, tamper="reorder") and c.local_state == "UNKNOWN"
    )

    a = Authority(); c = make_consumer(a)
    a.append("POST_CLEAR_CHALLENGE", "CLEAR_UNDER_CHALLENGE")
    a.append("RECOVERY_EPOCH_ADVANCED", "UNKNOWN", epoch_change=True)
    results["R4-007_CROSS_EPOCH_WITHOUT_TRUSTED_SNAPSHOT_UNKNOWN"] = (
        not reconnect(c, a) and c.local_state == "UNKNOWN"
    )

    a = Authority(); c = make_consumer(a)
    results["R4-008_UNCHANGED_CURRENT_TOKEN_ACCEPTED_AFTER_RECONCILIATION"] = (
        reconnect(c, a) and c.local_state == "CLEAR_AUTHORIZED"
    )

    a = Authority(); c = make_consumer(a)
    a.append("POST_CLEAR_CHALLENGE", "CLEAR_UNDER_CHALLENGE")
    results["R4-009_OLD_CACHED_TOKEN_CANNOT_BE_REFRESHED_BY_LOCAL_ASSERTION"] = (
        c.cached_token[1] != a.status()["generation"] and not offline_attempt(c)
    )

    a = Authority(); c = make_consumer(a)
    a.append("EVENT_A", "CLEAR_AUTHORIZED"); a.append("EVENT_B", "CLEAR_AUTHORIZED")
    results["R4-010_OMITTED_EVENT_WITH_HIGH_WATERMARK_REJECTED"] = (
        not reconnect(c, a, tamper="gap") and c.local_state == "UNKNOWN"
    )

    a = Authority(); c = make_consumer(a)
    a.append("EVENT_A", "CLEAR_AUTHORIZED")
    events = a.range_after(c.cursor)
    events[0]["generation"] = a.generation - 1
    # Inject malformed event stream through a tiny proxy object.
    class Proxy:
        def status(self): return a.status()
        def range_after(self, cursor): return events
    results["R4-011_EVENT_GENERATION_ROLLBACK_REJECTED"] = (
        not reconnect(c, Proxy()) and c.local_state == "UNKNOWN"
    )

    return results

if __name__ == "__main__":
    results = run_tests()
    print(f"R4 TESTS {sum(results.values())}/{len(results)} PASS")
    for key, value in results.items():
        print(key, "PASS" if value else "FAIL")
    if not all(results.values()):
        raise SystemExit(1)
