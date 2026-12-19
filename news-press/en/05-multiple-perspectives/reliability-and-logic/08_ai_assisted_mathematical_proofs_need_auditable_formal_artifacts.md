# AI-Assisted Mathematical Proofs Require Auditable Formal Artifacts

AI can help mathematicians organize definitions, trace lemma dependencies, check derivation steps, search for counterexamples, and propose candidate proofs. But when a major mathematical result is described as an “AI-assisted proof,” the theorem's validity cannot be determined solely from model-generated derivations, a researcher's confidence, or media coverage.

The core requirement of a mathematical proof is that every inference can be traced to explicit definitions, axioms, established results, and valid rules of inference. If a study uses a formal proof system such as Lean, several questions must also be separated: did the formal artifact pass the kernel checks for the specified version; does the formalization accurately express the original mathematical proposition; and are the definitions, assumptions, and dependencies complete?

## Evidence that should be checked

- **Exact proposition:** Are the theorem, notation, definitions, and scope clear?
- **Assumption list:** Which axioms, conditions, established lemmas, and external results are used?
- **Complete proof materials:** Is a readable and reproducible full derivation available, rather than only a summary or partial excerpt?
- **Formal artifacts:** If a proof assistant is used, are the source code, version, dependencies, and reproducible checking procedure provided?
- **Semantic correspondence:** Does the formalized proposition actually correspond to the original mathematical problem, rather than proving a weaker or different proposition?
- **Independent review:** Can other researchers reproduce, inspect, and identify gaps?
- **Counterexamples and unresolved points:** Are counterexamples, incomplete lemmas, conditions, limitations, and disputes openly preserved?

Formal verification can make derivation checks more precise. It does not automatically decide whether the formal definitions faithfully correspond to the original problem, nor does it eliminate the need to review dependencies, assumptions, and mathematical interpretation.

## AI as an audit assistant, not the final judge

AI can help construct dependency graphs, organize long proofs, identify possible hidden premises, generate candidate counterexamples, or turn human questions into checkable steps. These tasks can broaden the scope of review. But AI confidence, fluency, or self-evaluation cannot replace mathematical evidence.

Likewise, an AI system's failure to find an error does not prove that no error exists. A formal system passing a local check does not mean that the entire original proposition has been correctly formalized and proved.

## Preserving HOLD is a responsible research state

When complete sources, exact definitions, assumptions, or independent verification are unavailable, the responsible choice is to preserve HOLD rather than announce success or failure prematurely because of media attention or model confidence. When new materials become available, update the review status while preserving earlier versions.

**AI participation does not lower the proof standard for mathematics. Its value is to make more checking work traceable, repeatable, and open to challenge.**

## Position and evidentiary boundary

This article summarizes audit principles for AI-assisted mathematical research. It does not rule on the truth of any particular mathematical proposition and does not treat media reports, model answers, or a single formal check as a complete proof.

## Source materials

- `news/LIHUO_FIRESEED_BABY_GLOBAL_CHALLENGE_20261201.md`
- `structural_philosophy/fireseed/REPLICATION_CHALLENGE.md`

*This is a mathematical-evidence audit perspective, not a mathematical proof or expert certification.*
