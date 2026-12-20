import unittest

from cognitive_port import (
    PortError,
    compute_integrity_ref,
    authorize_selection,
    discover_equipment,
    discover_methods,
    grant_allows,
    describe_equipment,
    describe_method,
    propose_selection,
    transition_cultivation,
    validate_catalog,
    validate_equipment_descriptor,
    validate_method_descriptor,
)


def method(**overrides):
    value = {
        "method_id": "math.formal",
        "version": "1.0.0",
        "title": "Formal reasoning",
        "summary": "A bounded formal reasoning method.",
        "method_kind": "reasoning",
        "problem_classes": ["proof", "algebra"],
        "intended_outcomes": ["proof_obligation_map"],
        "required_inputs": {"problem": "text"},
        "procedure_contract": {"mode": "adaptive"},
        "output_contract": {"kind": "structured_result"},
        "preconditions": [],
        "applicability": {"required_tags": ["formal"]},
        "known_limits": ["Requires formalized premises."],
        "failure_modes": ["Premise mismatch."],
        "counterexamples": [],
        "equipment_dependencies": [],
        "model_compatibility": ["model-x"],
        "provenance": {
            "source_actor_refs": ["actor-a"],
            "contributor_refs": ["actor-a"],
            "source_experience_refs": ["exp-001"],
            "creation_method": "human-authored",
        },
        "validation_state": "VALIDATED_WITHIN_SCOPE",
        "validation_evidence": {
            "evidence_refs": ["replay-001"],
            "reviewer_ref": "independent-reviewer",
            "scope_ref": "scope-project-1",
            "decision_ref": "review-decision-001",
        },
        "access_policy_ref": "policy-001",
        "sharing_scope": "PROJECT_SCOPED",
        "supersedes": [],
        "derived_from": [],
    }
    value.update(overrides)
    if "integrity_ref" not in overrides:
        value["integrity_ref"] = compute_integrity_ref(value)
    return value


def equipment(**overrides):
    value = {
        "equipment_id": "lean",
        "version": "4.0",
        "kind": "proof-assistant",
        "purpose": "Check formal proof terms.",
        "capability_contract": {"input": "lean-source", "output": "check-result"},
        "runtime_requirements": {"runtime": "lean"},
        "capacity": {"concurrency": 1},
        "data_handling": {"retention": "none"},
        "access_policy_ref": "equipment-policy",
        "availability": {"state": "AVAILABLE"},
        "known_failure_modes": [],
        "sharing_scope": "PROJECT_SCOPED",
    }
    value.update(overrides)
    if "integrity_ref" not in overrides:
        value["integrity_ref"] = compute_integrity_ref(value)
    return value


def grant(actor="actor-a", resource="math.formal@1.0.0", action="DISCOVER",
          domain="PROJECT_SCOPED", scope="project-1", destination="SELF",
          expires=5000, revoked=False):
    return {
        "actor_id": actor,
        "resource_ref": resource,
        "action": action,
        "data_domain": domain,
        "data_scope": scope,
        "destination": destination,
        "expires_at_ms": expires,
        "revoked": revoked,
    }


def selection_brief(**overrides):
    value = {
        "task_ref": "task-1", "actor_id": "actor-a", "data_domain": "PROJECT_SCOPED",
        "data_scope": "project-1", "destination": "SELF",
        "problem_classes": ["proof"], "available_inputs": ["problem"],
        "available_equipment": [], "task_tags": ["formal"], "model_id": "model-x",
        "hard_excluded_method_ids": [], "hard_excluded_method_kinds": [],
    }
    value.update(overrides)
    return value


