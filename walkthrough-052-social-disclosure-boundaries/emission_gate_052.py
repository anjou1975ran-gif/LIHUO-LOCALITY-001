"""Emission-time revalidation adapter for Walkthrough 052."""
from social_disclosure_052 import DisclosureRequest, DisclosureResult, qualify_051_clause
from grant_registry_052 import GrantRegistry


def authorize_at_emission(registry: GrantRegistry, request: DisclosureRequest,
                          candidate_text: str) -> DisclosureResult:
    """Re-evaluate live authorization immediately before emitting NPC dialogue."""
    current_result = registry.evaluate(request)
    return qualify_051_clause(candidate_text, current_result)
