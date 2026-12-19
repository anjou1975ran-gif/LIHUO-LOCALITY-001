# Repository Access Does Not Prove Runtime Deployment or Grant Execution Authority

Connections between an AI system and an external work environment are often simplified to “connected” or “not connected.” In reality, project context, repository read access, repository write access, local program execution, cross-project messaging, and a persistent Agent Runtime are different capability layers.

Being able to read public GitHub files means only that source content can be retrieved. It does not prove the ability to create branches, commit code, execute local programs, connect to another ChatGPT Project, manage persistent state, or run scheduled background work.

Likewise, being able to write to a repository does not grant authority to take external action. The ability to call a tool does not establish authorization to make payments, send email, control devices, transfer data, or perform irreversible operations.

## Six connection layers

1. **Project Context:** Can the system read the instructions and materials provided by the current work environment?
2. **Repository Read:** Can it read the actual repository and a specified version?
3. **Repository Write:** Can it create branches, commits, or pull requests within its authorized scope?
4. **Local Execution:** Can it run code in a real execution host and preserve the result?
5. **Cross-Project Messaging:** Can it automatically communicate with other independent projects or Agents?
6. **Persistent Runtime:** Can it preserve state, schedule work, recover after restart, and continue execution?

Each layer requires its own evidence. Successful reading does not prove successful writing; successful writing does not prove program execution; and program execution does not prove that a persistent Runtime exists.

## Permissions and execution require separate verification

For each connection or deployment, record the actually observed version, source files, available tools, permission scope, test results, and failure conditions. If a capability exists only in a design document, mark it as a candidate or unverified—not deployed.

External actions also require confirmation of the approver, target, scope, timing, and revocation method. The fact that an Agent can call an interface does not prove that it is authorized to use it.

**A connection is a set of capabilities that must be verified layer by layer. It is not completed merely by saying “integrated.”**

## Position and evidentiary boundary

This article summarizes LIHUO Locality 001's layered-connection principle. It does not claim that the repository already provides cross-project messaging, a persistent Agent Runtime, or host-level permission enforcement.

## Source materials

- `docs/LIHUO_ACTOR_BASE_CONNECTION_V0.1.md`
- `docs/TECHNICAL_BASELINE.md`
- `docs/SECURITY_BOUNDARY.md`

*This is a perspective on connection and permission governance, not proof of Runtime deployment.*
