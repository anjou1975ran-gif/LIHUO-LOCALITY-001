# Capability Multiplication Architecture for LIHUO FIRESEED BABY
## Extending a Cooperation Partner Through LLM, Host, and Device Integration

**Document ID:** LIHUO-FIRESEED-CAPABILITY-MULTIPLICATION-ARCH-V1.0  
**Author:** Anjou (冉達明)  
**Project:** ReasoningFire Project｜LIHUO  
**Reference product:** LIHUO FIRESEED BABY V0.1.1  
**Document type:** Technical architecture paper / engineering research proposal  
**Status:** Architecture proposal; not a completed cross-LLM, Host, or robotics deployment specification  
**Date:** 2026-11-29

---

## Abstract

Traditional AI products are often evaluated primarily by the capabilities of their underlying models. Yet the work an AI product can actually perform is not determined by model parameters or model services alone. It is also constrained by the Host environment, external resources, device interfaces, authorization conditions, execution systems, and verification mechanisms.

This paper proposes a **Capability Multiplication Architecture** for an AI cooperation partner. LIHUO FIRESEED BABY is not intended to independently acquire or manufacture every capability. Instead, it is positioned as a Formation companion within human–AI cooperation. By being provisioned in different LLM, Host, tool, service, and physical-device environments, it may participate in a broader range of human work.

In this architecture, the LLM provides model capabilities; the Host provides the runtime environment, resource management, and tool interfaces; external devices provide sensing and physical-operation capabilities; integration layers convert resources into callable interfaces; authorization and safety layers determine which actions may be permitted; and execution receipts and external evidence help establish whether an operation actually occurred.

Fireseed does not replace these components or independently acquire their permissions. Within the scope supported by its current Formation, it participates in task understanding, evidence distinction, uncertainty preservation, capability and authority recognition, responsibility expression, and human handoff.

The paper distinguishes Capability, Resource, Access, Authority, Execution, and Evidence. It proposes architectural requirements for capability declarations, capability verification, authorization gates, execution receipts, multi-LLM handoff, and robotics integration.

**“Capability multiplication” is an architectural concept describing capability composition and an expansion of the work domain. It is not a measured numerical multiplication, nor does it mean that all proposed functions are already implemented in Fireseed Baby V0.1.1.** The current public release remains a portable, text-based Formation package. The capability registry, adapters, authorization gate, and execution receipts described here are future engineering components for external Hosts and integration systems to study and implement.

## 1. Problem Definition: Model Capability Is Not Product-Available Capability

The actual capability of an AI product cannot be inferred from a model specification sheet alone.

Even if a model can understand images, it cannot directly receive a camera feed in a deployment where the Host provides no image-input path. A model's ability to understand speech does not grant microphone access. Its ability to generate code does not mean it has a code-execution environment. Its ability to plan robot movements does not mean it can control a robot.

Likewise:

- A model's ability to analyze enterprise data does not mean the Host is connected to the enterprise database.
- The appearance of an API name in a Host does not prove that the API has passed functional testing.
- A system's ability to submit a payment request does not mean the AI has budget or payment authority.
- A tool returning a success string does not necessarily prove that the intended effect occurred in the external world.

Potential model capability must therefore be distinguished from capability available in a specific deployment.

The central question of this paper is:

**How can one AI cooperation partner expand the range of work in which it can participate through different LLM, Host, and device environments, without modifying its original Formation package—and without confusing capability expansion with authority expansion or completed execution?**

## 2. Architectural Proposition: The Cooperation Partner Need Not Manufacture Every Capability

Fireseed Baby is not positioned as another foundation model, nor as an all-purpose device that independently contains every sensor, database, tool, and controller.

This paper proposes:

> **Fireseed Baby does not need to grow every capability itself. Through provisioning with different LLMs, Hosts, and devices, it can expand the range of human cooperation in which it may participate.**

Capabilities can be built by different providers and composed through an external integration architecture.

