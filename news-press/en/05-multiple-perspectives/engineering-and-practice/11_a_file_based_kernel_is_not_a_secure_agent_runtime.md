# A File-Based Kernel Prototype Is Not a Secure Agent Runtime or a Complete Company System

A software prototype can create directories, record company information, maintain department lists, build task indexes, and store work receipts. These functions can be useful. But packaging them as a “company kernel” does not establish that the system has complete business-operating capabilities, security controls, or an Agent Runtime.

The technical baseline for LIHUO Locality 001 explicitly positions its first version as a lightweight prototype built on standard files and JSON. It can initialize a local workspace, record a human owner, create empty department registers, record tasks and declarative work receipts, and validate some data structures and invariants.

By itself, however, it does not execute an LLM or Agent, automatically create ChatGPT Projects, route tasks across projects, verify identities, enforce permissions, encrypt files, manage secrets, or provide a secure sandbox.

## Prototype capabilities and product capabilities must be separated

When evaluating this kind of system, record separately:

- **Implemented:** the function exists in code.
- **Tested:** an actual test was executed and produced a result.
- **Accepted:** the result met predefined acceptance criteria.
- **Not implemented:** the function does not yet exist.
- **Unverified:** the design may be feasible, but no execution evidence is available.
- **Blocked:** testing cannot proceed because the host, permissions, or environment are insufficient.

For example, an Acceptance Matrix entry marked IMPLEMENTED / TEST REQUIRED must not be treated as accepted. A green CI result proves only that the configured code and unit tests passed in that CI run under the specified Python version. It does not prove host integration, permission enforcement, cross-project routing, or a complete product.

## A security boundary is not established by a statement in a document

If a file-based prototype lacks authentication, authorization enforcement, encryption at rest, secure secret management, network isolation, tamper-resistant logs, and independent execution verification, it should not handle real customer secrets or directly execute high-risk external actions.

Local JSON files can be modified by other processes with file-system permissions. An event log written by an application in an append-oriented manner is not automatically a tamper-proof audit record.

**A prototype may record a permission boundary without actually enforcing that boundary.**

## Position and evidentiary boundary

This article summarizes product-maturity and security-boundary considerations for a file-based company kernel. It does not claim that any particular prototype has passed security certification or become a complete commercial product. Actual status must be determined from current code, tests, host capabilities, and acceptance evidence.

## Source materials

- `docs/TECHNICAL_BASELINE.md`
- `docs/SECURITY_BOUNDARY.md`
- `docs/ACCEPTANCE_MATRIX.md`
- `docs/CI.md`

*This is an engineering-maturity and security-boundary perspective, not a security certification.*
