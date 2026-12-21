import unittest

from social_action_aftermath import SocialActionAftermathLedger,ActionObservationPolicy
from social_actions import RecipientResponse,SocialActionKind,SocialActionProposal,resolve_and_commit
from relationship_memory_across_encounters_045 import RelationshipMemoryAcrossEncounters045
from selective_contextual_recall_046 import SelectiveContextualRecall046,SelectiveRecallError046
from test_character_knowledge import make_world


def setup_recall():
    runtime,_=make_world()
    actions=(
        ("banquet-toast",RecipientResponse.DECLINE,"Host politely declined the toast; formal etiquette."),
        ("banquet-seating",RecipientResponse.ACCEPT,"Host welcomed the seating arrangement; table placement."),
        ("private-business",RecipientResponse.ACCEPT,"Host discussed a business introduction; commercial opportunity."),
    )
    outcomes=[]
    for action_id,response,_ in actions:
        proposal=SocialActionProposal(action_id,"player","npc-host",SocialActionKind.TOAST,
            "A social gesture.",True)
        outcomes.append(resolve_and_commit(runtime,proposal,response,
            expected_world_version=runtime.version,authority_verified=True))
    policies=tuple(ActionObservationPolicy(event_id,("player","npc-host"))
        for outcome in outcomes for event_id in outcome.committed_event_ids)
    aftermath=SocialActionAftermathLedger(runtime,policies)
    guest_observations=[]
    for (action_id,_,interpretation),outcome in zip(actions,outcomes):
        obs=aftermath.observe(observer_id="player",event_id=outcome.committed_event_ids[1],
            observation_id=f"{action_id}-guest-memory",interpretation=interpretation,
            confidence=.8,uncertainty_label="context incomplete")
        guest_observations.append(obs)
        aftermath.observe(observer_id="npc-host",event_id=outcome.committed_event_ids[0],
            observation_id=f"{action_id}-host-memory",interpretation="Guest's gesture noted.",
            confidence=.85,uncertainty_label="limited view")
    memory=RelationshipMemoryAcrossEncounters045(runtime,aftermath)
    for i,obs in enumerate(guest_observations):
        memory.assess_encounter(actor_id="player",counterpart_id="npc-host",
            revision_id=f"guest-relation-{i}",observation_id=obs.observation_id,
            trust_delta=.01,confidence=.7,uncertainty_label="relationship estimate",
            interpretation=("Trust adjusted after toast." if i==0 else
                            "Familiarity adjusted after table placement." if i==1 else
                            "Trust adjusted after business introduction."))
    return runtime,aftermath,memory,guest_observations