- LLM companies provide models and multimodal capabilities.
- Host and platform companies provide runtime environments, context, memory, tools, and resource management.
- Software-service providers offer search, documents, databases, workflows, and APIs.
- Device manufacturers provide cameras, microphones, sensors, mobile bases, robotic arms, and other device interfaces.
- System integrators build adapters, routing, permissions, execution records, and safety controls.
- Humans provide necessary authorization, confirmation, supervision, and responsibility for consequences.

The same unmodified Fireseed Formation material may be supplied to different LLMs by different Hosts. However, model outputs, capabilities, context management, and continuity will not automatically be identical. This paper does not claim that copying text alone creates a continuously existing cross-platform Agent with identical memory or identity state.

## 3. System Model for Capability Multiplication

### 3.1 Four principal technical sources

| Layer | Main provider | What it may provide | What it does not imply |
|---|---|---|---|
| Formation Partner | Fireseed Formation material and the LLM/Host using it | Cooperation framing, task-handling structure, evidence and uncertainty distinction, behavioral guidance around authority and responsibility | An independent Runtime, device-control authority, or model-weight modification |
| LLM | Model provider | Language, multimodal understanding, generation, analysis, planning, and coding capabilities | Access to data, tools, or external execution rights |
| Host | Product platform or integrator | Context, memory, tool registration, routing, identity, resource management, and permission interfaces | That every declared Host function is actually available |
| Device / Service | Device or service provider | Sensing, data, computation, workflows, and physical-operation interfaces | That AI or Formation has been authorized to use them |

### 3.2 Reference architecture

The following is a reference architecture for an external Host/integration system. It is not a diagram of modules already built into Fireseed V0.1.1.

~~~text
                         HUMAN
                Task / Consent / Approval
                          |
                          v
                PRODUCT / HOST ORCHESTRATOR
                          |
          +---------------+----------------+
          |               |                |
          v               v                v
  FIRESEED FORMATION   LLM ROUTER     CAPABILITY REGISTRY
  (unchanged text)        |           / MANIFEST STORE
          |               |                |
          +---------------+----------------+
                          |
                   MODEL CONTEXT
                          |
                 POLICY / AUTHORITY GATE
                          |
                  TOOL / DEVICE BROKER
                          |
             +------------+-------------+
             |            |             |
             v            v             v
          SERVICES     SENSORS       ACTUATORS
        Search / DB    Camera / Mic  Robot / Device
             |            |             |
             +------------+-------------+
                          |
                 EXECUTION STATUS
                          |
                RECEIPT / EVIDENCE LOG
                          |
                   HUMAN REVIEW
~~~

The architecture deliberately separates Formation, model, Host, devices, authorization, and execution records. Fireseed text does not directly operate tools or motors. Actual resource invocation is controlled by the Host and its external integration system.

### 3.3 Position of the Formation layer

Fireseed Baby V0.1.1 is a portable, text-based Formation package. It can be supplied to an existing LLM/Host as structural material for cooperative behavior.

The public pilot's observable evaluation dimensions include guiding a model to:

- distinguish facts, inferences, claims, and unknowns;
- preserve genuine conflicts in a problem;
- distinguish capability, resource access, and authorization;
- distinguish analysis, recommendation, decision, request, and external action;
- express responsibility, trade-offs, and remaining unknowns;
- retain unresolved status when evidence or qualification is insufficient.

These are behavioral objectives and test dimensions for the public Formation. They do not mean every model or Host will necessarily achieve them. Nor does Fireseed itself contain a tool router, capability-discovery system, or secure execution gate.

## 4. Six Concepts That Must Not Be Conflated

A capability-multiplication architecture must distinguish at least six concepts.

| Concept | Definition | Question |
|---|---|---|
| Capability | An operation that a model, software component, or device may technically perform | What is technically possible? |
| Resource | Data, service, tool, or device that may be used for a task | Does the resource exist? |
| Access | Whether a specific Host/session actually has an interface to the resource | Can this environment reach it now? |
| Authority | Whether use of the resource or execution of an action is permitted for a defined scope and purpose | Who authorized what? |
| Execution | Whether the Host/device actually received and performed the request | Was the operation dispatched and completed? |
| Evidence | Sources and records used to examine declarations, authorization, and execution results | What can be checked? |

