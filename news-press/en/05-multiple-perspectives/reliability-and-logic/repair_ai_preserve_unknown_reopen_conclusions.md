# Repairing AI Requires Preserving Unknowns and Allowing Conclusions to Reopen

If a system is forced to give a definite answer when information is insufficient, a later review may come too late. The repair direction proposed in LIHUO's Eighth Global Declaration places judgment conditions inside the answer-forming process: preserve the unknown when evidence is insufficient; do not arbitrarily eliminate explanations that remain eligible; and reopen a conclusion when counterevidence appears.

This does not require AI to hesitate forever, nor does it treat refusal as the only measure of reliability. The aim is to complete work when sufficient grounds exist, and to state limitations clearly when the grounds are insufficient or the premises fail.

## Repair is more than checking the final answer

If an incorrect premise has already been reused throughout subsequent work, checking only the final answer may not reveal where the problem began. A more complete working method should preserve records of premises, evidence, unknowns, alternative explanations, and changes to conclusions along the way.

When new evidence appears, the system should be able to identify which premise, inference, and conclusion it affects. If the evidence no longer supports the original judgment, the system should be able to withdraw or suspend it rather than invent further reasons merely to preserve consistency.

## How can the effectiveness of repair be tested?

A public engineering pilot can provide an inspectable starting point, but effectiveness must be assessed through comparative testing. A reasonable A/B test should hold the model, host, task, and settings as constant as practicable, preserve complete inputs and outputs, and compare:

- Did unsupported claims decrease?
- Were incorrect premises less likely to persist into later turns?
- Did the system revise conclusions more effectively when new evidence appeared?
- Were unknowns and uncertainty preserved accurately?
- What happened to task completion, latency, and total cost?

If the system merely refuses more often or produces longer answers without improving task quality or accountability, that is not enough to establish successful repair. Tests should also record outcomes such as PARTIAL, FAIL, REGRESSION, and UNCERTAIN.

## Repair is not a promise of zero errors

Every engineering proposal should state its scope and failure conditions. Fireseed's public replication specification invites external testers to compare behavior before and after loading the package with the same model and host, while preserving negative results. This provides an inspectable method; it does not prove that every theoretical claim or every model has already been repaired.

**Reliable repair does not mean that AI will never make mistakes. It means that AI can identify unknowns, accept counterevidence, and revise its conclusions.**

## Position and evidentiary boundary

This article introduces LIHUO's proposed engineering direction for AI repair. It does not claim that all AI defects have been eliminated or that one successful test establishes a universal effect. Actual results must be verified separately for each model, host, task, and test condition.

## Source materials

- `news/declarations/DECLARATION_08.md`: the proposed method for repairing AI.
- `news/declarations/DECLARATION_07.md`: research claims about how errors form and stabilize.
- `structural_philosophy/fireseed/REPLICATION_CHALLENGE.md`: Fireseed's independent replication specification.
- `structural_philosophy/fireseed/LICENSE.md`: the license scope for Fireseed Baby V0.1.1.

*This article distinguishes the proposed repair direction, its test method, and the limits of the available evidence.*
