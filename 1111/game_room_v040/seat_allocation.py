"""Domain invariant for unique seat allocation in the Shanghai banquet world.

This validator is intended to be attached to WorldRuntime at world creation.
It validates the complete proposed state at commit time, not caller-supplied
preconditions. It is a candidate module until independently reviewed.
"""


class SeatAllocationInvariant:
    NONE_VALUES = (None, "", "none", "NONE")

    def validate(self, current_state, proposed_state, transaction):
        seats = {
            entity_id: attrs
            for entity_id, attrs in proposed_state.items()
            if attrs.get("kind") == "seat" or attrs.get("entity_type") == "seat"
        }
        actor_to_seat = {}
        seat_to_actor = {}

        for actor_id, attrs in proposed_state.items():
            if actor_id in seats:
                continue
            seat_id = attrs.get("seat_id")
            if seat_id in self.NONE_VALUES:
                continue
            if seat_id not in seats:
                return False, ("SEAT_REFERENCE_UNKNOWN",)
            if seat_id in seat_to_actor:
                return False, ("SEAT_DOUBLE_ASSIGNED",)
            seat_to_actor[seat_id] = actor_id
            actor_to_seat[actor_id] = seat_id

        for seat_id, attrs in seats.items():
            status = attrs.get("status")
            occupant = attrs.get("occupied_by", "none")
            offered_to = attrs.get("offered_to", "none")

            if status == "occupied":
                if occupant in self.NONE_VALUES:
                    return False, ("OCCUPIED_SEAT_WITHOUT_OCCUPANT",)
                if occupant not in proposed_state:
                    return False, ("SEAT_OCCUPANT_UNKNOWN",)
                if proposed_state[occupant].get("seat_id") != seat_id:
                    return False, ("SEAT_OCCUPANT_BACKREF_MISMATCH",)
                if offered_to not in self.NONE_VALUES:
                    return False, ("OCCUPIED_SEAT_STILL_OFFERED",)

            elif status == "offered":
                if occupant not in self.NONE_VALUES:
                    return False, ("OFFERED_SEAT_HAS_OCCUPANT",)
                if offered_to in self.NONE_VALUES:
                    return False, ("OFFERED_SEAT_RECIPIENT_MISSING",)
                if offered_to not in proposed_state:
                    return False, ("OFFERED_SEAT_RECIPIENT_UNKNOWN",)
                if seat_id in seat_to_actor:
                    return False, ("OFFERED_SEAT_ALREADY_ASSIGNED",)

            elif status == "available":
                if occupant not in self.NONE_VALUES:
                    return False, ("AVAILABLE_SEAT_HAS_OCCUPANT",)
                if offered_to not in self.NONE_VALUES:
                    return False, ("AVAILABLE_SEAT_HAS_RECIPIENT",)
                if seat_id in seat_to_actor:
                    return False, ("AVAILABLE_SEAT_ALREADY_ASSIGNED",)

            else:
                return False, ("SEAT_STATUS_INVALID",)

        return True, ()