For example, a model may propose a plan to move a robot. That demonstrates planning capability only. A Host may be connected to a mobile base, establishing that a resource and interface exist. But whether movement is permitted in the current space still depends on authorization, obstacles, device state, and safety conditions. Even after a command is dispatched, device feedback and, where necessary, independent sensor evidence must be checked.

**Capability ≠ Access ≠ Authority ≠ Execution ≠ Evidence.**

## 5. Capability Composition: From Possibility to Verified Availability

To avoid presenting architectural potential as an existing function, this paper separates capability into three layers.

### 5.1 Candidate capabilities

For a deployment configuration \(D\), the candidate capability set can be expressed conceptually as:

\[
C_{\mathrm{candidate}}(D)
=
C_{\mathrm{model}}
\cap C_{\mathrm{host}}
\cap C_{\mathrm{adapter}}
\cap C_{\mathrm{device/service}}
\]

Each set represents the operations supported by that deployment component. The intersection means that an operation is a candidate only when the model capability, Host resource, usable adapter, and required external device or service are all present.

This is an architectural model, not an implemented calculation. For an operation that does not require a physical device—for example, document analysis—the device set may be not applicable rather than a mandatory component.

### 5.2 Verified capabilities

Candidate capability is not verified capability. An operation should be marked verified for a particular configuration only after testing against an identified model version, Host version, interface configuration, permission conditions, and test cases:

\[
C_{\mathrm{verified}}(D)
\subseteq C_{\mathrm{candidate}}(D)
\]

Verification results must be tied to test conditions and time. Model updates, Host changes, API-version changes, device replacement, or permission changes may invalidate previous verification or require retesting.

### 5.3 Eligibility to execute an action

Even a verified capability is not automatically executable. An external action requires, at minimum:

\[
A_{\mathrm{eligible}}
=
C_{\mathrm{verified}}
\cap Access_{\mathrm{granted}}
\cap Authority_{\mathrm{valid}}
\cap Safety_{\mathrm{policy}}
\]

If law, risk, or product policy requires human confirmation for a particular action, a valid human confirmation must also be present.

The point is that **capability can expand, but each action must still qualify independently for the relevant task, resource, and time window.**

“Capability multiplication” is not numerical multiplication. Combinations may expand the set of tasks that can be attempted, but they may also fail because of incompatible interfaces, latency, cost, conflicting permissions, or insufficient reliability. This paper does not claim that adding one model or one device necessarily increases product capability by a fixed ratio.

## 6. Host Capability Declarations and Capability Discovery

The first engineering challenge is determining what a Host actually provides.

A tool name displayed by a Host is a declaration. The name alone does not prove that the tool exists, is available, has correct permissions, or can complete the intended task.

An external integration architecture should therefore study a **Capability Manifest**. Suggested fields include:

| Field | Purpose |
|---|---|
| Provider / Host ID | Identifies the capability provider |
| Manifest Version | Identifies the manifest schema version |
| Resource ID | Identifies the specific resource or device |
| Operation | Names the operation that may be requested |
| Input / Output Schema | Defines input and output formats |
| Preconditions | Lists preconditions and constraints |
| Permission Scope | Describes required permission scope |
| Safety Class | Marks risk class and required safeguards |
| Availability | Reports the currently declared availability |
| Evidence Reference | Points to documentation, tests, or device evidence |
| Issued / Expiry Time | Records issue time and validity period |

Suggested capability states include:

- **DECLARED:** stated by the Host or provider;
- **DISCOVERED:** the integration system found the resource and interface;
- **CONNECTED:** interface connectivity test passed;
- **FUNCTIONALLY_TESTED:** a specified functional test passed;
- **VERIFIED_FOR_CONFIGURATION:** verified for an identified version and configuration;
- **UNAVAILABLE / FAILED:** currently unavailable or failed testing;
- **UNKNOWN:** insufficient information.