class SelectiveContextualRecall046Tests(unittest.TestCase):
    def test_recall_is_scoped_to_named_counterpart(self):
        runtime,aftermath,memory,obs=setup_recall()
        recall=SelectiveContextualRecall046(runtime,aftermath,memory)
        result=recall.recall(actor_id="player",counterpart_id="npc-host")
        self.assertTrue(result)
        self.assertTrue(all(x.counterpart_id=="npc-host" for x in result))

    def test_keyword_context_excludes_unrelated_encounters(self):
        runtime,aftermath,memory,obs=setup_recall()
        recall=SelectiveContextualRecall046(runtime,aftermath,memory)
        result=recall.recall(actor_id="player",counterpart_id="npc-host",
            context_keywords=("seating","table"))
        self.assertTrue(result)
        self.assertTrue(all("seating" in x.summary.lower() or
                            "table" in x.summary.lower() for x in result))

    def test_only_actors_own_observations_are_recalled(self):
        runtime,aftermath,memory,obs=setup_recall()
        recall=SelectiveContextualRecall046(runtime,aftermath,memory)
        result=recall.recall(actor_id="player",counterpart_id="npc-host")
        ids={x.source_id for x in result}
        self.assertNotIn("banquet-toast-host-memory",ids)

    def test_counterpart_cannot_retrieve_players_private_memory(self):
        runtime,aftermath,memory,obs=setup_recall()
        recall=SelectiveContextualRecall046(runtime,aftermath,memory)
        result=recall.recall(actor_id="npc-host",counterpart_id="player")
        self.assertTrue(all(x.actor_id=="npc-host" for x in result))
        self.assertNotIn("banquet-toast-guest-memory",{x.source_id for x in result})

    def test_recall_preserves_source_confidence_and_uncertainty(self):
        runtime,aftermath,memory,obs=setup_recall()
        recall=SelectiveContextualRecall046(runtime,aftermath,memory)
        result=recall.recall(actor_id="player",counterpart_id="npc-host",
            context_keywords=("etiquette",))
        item=next(x for x in result if x.source_id==obs[0].observation_id)
        self.assertEqual(item.confidence,.8)
        self.assertEqual(item.uncertainty_label,"context incomplete")
        self.assertEqual(item.action_id,"banquet-toast")

    def test_minimum_confidence_filter(self):
        runtime,aftermath,memory,obs=setup_recall()
        recall=SelectiveContextualRecall046(runtime,aftermath,memory)
        result=recall.recall(actor_id="player",counterpart_id="npc-host",min_confidence=.75)
        self.assertTrue(all(x.confidence>=.75 for x in result))

    def test_event_type_filter_is_enforced(self):
        runtime,aftermath,memory,obs=setup_recall()
        recall=SelectiveContextualRecall046(runtime,aftermath,memory)
        allowed={obs[0].event_type}
        result=recall.recall(actor_id="player",counterpart_id="npc-host",event_types=allowed)
        self.assertTrue(all(x.event_type in allowed or x.source_kind=="RELATIONSHIP_REVISION"
                            for x in result))

    def test_results_preserve_chronological_order(self):
        runtime,aftermath,memory,obs=setup_recall()
        recall=SelectiveContextualRecall046(runtime,aftermath,memory)
        result=recall.recall(actor_id="player",counterpart_id="npc-host")
        versions=[x.recorded_at_world_version for x in result]
        self.assertEqual(versions,sorted(versions))

    def test_max_items_keeps_latest_then_orders_them(self):
        runtime,aftermath,memory,obs=setup_recall()
        recall=SelectiveContextualRecall046(runtime,aftermath,memory)
        all_items=recall.recall(actor_id="player",counterpart_id="npc-host")
        limited=recall.recall(actor_id="player",counterpart_id="npc-host",max_items=2)
        self.assertEqual(len(limited),2)
        self.assertEqual({x.source_id for x in limited},
                         {x.source_id for x in all_items[-2:]})

    def test_relationship_revisions_are_actor_owned_and_source_linked(self):
        runtime,aftermath,memory,obs=setup_recall()
        recall=SelectiveContextualRecall046(runtime,aftermath,memory)
        result=recall.recall(actor_id="player",counterpart_id="npc-host")
        revisions=[x for x in result if x.source_kind=="RELATIONSHIP_REVISION"]
        self.assertEqual(len(revisions),3)
        self.assertTrue(all(x.basis_observation_id in {o.observation_id for o in obs}
                            for x in revisions))

    def test_invalid_actor_and_filters_are_rejected(self):
        runtime,aftermath,memory,obs=setup_recall()
        recall=SelectiveContextualRecall046(runtime,aftermath,memory)
        with self.assertRaisesRegex(SelectiveRecallError046,"MIN_CONFIDENCE_OUT_OF_RANGE"):
            recall.recall(actor_id="player",counterpart_id="npc-host",min_confidence=1.5)
        with self.assertRaisesRegex(SelectiveRecallError046,"MAX_ITEMS_INVALID"):
            recall.recall(actor_id="player",counterpart_id="npc-host",max_items=0)

    def test_recall_does_not_change_runtime_or_memory(self):
        runtime,aftermath,memory,obs=setup_recall()
        recall=SelectiveContextualRecall046(runtime,aftermath,memory)
        before=(runtime.version,tuple(runtime.events),runtime.state_hash,
                tuple(memory.own_history("player","npc-host")))
        recall.recall(actor_id="player",counterpart_id="npc-host",
            context_keywords=("business","introduction"))
        after=(runtime.version,tuple(runtime.events),runtime.state_hash,
               tuple(memory.own_history("player","npc-host")))
        self.assertEqual(before,after)


if __name__=="__main__": unittest.main()
