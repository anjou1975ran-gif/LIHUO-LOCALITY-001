import copy
import unittest
from beta1_contracts import *
class Contracts(unittest.TestCase):
 def cp(self,cid,payload,parent=None):
  return create_checkpoint(checkpoint_id=cid,owner_id="NODE-512",namespace="LH-N-140/test",schema_version="1",captured_at="2026-12-24T00:00:00Z",payload=payload,parent_ref=parent)
 def test_checkpoint_hash_and_tamper(self):
  a=self.cp("a",{"v":1}); self.assertEqual(validate_checkpoint(a)["checkpoint_id"],"a")
  bad=dict(a); bad["payload"]={"v":2}
  with self.assertRaises(ContractError): validate_checkpoint(bad)
 def test_import_quarantine_no_authority(self):
  x=import_checkpoint_untrusted(self.cp("a",{"v":1})); self.assertEqual(x["standing"],"QUARANTINED_REFERENCE"); self.assertIsNone(x["grant"]); self.assertFalse(x["dispatch"])
 def test_copy_same_identity_only(self):
  a=self.cp("a",{"v":1}); self.assertEqual(classify_copy(a,copy.deepcopy(a))["standing"],"CONFIRMED_IDENTITY_COPY")
  with self.assertRaises(ContractError): classify_copy(a,self.cp("b",{"v":1}))
 def test_receipt_mutation_repin(self):
  r=create_receipt(receipt_id="r",request_digest="q",contract_digest="c",state="CONFIRMED",body={"ok":True},evidence_ref="obs:1",confirmer_claim="fixture")
  r["body_canonical"]='{"ok":false}'
  with self.assertRaises(ContractError): consume_receipt(r,expected_receipt_digest=r["receipt_digest"],expected_request_digest="q",expected_contract_digest="c")
 def test_receipt_request_binding(self):
  r=create_receipt(receipt_id="r",request_digest="q",contract_digest="c",state="UNKNOWN",body={"why":"ambiguous"},evidence_ref=None,confirmer_claim="fixture")
  with self.assertRaises(ContractError): consume_receipt(r,expected_receipt_digest=r["receipt_digest"],expected_request_digest="wrong",expected_contract_digest="c")
 def test_work_index_is_reference_only(self):
  cp=self.cp("a",{"tasks":[]}); idx=create_work_index_entry(entry_id="i",work_id="w",owner_id="NODE-512",namespace="LH-N-140/test",checkpoint=cp,updated_at="now")
  self.assertNotIn("payload",idx); self.assertFalse(resolve_work_index_entry(idx,{"a":cp},expected_owner="NODE-512",expected_namespace="LH-N-140/test")["index_is_authoritative_state"])
 def test_work_index_dangling_and_stale(self):
  cp=self.cp("a",{"v":1}); idx=create_work_index_entry(entry_id="i",work_id="w",owner_id="NODE-512",namespace="LH-N-140/test",checkpoint=cp,updated_at="now")
  with self.assertRaises(ContractError): resolve_work_index_entry(idx,{},expected_owner="NODE-512",expected_namespace="LH-N-140/test")
  with self.assertRaises(ContractError): resolve_work_index_entry(idx,{"a":self.cp("a",{"v":2})},expected_owner="NODE-512",expected_namespace="LH-N-140/test")
 def test_duplicate_work_index_entry_id_holds(self):
  with self.assertRaises(ContractError): validate_unique_work_index_entries([{"entry_id":"x"},{"entry_id":"x"}])
 def test_succession_requires_event(self):
  a=self.cp("a",{"v":1}); b=self.cp("b",{"v":2},{"checkpoint_id":"a","payload_digest":a["payload_digest"]})
  self.assertEqual(classify_succession(a,b,transition_event=None)["standing"],"RECONCILE_HOLD")
  core={"event_id":"e","actor_id":"NODE-512","observed_at":"now","source_ref":{"checkpoint_id":"a","payload_digest":a["payload_digest"]},"target_ref":{"checkpoint_id":"b","payload_digest":b["payload_digest"]}}
  self.assertEqual(classify_succession(a,b,transition_event={**core,"event_digest":digest(core)})["standing"],"CAUSAL_EDGE_EVIDENCED")
 def test_divergence_needs_common_ancestor_and_readbacks(self):
  a=self.cp("a",{"v":0}); parent={"checkpoint_id":"a","payload_digest":a["payload_digest"]}
  b=self.cp("b",{"v":1},parent); c=self.cp("c",{"v":2},parent)
  self.assertFalse(classify_divergence(a,b,c,left_readback_ref=None,right_readback_ref="obs:c")["fork_proven"])
  out=classify_divergence(a,b,c,left_readback_ref="obs:b",right_readback_ref="obs:c")
  self.assertTrue(out["state_divergence_observed"]); self.assertFalse(out["fork_proven"])
 def test_hash_difference_alone_not_divergence(self):
  a=self.cp("a",{"v":0}); b=self.cp("b",{"v":1}); c=self.cp("c",{"v":2})
  self.assertEqual(classify_divergence(a,b,c,left_readback_ref="b",right_readback_ref="c")["standing"],"RECONCILE_HOLD")
 def test_unknown_never_redispatches(self):
  x=decide_recovery(effect_state="UNKNOWN",checkpoint_valid=True,ledger_reconciled=True,current_authority="ALLOW")
  self.assertEqual(x["decision"],"RECONCILE"); self.assertFalse(x["dispatch"]); self.assertIsNone(x["grant"])
 def test_missing_authority_holds(self):
  x=decide_recovery(effect_state="NONE",checkpoint_valid=True,ledger_reconciled=True,current_authority="UNKNOWN")
  self.assertEqual(x["decision"],"HOLD"); self.assertFalse(x["dispatch"])

 def test_operational_copy_ignores_advisory_next_text_without_lineage(self):
  base={"schema":1,"owner":"NODE-512","host":"EPHEMERAL","constraints":["NO-WORK","TEST_FIXTURE_ONLY"],"sources":["#202","#189"],"tasks":[{"id":"ALPHA11-GATE-A","state":"ACTIVE","effect":"NONE","next":"Read pinned checkpoint and verify before continuing"}]}
  changed_advice=copy.deepcopy(base)
  changed_advice["tasks"][0]["next"]="Freeze source and logs; verify clean replay; then new ordinary conversation"
  a=self.cp("save-a",base); b=self.cp("index-b",changed_advice)
  out=classify_operational_copy(a,b)
  self.assertEqual(out["relation"],"COPY_OPERATIONAL")
  self.assertEqual(out["standing"],"SAME_OPERATIONAL_WORK_ANSWER")
  self.assertFalse(out["full_checkpoint_hashes_equal"])
  self.assertFalse(out["causal_succession"])
  self.assertFalse(out["fork_proven"])
  self.assertEqual(out["metadata_differences"],["NON_OPERATIONAL_OR_ADVISORY_METADATA_DIFFERS"])
 def test_operational_copy_rejects_actual_task_state_difference(self):
  base={"schema":1,"owner":"NODE-512","host":"EPHEMERAL","constraints":["NO-WORK"],"sources":["#202"],"tasks":[{"id":"T1","state":"ACTIVE","effect":"NONE","next":"A"}]}
  changed=copy.deepcopy(base); changed["tasks"][0]["state"]="HOLD"
  out=classify_operational_copy(self.cp("a",base),self.cp("b",changed))
  self.assertEqual(out["relation"],"NOT_COPY_OPERATIONAL")
  self.assertEqual(out["standing"],"OPERATIONAL_STATE_DIFFERENCE")
 def test_operational_copy_requires_same_owner_namespace(self):
  base={"schema":1,"owner":"NODE-512","host":"EPHEMERAL","constraints":["NO-WORK"],"sources":["#202"],"tasks":[{"id":"T1","state":"ACTIVE","effect":"NONE"}]}
  a=self.cp("a",base)
  other=create_checkpoint(checkpoint_id="b",owner_id="NODE-509",namespace="LH-N-140/test",schema_version="1",captured_at="2026-12-24T00:00:00Z",payload=base)
  with self.assertRaises(ContractError): classify_operational_copy(a,other)

 def test_operational_copy_rejects_unclassified_payload_fields(self):
  base={"schema":1,"owner":"NODE-512","host":"EPHEMERAL","constraints":["NO-WORK"],"sources":["#202"],"tasks":[{"id":"T1","state":"ACTIVE","effect":"NONE","next":"continue"}]}
  altered=copy.deepcopy(base); altered["unclassified_authority"]="ALLOW"
  with self.assertRaises(ContractError):
   classify_operational_copy(self.cp("a",base),self.cp("b",altered))