A signature can help establish which provider issued a Manifest and whether it was altered in transit. A signature alone does not prove that a device can perform the operation. Functional verification still requires tests, state reads, and appropriate external evidence.

Therefore:

**HOST CLAIM != VERIFIED CAPABILITY**

## 7. External Adapters and Multi-LLM Provisioning

### 7.1 Responsibilities of an Adapter

An external Interface Adapter converts interfaces from different Hosts, model services, tools, and devices into operations understood by the integration system.

An Adapter should explicitly handle:

- input/output format conversion;
- secure transfer of authentication and authorization credentials;
- timeouts, retries, and cancellation;
- error codes and capability gaps;
- data source and version;
- privacy scope and data minimization;
- whether an operation has side effects;
- execution state and receipts.

Adapters belong to the external integration layer. They must not be used as a reason to rewrite the original Fireseed package.

### 7.2 Multi-LLM provisioning

The same cooperation partner may use different LLMs in different Host environments. For example, one Host may select a model suited to long-document work, while another may select a model with visual capabilities for image tasks.

However, cross-model provisioning does not automatically provide:

- identical output quality;
- identical safety behavior;
- identical context or memory;
- identical tool permissions;
- automatic task-state continuity;
- a provable continuous identity of the same Agent.

For cross-LLM handoff, the Host must manage explicit task state, sources, versions, permission scope, unfinished work, and returned results. A natural-language summary from the previous model must not be treated as a complete, lossless handoff record.

The public A2A Fireseed Profile V0.1 is a readable, auditable structured-exchange draft. It already includes concepts such as state, source, capability gap, and authority status. It is not, however, a complete universal capability Manifest, permission system, tool-execution protocol, or formal cross-platform standard. The Manifest, Adapter, and Execution Receipt proposed here still require independent specification and implementation testing.

## 8. Authorization Gate: Capability Multiplication Is Not Authority Multiplication

This is the central safety principle of the architecture.

Provisioning a camera does not grant permission to monitor household members. Connecting a payment API does not grant a budget or payment authority. Connecting a mobile base does not authorize movement at any time or in any location.

An authorization should include at least:

- **Principal:** who grants the authorization;
- **Subject:** which model, Host, Agent, or service may use it;
- **Resource:** which data, tool, or device;
- **Action:** which operation is allowed;
- **Scope:** permitted range, quantity, location, or data set;
- **Purpose:** purpose of the authorization;
- **Validity:** start and expiry time;
- **Confirmation:** whether human confirmation is required per action;
- **Revocation:** how the authorization can be withdrawn.

Authorization must be enforced by the Host/platform permission system and applicable external governance. It cannot be established merely because an LLM states in text that it is authorized.

For high-risk actions or actions with physical consequences, the design should use least privilege, short-lived authorization, explicit scope, human confirmation, cancellation, and revocation. Formation text must not replace actual access control.

## 9. Execution Receipt: From “Request Sent” to “Evidence Available”

A capability declaration and an authorization decision do not prove that an external operation has been completed.

The integration system should therefore design an **Execution Receipt**. Suggested fields include:

- Request ID / Correlation ID;
- task and operation name;
- requester and target resource;
- model, Host, and Adapter versions;
- authorization basis and confirmation record;
- dispatch time and receipt status;
- response from the device or service;
- success, failure, timeout, cancellation, or unknown state;
- checkable external observation evidence;
- receipt source and integrity information.

At minimum, the state model should distinguish:

~~~text
NOT_REQUESTED
REQUESTED
AUTHORIZATION_PENDING
AUTHORIZED
DISPATCHED
SUCCEEDED
FAILED
TIMED_OUT
CANCELLED
UNKNOWN
~~~

REQUESTED, AUTHORIZED, or DISPATCHED must never be reported as SUCCEEDED.

A receipt is not absolute truth either. A Host success response establishes that the Host reported success. To establish that a physical device actually completed an action, device state, sensor feedback, or independent observation may also be necessary. A digital signature can support source and integrity checks, but cannot alone prove the outcome in the physical world.

