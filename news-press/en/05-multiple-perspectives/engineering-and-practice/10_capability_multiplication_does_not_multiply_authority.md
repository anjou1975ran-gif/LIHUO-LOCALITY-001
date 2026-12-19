# Capability Multiplication Does Not Multiply Authority: Six System States Must Be Counted Separately

Whether an AI product can complete a task depends on more than its underlying model. Its practical capabilities are also affected by the host, tools, data, external services, device interfaces, authorization, execution systems, and verification mechanisms.

LIHUO proposes a “capability multiplication architecture” to combine capabilities from different sources and enable existing AI products to participate in more kinds of work. The architecture has an important governance principle: **capabilities may expand through integration, but authority does not automatically expand when capabilities increase.**

## Six concepts that must not be conflated

| Concept | Question |
|---|---|
| Capability | What can the system technically do? |
| Resource | Which models, data, tools, or devices can it use? |
| Access | Can the system connect to the resource or interface? |
| Authority | Has a person or institution explicitly authorized this work? |
| Execution | Was the action actually carried out, rather than merely requested? |
| Evidence | What inspectable record proves the execution result? |

A system may have a technical capability but lack the required resource. It may access a tool but lack authorization to execute. It may issue an execution request that never succeeds. It may complete an action without sufficient evidence to confirm the result.

These states cannot be inferred from one another.

## From candidate capability to usable capability

An integration layer may identify capabilities that a model or device could provide. But “possibly available” is not the same as “verified and usable.” At least three states should be distinguished:

- **Candidate capability:** inferred from a model, host, tool list, or device specification.
- **Verified capability:** confirmed under a specified version, environment, and test condition.
- **Executable action:** capability and resources are present, and appropriate authorization, risk controls, and any required human approval are also in place.

Each capability should record its source, version, interface, test conditions, failure state, and scope. If the host is updated, tool access is revoked, or a device goes offline, a previously usable state may no longer apply.

## The authorization gate must remain independent

Even if an AI can call a tool, that does not mean it has authority to send external email, make payments, modify data, control equipment, or perform irreversible actions.

Authorization gates should be defined by action type, target, scope, timing, and risk. High-risk or irreversible operations also require explicit human approval and a stop mechanism that can be exercised.

This does not reduce AI capability. It prevents “can do” from being mistaken for “may do.”

## Execution receipts: from a request to inspectable evidence

A complete execution process should record separately:

1. whether a task was proposed;
2. whether the system accepted the request;
3. whether authorization checks passed;
4. whether the tool or device actually executed;
5. whether execution succeeded; and
6. whether an inspectable result or receipt was obtained.

For example, asking a robot to move does not mean its motors moved. A successful response from a tool does not necessarily prove that the physical result met the request. Physical devices still require an independent safety stack, sensor feedback, stop conditions, and verification.

## An architecture proposal, not a completed deployment

LIHUO's capability-multiplication paper proposes a staged path from text-Formation comparisons and host capability inventories to external adapters, simulated devices, and controlled physical pilots. This is an engineering research proposal. It does not mean cross-LLM, cross-host, or robotics deployment has been completed, nor does it mean Fireseed V0.1.1 itself contains a robot controller or an independent Agent Runtime.

**Combining capabilities can expand the range of work in which AI participates. Only separate authorization, actual execution, and inspectable evidence can make those capabilities responsibly actionable.**

## Position and evidentiary boundary

This article summarizes LIHUO's capability-multiplication architecture and its governance principles. The distinction among capability, resource, access, authority, execution, and evidence is an analytical framework for engineering and testing—not empirical proof of completed cross-platform deployment. Any physical action must be independently designed, authorized, and verified by the integrating party.

## Source materials

- `contact/technology-partnership/07_CAPABILITY_MULTIPLICATION_ARCHITECTURE_zh-TW.md`
- `contact/technology-partnership/04_ROBOTICS_INTEGRATION_zh-TW.md`
- `contact/technology-partnership/05_TESTING_GUIDE_zh-TW.md`

*This article is a time-independent summary of an architecture proposal. It does not state that any external integration or robotics deployment has been completed.*