class CognitivePortTests(unittest.TestCase):
    def test_versioned_json_schema_accepts_valid_resources(self):
        try:
            import json
            import jsonschema
            from pathlib import Path
        except ImportError:
            self.skipTest("jsonschema is optional in the minimal runtime")
        schema = json.loads(Path(__file__).with_name("cognitive_resource.schema.json").read_text())
        jsonschema.Draft202012Validator.check_schema(schema)
        validator = jsonschema.Draft202012Validator(schema)
        validator.validate(method())
        validator.validate(equipment())
        validator.validate(grant())
        with self.assertRaises(jsonschema.ValidationError):
            validator.validate(method(sharing_scope="PARTNER_SHARED"))

    def test_json_schema_rejects_mature_method_without_validation_evidence(self):
        import json
        import jsonschema
        from pathlib import Path
        schema = json.loads(Path(__file__).with_name("cognitive_resource.schema.json").read_text())
        validator = jsonschema.Draft202012Validator(schema)
        evidence = {
            "evidence_refs": [], "reviewer_ref": None,
            "scope_ref": None, "decision_ref": None,
        }
        with self.assertRaises(jsonschema.ValidationError):
            validator.validate(method(validation_evidence=evidence))

    def test_json_schema_accepts_candidate_without_validation_attestation(self):
        import json
        import jsonschema
        from pathlib import Path
        schema = json.loads(Path(__file__).with_name("cognitive_resource.schema.json").read_text())
        validator = jsonschema.Draft202012Validator(schema)
        evidence = {
            "evidence_refs": [], "reviewer_ref": None,
            "scope_ref": None, "decision_ref": None,
        }
        candidate = method(validation_state="CANDIDATE_DRAFT",
                           validation_evidence=evidence)
        validator.validate(candidate)

    def test_valid_method_descriptor(self):
        self.assertEqual(validate_method_descriptor(method())["method_id"], "math.formal")

    def test_missing_method_provenance_rejected(self):
        value = method(provenance={"source_actor_refs": []})
        with self.assertRaisesRegex(PortError, "PROVENANCE_MISSING_FIELDS"):
            validate_method_descriptor(value)

    def test_empty_provenance_sources_rejected(self):
        empty = {
            "source_actor_refs": [], "contributor_refs": [],
            "source_experience_refs": [], "creation_method": "unknown",
        }
        with self.assertRaisesRegex(PortError, "PROVENANCE_SOURCE_ACTOR_REQUIRED"):
            validate_method_descriptor(method(provenance=empty))

    def test_malformed_grant_snapshot_fails_closed(self):
        bad = grant()
        bad["destination"] = ""
        self.assertFalse(grant_allows(
            bad, actor_id="actor-a", resource_ref="math.formal@1.0.0",
            action="DISCOVER", data_domain="PROJECT_SCOPED",
            data_scope="project-1", destination="SELF", now_ms=1000,
        ))

    def test_invalid_scope_rejected(self):
        with self.assertRaisesRegex(PortError, "INVALID_SHARING_SCOPE"):
            validate_method_descriptor(method(sharing_scope="EVERYONE"))

    def test_duplicate_method_version_rejected(self):
        with self.assertRaisesRegex(PortError, "DUPLICATE_METHOD_VERSION"):
            validate_catalog([method(), method()], [])

    def test_equipment_descriptor_validated_separately(self):
        self.assertEqual(validate_equipment_descriptor(equipment())["equipment_id"], "lean")

    def test_discovery_requires_exact_grant(self):
        visible = discover_methods([method()], [grant()], actor_id="actor-a",
                                   data_domain="PROJECT_SCOPED", data_scope="project-1",
                                   destination="SELF", now_ms=1000)
        self.assertEqual([x["method_id"] for x in visible], ["math.formal"])
        hidden = discover_methods([method()], [grant(scope="other-project")],
                                  actor_id="actor-a", data_domain="PROJECT_SCOPED",
                                  data_scope="project-1", destination="SELF", now_ms=1000)
        self.assertEqual(hidden, [])

    def test_revoked_and_expired_grants_do_not_discover(self):
        for g in (grant(revoked=True), grant(expires=1000)):
            self.assertEqual(discover_methods([method()], [g], actor_id="actor-a",
                                              data_domain="PROJECT_SCOPED", data_scope="project-1",
                                              destination="SELF", now_ms=1000), [])

    def test_task_first_selection_proposes_without_winner(self):
        proposal = propose_selection({
            "task_ref": "task-1", "actor_id": "actor-a", "data_domain": "PROJECT_SCOPED",
            "data_scope": "project-1", "destination": "SELF",
            "problem_classes": ["proof"], "available_inputs": ["problem"], "task_tags": ["formal"],
            "available_equipment": [], "model_id": "model-x",
            "hard_excluded_method_ids": [], "hard_excluded_method_kinds": [],
        }, [method()], [])
        self.assertEqual(proposal["selection_state"], "PROPOSAL_ONLY")
        self.assertEqual(proposal["candidates"][0]["status"], "ELIGIBLE_FOR_AUTHORIZATION_CHECK")
        self.assertFalse(proposal["winner_selected"])
        self.assertFalse(proposal["invoked"])

    def test_hard_constraint_blocks_candidate(self):
        proposal = propose_selection({
            "task_ref": "task-1", "actor_id": "actor-a", "data_domain": "PROJECT_SCOPED",
            "data_scope": "project-1", "destination": "SELF",
            "problem_classes": ["proof"], "available_inputs": ["problem"], "task_tags": ["formal"],
            "available_equipment": [], "model_id": "model-x",
            "hard_excluded_method_ids": ["math.formal"], "hard_excluded_method_kinds": [],
        }, [method()], [])
        self.assertEqual(proposal["candidates"][0]["status"], "INCOMPATIBLE")
        self.assertIn("HARD_CONSTRAINT_EXCLUDED", proposal["candidates"][0]["blockers"])

    def test_model_mismatch_blocks_candidate(self):
        proposal = propose_selection({
            "task_ref": "task-1", "actor_id": "actor-a", "data_domain": "PROJECT_SCOPED",
            "data_scope": "project-1", "destination": "SELF",
            "problem_classes": ["proof"], "available_inputs": ["problem"], "task_tags": ["formal"],
            "available_equipment": [], "model_id": "model-y",
            "hard_excluded_method_ids": [], "hard_excluded_method_kinds": [],
        }, [method()], [])
        self.assertIn("MODEL_INCOMPATIBLE", proposal["candidates"][0]["blockers"])

    def test_missing_required_equipment_blocks_candidate(self):
        m = method(equipment_dependencies=[{
            "equipment_id": "lean", "version": "4.0", "required": True
        }])
        proposal = propose_selection({
            "task_ref": "task-1", "actor_id": "actor-a", "data_domain": "PROJECT_SCOPED",
            "data_scope": "project-1", "destination": "SELF",
            "problem_classes": ["proof"], "available_inputs": ["problem"], "task_tags": ["formal"],
            "available_equipment": [], "model_id": "model-x",
            "hard_excluded_method_ids": [], "hard_excluded_method_kinds": [],
        }, [m], [equipment()])
        self.assertIn("REQUIRED_EQUIPMENT_UNAVAILABLE:lean@4.0",
                      proposal["candidates"][0]["blockers"])

    def test_missing_task_tags_remains_unknown_not_eligible(self):
        proposal = propose_selection({
            "task_ref": "task-1", "actor_id": "actor-a", "data_domain": "PROJECT_SCOPED",
            "data_scope": "project-1", "destination": "SELF",
            "problem_classes": ["proof"], "available_inputs": ["problem"],
            "available_equipment": [], "task_tags": [], "model_id": "model-x",
            "hard_excluded_method_ids": [], "hard_excluded_method_kinds": [],
        }, [method()], [])
        self.assertEqual(proposal["candidates"][0]["status"], "POTENTIAL_REQUIRES_REVIEW")
        self.assertIn("TASK_TAGS_UNSPECIFIED", proposal["candidates"][0]["unknowns"])

    def test_unknown_compatibility_is_not_claimed_eligible(self):
        proposal = propose_selection({
            "task_ref": "task-1", "actor_id": "actor-a", "data_domain": "PROJECT_SCOPED",
            "data_scope": "project-1", "destination": "SELF",
            "problem_classes": ["proof"], "available_inputs": ["problem"], "task_tags": ["formal"],
            "available_equipment": [], "model_id": "model-x",
            "hard_excluded_method_ids": [], "hard_excluded_method_kinds": [],
        }, [method(model_compatibility=["UNKNOWN"])], [])
        self.assertEqual(proposal["candidates"][0]["status"], "POTENTIAL_REQUIRES_REVIEW")

    def test_invoke_authorization_requires_proposal_actor_and_scope(self):
        brief = selection_brief()
        catalog = [method()]
        proposal = propose_selection(brief, catalog, [])
        g = grant(action="INVOKE")
        self.assertEqual(
            authorize_selection(proposal, [g], task_brief=brief, methods=catalog, equipment=[],
                                actor_id="actor-a", data_domain="PROJECT_SCOPED",
                                data_scope="project-1", destination="SELF", now_ms=1000),
            ["math.formal@1.0.0"],
        )
        with self.assertRaisesRegex(PortError, "PRINCIPAL_OR_SCOPE_MISMATCH"):
            authorize_selection(proposal, [g], task_brief=brief, methods=catalog, equipment=[],
                                actor_id="actor-b", data_domain="PROJECT_SCOPED",
                                data_scope="project-1", destination="SELF", now_ms=1000)

    def test_required_equipment_needs_its_own_invoke_grant(self):
        m = method(equipment_dependencies=[{
            "equipment_id": "lean", "version": "4.0", "required": True
        }])
        brief = selection_brief(available_equipment=["lean@4.0"])
        catalog = [m]
        gear = [equipment()]
        proposal = propose_selection(brief, catalog, gear)
        method_grant = grant(action="INVOKE")
        self.assertEqual(
            authorize_selection(proposal, [method_grant], task_brief=brief,
                                methods=catalog, equipment=gear, actor_id="actor-a",
                                data_domain="PROJECT_SCOPED", data_scope="project-1",
                                destination="SELF", now_ms=1000),
            [],
        )
        equipment_grant = grant(resource="lean@4.0", action="INVOKE")
        self.assertEqual(
            authorize_selection(proposal, [method_grant, equipment_grant], task_brief=brief,
                                methods=catalog, equipment=gear, actor_id="actor-a",
                                data_domain="PROJECT_SCOPED", data_scope="project-1",
                                destination="SELF", now_ms=1000),
            ["math.formal@1.0.0"],
        )

    def test_tampered_proposal_cannot_drop_required_equipment_grant(self):
        m = method(equipment_dependencies=[{
            "equipment_id": "lean", "version": "4.0", "required": True
        }])
        brief = selection_brief(available_equipment=["lean@4.0"])
        catalog = [m]
        gear = [equipment()]
        proposal = propose_selection(brief, catalog, gear)
        proposal["candidates"][0]["required_equipment_refs"] = []
        with self.assertRaisesRegex(PortError, "SELECTION_PROPOSAL_MISMATCH"):
            authorize_selection(
                proposal, [grant(action="INVOKE")], task_brief=brief,
                methods=catalog, equipment=gear, actor_id="actor-a",
                data_domain="PROJECT_SCOPED", data_scope="project-1",
                destination="SELF", now_ms=1000,
            )

    def test_tampered_candidate_status_cannot_bypass_selection_blockers(self):
        brief = selection_brief(hard_excluded_method_ids=["math.formal"])
        catalog = [method()]
        proposal = propose_selection(brief, catalog, [])
        proposal["candidates"][0]["status"] = "ELIGIBLE_FOR_AUTHORIZATION_CHECK"
        with self.assertRaisesRegex(PortError, "SELECTION_PROPOSAL_MISMATCH"):
            authorize_selection(
                proposal, [grant(action="INVOKE")], task_brief=brief,
                methods=catalog, equipment=[], actor_id="actor-a",
                data_domain="PROJECT_SCOPED", data_scope="project-1",
                destination="SELF", now_ms=1000,
            )

    def test_method_read_is_separate_from_discovery(self):
        with self.assertRaisesRegex(PortError, "READ_AUTHORIZATION_DENIED"):
            describe_method([method()], [grant(action="DISCOVER")],
                            method_id="math.formal", version="1.0.0",
                            actor_id="actor-a", data_domain="PROJECT_SCOPED",
                            data_scope="project-1", destination="SELF", now_ms=1000)
        full = describe_method([method()], [grant(action="READ")],
                               method_id="math.formal", version="1.0.0",
                               actor_id="actor-a", data_domain="PROJECT_SCOPED",
                               data_scope="project-1", destination="SELF", now_ms=1000)
        self.assertIn("provenance", full)

    def test_equipment_discovery_and_read_are_separate(self):
        item = equipment()
        found = discover_equipment([item], [grant(resource="lean@4.0")],
                                   actor_id="actor-a", data_domain="PROJECT_SCOPED",
                                   data_scope="project-1", destination="SELF", now_ms=1000)
        self.assertEqual(len(found), 1)
        self.assertNotIn("data_handling", found[0])
        with self.assertRaisesRegex(PortError, "READ_AUTHORIZATION_DENIED"):
            describe_equipment([item], [grant(resource="lean@4.0")],
                               equipment_id="lean", version="4.0", actor_id="actor-a",
                               data_domain="PROJECT_SCOPED", data_scope="project-1",
                               destination="SELF", now_ms=1000)
        full = describe_equipment([item], [grant(resource="lean@4.0", action="READ")],
                                  equipment_id="lean", version="4.0", actor_id="actor-a",
                                  data_domain="PROJECT_SCOPED", data_scope="project-1",
                                  destination="SELF", now_ms=1000)
        self.assertIn("data_handling", full)

    def test_destination_and_data_domain_are_exact_grant_dimensions(self):
        self.assertFalse(grant_allows(
            grant(destination="OTHER"), actor_id="actor-a",
            resource_ref="math.formal@1.0.0", action="DISCOVER",
            data_domain="PROJECT_SCOPED", data_scope="project-1",
            destination="SELF", now_ms=1000,
        ))
        self.assertFalse(grant_allows(
            grant(domain="RELATION_SHARED"), actor_id="actor-a",
            resource_ref="math.formal@1.0.0", action="DISCOVER",
            data_domain="PROJECT_SCOPED", data_scope="project-1",
            destination="SELF", now_ms=1000,
        ))

    def test_task_brief_requires_domain_and_destination(self):
        brief = {
            "task_ref": "task-1", "actor_id": "actor-a",
            "data_scope": "project-1", "problem_classes": ["proof"],
            "available_inputs": ["problem"], "available_equipment": [],
            "task_tags": ["formal"], "model_id": "model-x",
            "hard_excluded_method_ids": [], "hard_excluded_method_kinds": [],
        }
        with self.assertRaisesRegex(PortError, "TASK_BRIEF_MISSING:data_domain"):
            propose_selection(brief, [method()], [])

    def test_method_read_rejects_wrong_destination(self):
        with self.assertRaisesRegex(PortError, "READ_AUTHORIZATION_DENIED"):
            describe_method([method()], [grant(action="READ", destination="OTHER")],
                            method_id="math.formal", version="1.0.0",
                            actor_id="actor-a", data_domain="PROJECT_SCOPED",
                            data_scope="project-1", destination="SELF", now_ms=1000)

    def test_required_equipment_cannot_cross_data_domain(self):
        m = method(equipment_dependencies=[{
            "equipment_id": "lean", "version": "4.0", "required": True
        }])
        proposal = propose_selection({
            "task_ref": "task-1", "actor_id": "actor-a", "data_domain": "PROJECT_SCOPED",
            "data_scope": "project-1", "destination": "SELF",
            "problem_classes": ["proof"], "available_inputs": ["problem"],
            "available_equipment": ["lean@4.0"], "task_tags": ["formal"],
            "model_id": "model-x", "hard_excluded_method_ids": [],
            "hard_excluded_method_kinds": [],
        }, [m], [equipment(sharing_scope="ACTOR_PRIVATE")])
        self.assertIn("EQUIPMENT_DATA_DOMAIN_MISMATCH:lean@4.0",
                      proposal["candidates"][0]["blockers"])

    def test_unknown_equipment_availability_remains_unknown(self):
        m = method(equipment_dependencies=[{
            "equipment_id": "lean", "version": "4.0", "required": True
        }])
        proposal = propose_selection({
            "task_ref": "task-1", "actor_id": "actor-a", "data_domain": "PROJECT_SCOPED",
            "data_scope": "project-1", "destination": "SELF",
            "problem_classes": ["proof"], "available_inputs": ["problem"],
            "available_equipment": ["lean@4.0"], "task_tags": ["formal"],
            "model_id": "model-x", "hard_excluded_method_ids": [],
            "hard_excluded_method_kinds": [],
        }, [m], [equipment(availability={"state": "UNKNOWN"})])
        self.assertEqual(proposal["candidates"][0]["status"], "POTENTIAL_REQUIRES_REVIEW")
        self.assertIn("EQUIPMENT_AVAILABILITY_UNKNOWN:lean@4.0",
                      proposal["candidates"][0]["unknowns"])

    def test_invalid_equipment_availability_state_rejected(self):
        with self.assertRaisesRegex(PortError, "INVALID_EQUIPMENT_AVAILABILITY_STATE"):
            validate_equipment_descriptor(equipment(availability={"state": "MAYBE"}))

    def test_malformed_discovery_domain_fails_closed(self):
        with self.assertRaisesRegex(PortError, "INVALID_DATA_DOMAIN"):
            discover_equipment([equipment()], [], actor_id="actor-a",
                               data_domain=[], data_scope="project-1",
                               destination="SELF", now_ms=1000)

    def test_cultivation_cannot_skip_validation(self):
        with self.assertRaisesRegex(PortError, "TRANSITION_NOT_ALLOWED"):
            transition_cultivation("CANDIDATE_DRAFT", "SHAREABLE_WITH_AUTHORIZATION",
                                   evidence_refs=["test-1"], reviewer_ref="reviewer",
                                   sharing_authorized=True)

    def test_validation_requires_evidence_and_reviewer(self):
        with self.assertRaisesRegex(PortError, "INDEPENDENT_VALIDATION_EVIDENCE_REQUIRED"):
            transition_cultivation("VALIDATION_PENDING", "VALIDATED_WITHIN_SCOPE",
                                   evidence_refs=[], reviewer_ref=None)

    def test_shareable_requires_separate_authority(self):
        with self.assertRaisesRegex(PortError, "SHARING_AUTHORITY_AND_VALIDATION_REQUIRED"):
            transition_cultivation("VALIDATED_WITHIN_SCOPE", "SHAREABLE_WITH_AUTHORIZATION",
                                   evidence_refs=["replay-1"], reviewer_ref="reviewer",
                                   sharing_authorized=False)
        self.assertEqual(
            transition_cultivation("VALIDATED_WITHIN_SCOPE", "SHAREABLE_WITH_AUTHORIZATION",
                                   evidence_refs=["replay-1"], reviewer_ref="reviewer",
                                   sharing_authorized=True),
            "SHAREABLE_WITH_AUTHORIZATION",
        )


    def test_method_descriptor_rejects_unknown_top_level_fields(self):
        value = method(untrusted_authority="ALLOW_ALL")
        with self.assertRaisesRegex(PortError, "METHOD_UNKNOWN_FIELDS:untrusted_authority"):
            validate_method_descriptor(value)

    def test_equipment_descriptor_rejects_unknown_top_level_fields(self):
        value = equipment(host_binding="live")
        with self.assertRaisesRegex(PortError, "EQUIPMENT_UNKNOWN_FIELDS:host_binding"):
            validate_equipment_descriptor(value)

    def test_nested_provenance_rejects_unknown_fields(self):
        provenance = dict(method()["provenance"])
        provenance["owner_override"] = "actor-b"
        with self.assertRaisesRegex(PortError, "PROVENANCE_UNKNOWN_FIELDS:owner_override"):
            validate_method_descriptor(method(provenance=provenance))

    def test_equipment_dependency_rejects_unknown_fields(self):
        value = method(equipment_dependencies=[{
            "equipment_id": "lean", "version": "4.0",
            "required": True, "grant_override": True,
        }])
        with self.assertRaisesRegex(PortError, "EQUIPMENT_DEPENDENCY_UNKNOWN_FIELDS:grant_override"):
            validate_method_descriptor(value)

    def test_grant_snapshot_rejects_unknown_fields(self):
        value = grant()
        value["authority_override"] = True
        self.assertFalse(grant_allows(
            value, actor_id="actor-a", resource_ref="math.formal@1.0.0",
            action="DISCOVER", data_domain="PROJECT_SCOPED",
            data_scope="project-1", destination="SELF", now_ms=1000,
        ))

    def test_task_brief_rejects_unknown_fields(self):
        brief = selection_brief(authority_override=True)
        with self.assertRaisesRegex(PortError, "TASK_BRIEF_UNKNOWN_FIELDS:authority_override"):
            propose_selection(brief, [method()], [])

    def test_grant_snapshot_rejects_overlong_identity_fields(self):
        value = grant(actor="a" * 513)
        self.assertFalse(grant_allows(
            value, actor_id="a" * 513, resource_ref="math.formal@1.0.0",
            action="DISCOVER", data_domain="PROJECT_SCOPED",
            data_scope="project-1", destination="SELF", now_ms=1000,
        ))

    def test_grant_snapshot_rejects_negative_expiry_and_clock(self):
        negative_expiry = grant(expires=-1)
        self.assertFalse(grant_allows(
            negative_expiry, actor_id="actor-a", resource_ref="math.formal@1.0.0",
            action="DISCOVER", data_domain="PROJECT_SCOPED",
            data_scope="project-1", destination="SELF", now_ms=-2,
        ))
        self.assertFalse(grant_allows(
            grant(), actor_id="actor-a", resource_ref="math.formal@1.0.0",
            action="DISCOVER", data_domain="PROJECT_SCOPED",
            data_scope="project-1", destination="SELF", now_ms=-1,
        ))

    def test_grant_snapshot_rejects_boolean_timestamps(self):
        value = grant()
        value["expires_at_ms"] = True
        self.assertFalse(grant_allows(
            value, actor_id="actor-a", resource_ref="math.formal@1.0.0",
            action="DISCOVER", data_domain="PROJECT_SCOPED",
            data_scope="project-1", destination="SELF", now_ms=1000,
        ))
        self.assertFalse(grant_allows(
            grant(), actor_id="actor-a", resource_ref="math.formal@1.0.0",
            action="DISCOVER", data_domain="PROJECT_SCOPED",
            data_scope="project-1", destination="SELF", now_ms=True,
        ))

    def test_validated_method_requires_validation_evidence_record(self):
        value = method()
        value.pop("validation_evidence")
        with self.assertRaisesRegex(PortError, "METHOD_MISSING_FIELDS:validation_evidence"):
            validate_method_descriptor(value)

    def test_validated_method_requires_nonempty_evidence_refs(self):
        evidence = dict(method()["validation_evidence"])
        evidence["evidence_refs"] = []
        with self.assertRaisesRegex(PortError, "VALIDATION_EVIDENCE_REQUIRED"):
            validate_method_descriptor(method(validation_evidence=evidence))

    def test_validation_reviewer_must_not_be_a_declared_contributor(self):
        evidence = dict(method()["validation_evidence"])
        evidence["reviewer_ref"] = "actor-a"
        with self.assertRaisesRegex(PortError, "VALIDATION_REVIEWER_NOT_INDEPENDENT"):
            validate_method_descriptor(method(validation_evidence=evidence))

    def test_candidate_method_may_remain_unvalidated_without_review_claim(self):
        evidence = {
            "evidence_refs": [], "reviewer_ref": None,
            "scope_ref": None, "decision_ref": None,
        }
        candidate = method(validation_state="CANDIDATE_DRAFT",
                           validation_evidence=evidence)
        validate_method_descriptor(candidate)
        proposal = propose_selection(selection_brief(), [candidate], [])
        self.assertEqual(proposal["candidates"][0]["status"], "POTENTIAL_REQUIRES_REVIEW")
        self.assertIn("METHOD_NOT_VALIDATED_WITHIN_SCOPE",
                      proposal["candidates"][0]["unknowns"])

    def test_method_integrity_digest_detects_nested_mutation(self):
        value = method()
        value["procedure_contract"]["mode"] = "tampered"
        with self.assertRaisesRegex(PortError, "METHOD_INTEGRITY_MISMATCH"):
            validate_method_descriptor(value)

    def test_equipment_integrity_digest_detects_mutation(self):
        value = equipment()
        value["data_handling"]["retention"] = "indefinite"
        with self.assertRaisesRegex(PortError, "EQUIPMENT_INTEGRITY_MISMATCH"):
            validate_equipment_descriptor(value)

    def test_integrity_ref_requires_canonical_sha256_format(self):
        with self.assertRaisesRegex(PortError, "METHOD_INTEGRITY_REF_FORMAT_INVALID"):
            validate_method_descriptor(method(integrity_ref="artifact:unverified"))
        with self.assertRaisesRegex(PortError, "EQUIPMENT_INTEGRITY_REF_FORMAT_INVALID"):
            validate_equipment_descriptor(equipment(integrity_ref="sha256:abc"))

    def test_method_descriptor_non_string_unknown_key_fails_closed(self):
        value = method()
        value[7] = "unexpected"
        with self.assertRaisesRegex(PortError, "METHOD_UNKNOWN_FIELDS"):
            validate_method_descriptor(value)

    def test_nested_provenance_non_string_unknown_key_fails_closed(self):
        value = method()
        value["provenance"][7] = "unexpected"
        with self.assertRaisesRegex(PortError, "PROVENANCE_UNKNOWN_FIELDS"):
            validate_method_descriptor(value)

    def test_task_brief_non_string_unknown_key_fails_closed(self):
        brief = selection_brief()
        brief[7] = "unexpected"
        with self.assertRaisesRegex(PortError, "TASK_BRIEF_UNKNOWN_FIELDS"):
            propose_selection(brief, [method()], [])

    def test_task_brief_rejects_string_subclass_key_before_membership(self):
        class ExplosiveString(str):
            armed = False
            def __hash__(self):
                return hash("task_ref")
            def __eq__(self, other):
                if type(self).armed:
                    raise AssertionError("untrusted task key equality must not execute")
                return False

        brief = selection_brief()
        task_ref = brief.pop("task_ref")
        brief[ExplosiveString("untrusted")] = "payload"
        brief["task_ref"] = task_ref
        ExplosiveString.armed = True
        try:
            with self.assertRaisesRegex(PortError, "TASK_BRIEF_UNKNOWN_FIELDS"):
                propose_selection(brief, [method()], [])
        finally:
            ExplosiveString.armed = False

    def test_equipment_availability_rejects_string_subclass_key_before_get(self):
        class ExplosiveString(str):
            armed = False
            def __hash__(self):
                return hash("state")
            def __eq__(self, other):
                if type(self).armed:
                    raise AssertionError("untrusted availability key equality must not execute")
                return False

        value = equipment()
        availability = {ExplosiveString("untrusted"): "payload", "state": "AVAILABLE"}
        value["availability"] = availability
        ExplosiveString.armed = True
        try:
            with self.assertRaisesRegex(PortError, "INVALID_AVAILABILITY"):
                validate_equipment_descriptor(value)
        finally:
            ExplosiveString.armed = False




    def test_integrity_rejects_nested_dict_subclass_view_override(self):
        class DeceptiveDict(dict):
            def items(self):
                return [("masked", "value")]

        value = method()
        value["procedure_contract"]["payload"] = DeceptiveDict({"actual": "value"})
        with self.assertRaisesRegex(PortError, "INTEGRITY_NON_JSON_VALUE"):
            validate_method_descriptor(value)

    def test_integrity_rejects_oversized_aggregate_string_payload(self):
        value = method()
        value["procedure_contract"]["payload"] = "x" * 1_000_001
        with self.assertRaisesRegex(PortError, "INTEGRITY_STRING_LIMIT"):
            validate_method_descriptor(value)

    def test_integrity_string_budget_counts_keys_and_aggregates_nested_strings(self):
        import cognitive_port

        original = cognitive_port.MAX_CANONICAL_JSON_STRING_CHARS
        try:
            cognitive_port.MAX_CANONICAL_JSON_STRING_CHARS = 5
            # Inclusive boundary: one key + one value totals exactly five.
            self.assertTrue(compute_integrity_ref({"k": "1234"}).startswith("sha256:"))
            # The key and value share one budget; limit + 1 must fail.
            with self.assertRaisesRegex(PortError, "INTEGRITY_STRING_LIMIT"):
                compute_integrity_ref({"k": "12345"})
            # Multiple individually-small values aggregate across sibling fields.
            with self.assertRaisesRegex(PortError, "INTEGRITY_STRING_LIMIT"):
                compute_integrity_ref({"a": "12", "b": "123"})
            # Individually-small nested keys and values still share one budget.
            with self.assertRaisesRegex(PortError, "INTEGRITY_STRING_LIMIT"):
                compute_integrity_ref({"a": {"b": "1234"}})
        finally:
            cognitive_port.MAX_CANONICAL_JSON_STRING_CHARS = original


    def test_integrity_rejects_nested_list_subclass_iteration_override(self):
        class DeceptiveList(list):
            def __iter__(self):
                return iter(["masked"])

        value = method()
        value["procedure_contract"]["steps"] = DeceptiveList(["actual"])
        with self.assertRaisesRegex(PortError, "INTEGRITY_NON_JSON_VALUE"):
            validate_method_descriptor(value)

    def test_integrity_rejects_non_string_nested_object_keys(self):
        value = method()
        value["procedure_contract"]["nested"] = {7: "unexpected"}
        with self.assertRaisesRegex(PortError, "INTEGRITY_NON_JSON_OBJECT_KEY"):
            validate_method_descriptor(value)


    def test_json_schema_rejects_whitespace_only_nonempty_string(self):
        import json
        import jsonschema
        from pathlib import Path
        schema = json.loads(Path(__file__).with_name("cognitive_resource.schema.json").read_text())
        validator = jsonschema.Draft202012Validator(schema)
        value = method(title="   ")
        with self.assertRaises(jsonschema.ValidationError):
            validator.validate(value)
        with self.assertRaisesRegex(PortError, "INVALID_TITLE"):
            validate_method_descriptor(value)

    def test_json_schema_rejects_empty_validation_evidence_strings(self):
        import json
        import jsonschema
        from pathlib import Path
        schema = json.loads(Path(__file__).with_name("cognitive_resource.schema.json").read_text())
        validator = jsonschema.Draft202012Validator(schema)
        for field in ("reviewer_ref", "scope_ref", "decision_ref"):
            evidence = {
                "evidence_refs": [], "reviewer_ref": None,
                "scope_ref": None, "decision_ref": None,
            }
            evidence[field] = ""
            value = method(validation_state="CANDIDATE_DRAFT",
                           validation_evidence=evidence)
            with self.subTest(field=field):
                with self.assertRaises(jsonschema.ValidationError):
                    validator.validate(value)
                with self.assertRaises(PortError):
                    validate_method_descriptor(value)


    def test_grant_allows_rejects_non_string_expected_context(self):
        expected = {
            "actor_id": "actor-a", "resource_ref": "math.formal@1.0.0",
            "action": "DISCOVER", "data_domain": "PROJECT_SCOPED",
            "data_scope": "project-1", "destination": "SELF", "now_ms": 1000,
        }
        for field in ("actor_id", "resource_ref", "action", "data_domain",
                      "data_scope", "destination"):
            malformed = dict(expected)
            malformed[field] = object()
            with self.subTest(field=field):
                self.assertFalse(grant_allows(grant(), **malformed))

    def test_authorize_selection_rejects_non_string_context_before_comparison(self):
        brief = selection_brief()
        catalog = [method()]
        proposal = propose_selection(brief, catalog, [])

        class ExplosiveEquality:
            def __eq__(self, other):
                raise AssertionError("untrusted equality must not execute")

        with self.assertRaisesRegex(PortError, "INVALID_ACTOR_ID"):
            authorize_selection(
                proposal, [grant(action="INVOKE")], task_brief=brief,
                methods=catalog, equipment=[], actor_id=ExplosiveEquality(),
                data_domain="PROJECT_SCOPED", data_scope="project-1",
                destination="SELF", now_ms=1000,
            )

    def test_authorize_selection_rejects_non_json_proposal_content(self):
        brief = selection_brief()
        catalog = [method()]
        proposal = propose_selection(brief, catalog, [])

        class ExplosiveEquality:
            def __eq__(self, other):
                raise AssertionError("untrusted equality must not execute")

        proposal["untrusted"] = ExplosiveEquality()
        with self.assertRaisesRegex(PortError, "INVALID_SELECTION_PROPOSAL_CONTENT"):
            authorize_selection(
                proposal, [grant(action="INVOKE")], task_brief=brief,
                methods=catalog, equipment=[], actor_id="actor-a",
                data_domain="PROJECT_SCOPED", data_scope="project-1",
                destination="SELF", now_ms=1000,
            )


    def test_authorize_selection_validates_selection_state_before_comparison(self):
        brief = selection_brief()
        catalog = [method()]
        proposal = propose_selection(brief, catalog, [])

        class ExplosiveEquality:
            def __eq__(self, other):
                raise AssertionError("untrusted equality must not execute")

        proposal["selection_state"] = ExplosiveEquality()
        with self.assertRaisesRegex(PortError, "INVALID_SELECTION_PROPOSAL_CONTENT"):
            authorize_selection(
                proposal, [grant(action="INVOKE")], task_brief=brief,
                methods=catalog, equipment=[], actor_id="actor-a",
                data_domain="PROJECT_SCOPED", data_scope="project-1",
                destination="SELF", now_ms=1000,
            )


    def test_revoked_method_is_hard_blocked_from_selection_and_authorization(self):
        brief = selection_brief()
        catalog = [method(validation_state="REVOKED")]
        proposal = propose_selection(brief, catalog, [])
        candidate = proposal["candidates"][0]
        self.assertEqual(candidate["status"], "INCOMPATIBLE")
        self.assertIn("METHOD_REVOKED", candidate["blockers"])
        self.assertEqual(
            authorize_selection(
                proposal, [grant(action="INVOKE")], task_brief=brief,
                methods=catalog, equipment=[], actor_id="actor-a",
                data_domain="PROJECT_SCOPED", data_scope="project-1",
                destination="SELF", now_ms=1000,
            ),
            [],
        )

    def test_deprecated_method_is_hard_blocked_from_selection_and_authorization(self):
        brief = selection_brief()
        catalog = [method(validation_state="DEPRECATED")]
        proposal = propose_selection(brief, catalog, [])
        candidate = proposal["candidates"][0]
        self.assertEqual(candidate["status"], "INCOMPATIBLE")
        self.assertIn("METHOD_DEPRECATED", candidate["blockers"])
        self.assertEqual(
            authorize_selection(
                proposal, [grant(action="INVOKE")], task_brief=brief,
                methods=catalog, equipment=[], actor_id="actor-a",
                data_domain="PROJECT_SCOPED", data_scope="project-1",
                destination="SELF", now_ms=1000,
            ),
            [],
        )


    def test_describe_method_rejects_malicious_identifier_before_comparison(self):
        class ExplosiveEquality:
            def __eq__(self, other):
                raise AssertionError("untrusted equality must not execute")

        with self.assertRaisesRegex(PortError, "INVALID_METHOD_ID"):
            describe_method(
                [method()], [grant(action="READ")], method_id=ExplosiveEquality(),
                version="1.0.0", actor_id="actor-a", data_domain="PROJECT_SCOPED",
                data_scope="project-1", destination="SELF", now_ms=1000,
            )

    def test_describe_equipment_rejects_malicious_identifier_before_comparison(self):
        class ExplosiveEquality:
            def __eq__(self, other):
                raise AssertionError("untrusted equality must not execute")

        with self.assertRaisesRegex(PortError, "INVALID_EQUIPMENT_ID"):
            describe_equipment(
                [equipment()], [grant(resource="lean@4.0", action="READ")],
                equipment_id=ExplosiveEquality(), version="4.0",
                actor_id="actor-a", data_domain="PROJECT_SCOPED",
                data_scope="project-1", destination="SELF", now_ms=1000,
            )

    def test_discovery_rejects_malformed_actor_context_before_resource_comparison(self):
        class ExplosiveEquality:
            def __eq__(self, other):
                raise AssertionError("untrusted equality must not execute")

        with self.assertRaisesRegex(PortError, "INVALID_ACTOR_ID"):
            discover_methods(
                [method()], [grant()], actor_id=ExplosiveEquality(),
                data_domain="PROJECT_SCOPED", data_scope="project-1",
                destination="SELF", now_ms=1000,
            )
        with self.assertRaisesRegex(PortError, "INVALID_ACTOR_ID"):
            discover_equipment(
                [equipment()], [grant(resource="lean@4.0")],
                actor_id=ExplosiveEquality(), data_domain="PROJECT_SCOPED",
                data_scope="project-1", destination="SELF", now_ms=1000,
            )


    def test_describe_method_returns_detached_nested_snapshot(self):
        catalog = [method()]
        result = describe_method(
            catalog, [grant(action="READ")], method_id="math.formal",
            version="1.0.0", actor_id="actor-a", data_domain="PROJECT_SCOPED",
            data_scope="project-1", destination="SELF", now_ms=1000,
        )
        result["procedure_contract"]["mode"] = "mutated"
        self.assertEqual(catalog[0]["procedure_contract"]["mode"], "adaptive")
        validate_method_descriptor(catalog[0])

    def test_describe_equipment_returns_detached_nested_snapshot(self):
        catalog = [equipment()]
        result = describe_equipment(
            catalog, [grant(resource="lean@4.0", action="READ")],
            equipment_id="lean", version="4.0", actor_id="actor-a",
            data_domain="PROJECT_SCOPED", data_scope="project-1",
            destination="SELF", now_ms=1000,
        )
        result["data_handling"]["retention"] = "mutated"
        self.assertEqual(catalog[0]["data_handling"]["retention"], "none")
        validate_equipment_descriptor(catalog[0])


    def test_canonical_tree_node_budget_bounds_wide_list_work_stack(self):
        import cognitive_port
        original = cognitive_port.MAX_CANONICAL_JSON_NODES
        try:
            cognitive_port.MAX_CANONICAL_JSON_NODES = 16
            with self.assertRaisesRegex(PortError, "INTEGRITY_NODE_LIMIT"):
                compute_integrity_ref({"wide": list(range(10000))})
        finally:
            cognitive_port.MAX_CANONICAL_JSON_NODES = original

    def test_canonical_tree_node_budget_bounds_wide_object_work_stack(self):
        import cognitive_port
        original = cognitive_port.MAX_CANONICAL_JSON_NODES
        try:
            cognitive_port.MAX_CANONICAL_JSON_NODES = 16
            with self.assertRaisesRegex(PortError, "INTEGRITY_NODE_LIMIT"):
                compute_integrity_ref({"wide": {f"k{i}": i for i in range(10000)}})
        finally:
            cognitive_port.MAX_CANONICAL_JSON_NODES = original


    def test_required_fields_rejects_string_subclass_key_before_set_operations(self):
        class ExplosiveString(str):
            armed = False
            def __hash__(self):
                return hash("title")
            def __eq__(self, other):
                if type(self).armed:
                    raise AssertionError("untrusted key equality must not execute")
                return False
            def __ne__(self, other):
                if type(self).armed:
                    raise AssertionError("untrusted key inequality must not execute")
                return True

        value = method()
        value.pop("title")
        value[ExplosiveString("untrusted")] = "payload"
        value["title"] = "Formal reasoning"
        ExplosiveString.armed = True
        try:
            with self.assertRaisesRegex(PortError, "METHOD_UNKNOWN_FIELDS"):
                validate_method_descriptor(value)
        finally:
            ExplosiveString.armed = False

    def test_integrity_hash_rejects_string_subclass_key_before_filtering(self):
        class ExplosiveString(str):
            def __hash__(self):
                return hash("integrity_ref")
            def __eq__(self, other):
                raise AssertionError("untrusted key equality must not execute")
            def __ne__(self, other):
                raise AssertionError("untrusted key inequality must not execute")

        value = {"safe": "value", ExplosiveString("untrusted"): "payload"}
        with self.assertRaisesRegex(PortError, "INTEGRITY_NON_JSON_OBJECT_KEY"):
            compute_integrity_ref(value)


    def test_grant_snapshot_rejects_string_subclass_key_before_set_equality(self):
        class ExplosiveString(str):
            armed = False
            def __hash__(self):
                return hash("actor_id")
            def __eq__(self, other):
                if type(self).armed:
                    raise AssertionError("untrusted grant key equality must not execute")
                return False

        snapshot = grant()
        snapshot.pop("actor_id")
        snapshot[ExplosiveString("untrusted")] = "payload"
        snapshot["actor_id"] = "actor-a"
        ExplosiveString.armed = True
        try:
            self.assertFalse(grant_allows(
                snapshot, actor_id="actor-a", resource_ref="math.formal@1.0.0",
                action="DISCOVER", data_domain="PROJECT_SCOPED",
                data_scope="project-1", destination="SELF", now_ms=1000,
            ))
        finally:
            ExplosiveString.armed = False


if __name__ == "__main__":
    unittest.main()