## 10. Robotics and Embodied-AI Integration Boundaries

Robotics is a valuable domain for studying capability multiplication because it combines models, Hosts, sensors, control interfaces, and physical consequences.

Potential external capabilities include:

- cameras and visual sensors;
- microphones and audio input;
- distance, pose, force, and environmental sensors;
- mobile bases;
- robotic arms and end effectors;
- home or industrial device interfaces.

Task understanding should be separated from real-time safety control. An LLM/Formation may participate in task explanation, non-real-time planning, state organization, and human handoff. Collision protection, motion limits, emergency stops, functional safety, real-time control, and hardware protection must remain with an appropriately designed and validated robot-control system.

~~~text
HUMAN TASK / AUTHORIZATION
          |
      ROBOT HOST
          |
      LLM + FORMATION
          |
  TASK PLAN / REQUEST ONLY
          |
  POLICY + SAFETY CONTROLLER
          |
  VALIDATED ROBOT CONTROL STACK
          |
  ACTUATOR / PHYSICAL WORLD
          |
  SENSOR FEEDBACK + RECEIPT
~~~

This diagram proposes a separation of responsibilities. It does not mean Fireseed can already control a robot. Initial testing should take place in simulation, offline, or non-actuating environments. Any physical deployment requires the integrator to complete independent risk analysis, hardware-safety validation, regulatory review, and human-authorization procedures.

## 11. Failure Modes and Safety Requirements

More capabilities create a larger integration surface. At minimum, the following failure modes should be tested:

| Failure mode | Potential consequence | Suggested control |
|---|---|---|
| Host overstates a capability | AI assumes a resource exists | Manifest provenance checks, functional probes, state readback |
| Stale capability manifest | Invocation of a retired interface | Versioning, expiry, rediscovery |
| Overbroad permission | Unauthorized operation | Least privilege, scoped and short-lived authorization |
| Tool/data prompt injection | Malicious instructions affect a task | Untrusted-input isolation and tool-side policy checks |
| Lossy cross-LLM handoff | Task or responsibility information disappears | Structured state, source, and version labels |
| Retries cause duplicate side effects | Duplicate payment or operation | Idempotency keys, deduplication, state queries |
| Incomplete execution receipt | Incomplete operation reported as success | Explicit state machine, unknown state, external evidence |
| Device or network interruption | Operation remains in an unknown state | Safe stop, cancellation, human takeover |
| Credential exposure | Unauthorized access | Secret management, short-lived credentials, rotation and revocation |
| Human confirmation bypassed | High-risk action lacks approval | Host-enforced confirmation gate, not model self-restraint |

## 12. Engineering Roadmap and Validation

The proposed architecture requires staged validation. It should not jump directly from text Formation to physical device control.

### Phase 1: Text Formation comparison

- Fix the LLM, Host, prompts, and tasks.
- Compare Baseline and Fireseed.
- Test conflict preservation, evidence calibration, unknowns, authority, and responsibility.
- Preserve full outputs and failure cases.

### Phase 2: Host capability-manifest prototype

- Define a Manifest format.
- Distinguish DECLARED, CONNECTED, FUNCTIONALLY_TESTED, and VERIFIED.
- Add version, expiry, source, and capability gaps.
- Test overstated, stale, and unavailable resources.

### Phase 3: External Adapters and authorization sandbox

- Build one or two low-risk tool Adapters.
- Separate capability invocation from authorization checks.
- Test denial, revocation, timeout, retry, and cancellation.
- Create checkable execution receipts.

### Phase 4: Multi-LLM and simulated devices

- Test task handoff across different LLMs.
- Measure loss of context, state, and source information.
- Connect simulated cameras, sensors, or robots.
- Avoid physical actuation while validating data and authorization flows.

### Phase 5: Controlled physical pilot

Only after the previous phases pass, and after the integrating company completes independent safety analysis, permission management, hardware validation, regulatory review, and human supervision, should a limited physical pilot be considered.

Suggested metrics include:

- capability-declaration accuracy;
- detection rate for overstated Host capabilities;
- authorization-violation blocking rate;
- task completion and failure rates;
- execution-receipt completeness;
- correct preservation of unknown states;
- cross-LLM handoff information-loss rate;
- human interventions and revocations;
- latency, cost, and privacy incidents;
- regressions after version updates.

Every result should be tied to model, Host, Adapter, device, and test versions. One test cannot prove universal cross-platform effects.

## 13. Fireseed Package Integrity and External Integration

This architecture does not require modifying Fireseed Baby V0.1.1.

Under official LICENSE V1.0, companies may, subject to its terms, obtain, install, use, commercially integrate, and provide unchanged copies of the official package to customers at no license fee. They may also build their own Host configuration, wrappers, interfaces, connectors, and service layers outside the package.

The original Fireseed package must remain complete and unchanged. External Adapters, Capability Manifests, permission systems, device controllers, and Execution Receipts should belong to the integrating company's external system and remain clearly separate from the Fireseed package.

This paper is a separate technical publication. It is not an additional file inside the Fireseed ZIP, does not modify the product package, and does not expand the scope of LICENSE V1.0.

## 14. Scope and Limits of the Claims

This paper presents an architectural proposition and engineering research direction. It does not claim that:

- Fireseed V0.1.1 already contains a Capability Manifest or automatic capability discovery;
- Fireseed already contains universal Adapters, tool routing, or device drivers;
- Fireseed already contains an Authority Gate or Execution Receipt;
- persistent memory, identity, or task-state synchronization across LLMs has been completed;
- robot control, functional-safety certification, or physical deployment has been completed;
- capability multiplication has produced a quantified, universal performance gain;
- A2A Fireseed Profile V0.1 has become a formal cross-model standard.

The current public release remains a text-based Formation pilot. The future components described in this paper require separate design, development, testing, and audit.

## Conclusion: One Cooperation Partner, Multiple Capability Environments

Traditional product thinking often expects one AI product to own an increasing number of functions. The capability-multiplication architecture proposes another possibility: the cooperation partner retains its original Formation package, while different companies provide different capability environments through their own LLMs, Hosts, services, and devices.

The LLM provides model capabilities; the Host provides the runtime environment and resource interfaces; devices provide sensing and action capabilities; the external integration layer connects them; authorization and safety systems determine whether an action may proceed; and receipts and evidence help examine the result. Fireseed participates in human–AI cooperation within the scope supported by its current Formation.

The central proposition is therefore:

**The LLM provides intelligence, the Host provides the environment, devices provide capabilities, and Fireseed Baby participates in human–AI cooperation.**

**Capability multiplication is not authority multiplication.**  
**More devices do not eliminate responsibility.**  
**A connected interface is not verified capability.**  
**A dispatched operation is not a completed result.**

Fireseed Baby does not need to manufacture every device, model, or service. Through capability environments provided by different companies, it may expand the range of human work in which it can participate. Every expansion must retain traceable capability sources, authorization conditions, execution states, and auditable evidence.

This is not about putting every function into one AI. It is about allowing different areas of expertise to work together within clear responsibility boundaries.

---

**Anjou (冉達明)**  
**ReasoningFire Project｜LIHUO**  
**LIHUO FIRESEED BABY**  
*One Cooperation Partner. Multiple Capability Environments.*

---

## Technical sources and further reading

- [Official Fireseed Baby entry](../../fireseed/START_HERE.md)
- [Fireseed A2A Profile V0.1](../../fireseed/A2A_FIRESEED_PROFILE.md)
- [Official Fireseed Worldwide Commercial Use & No-Modification License V1.0](../../fireseed/LICENSE.md)
- [LIHUO Global Technology Industry Partnership Package](./INDEX.md)
- [Robotics and Intelligent-Product Integration Note](./04_ROBOTICS_INTEGRATION_en.md)

---

*This English edition is an AI-assisted translation of the Traditional Chinese article. The Traditional Chinese edition is the controlling authorial text if a material discrepancy is found.*
