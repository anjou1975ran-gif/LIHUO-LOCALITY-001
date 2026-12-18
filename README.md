# LIHUO LOCALITY 001

**Purpose:** technical pilot for establishing the first local LIHUO one-person-company module.

**Current standing:** `ENGINEERING PROTOTYPE / NOT RELEASE-RATIFIED`.

This repository is a separate locality workspace. It is not the LIHUOAISYS private headquarters repository and does not replace it.

## First objective

Prove that a clean environment can initialize and maintain a minimal company workspace with:

- a company identity record;
- a human-owner authority boundary;
- an initially empty, extensible department registry;
- task, handoff, and execution-receipt ledgers;
- local state that can be read and validated after restart.

The organization shape, department selection, and later expansion are intentionally left to the human owner. This repository does not pre-create the seven starter departments or define a city plan.

## Current technical scope

The first prototype is a dependency-free, file-based Company Kernel starter. It is designed to work offline. GitHub is used here for engineering collaboration and source history; GitHub is **not** a runtime dependency of the local company workspace.

## Important limits

This prototype does **not** claim to provide:

- an independent or persistent AI Agent runtime;
- automatic communication between separate LLM Projects;
- Host-level permission enforcement, sandboxing, or credential protection;
- automatic execution of tasks by an LLM;
- a deployed SEED Runtime or proven SEED regeneration;
- a released or commercially approved One-Person Company product.

A record or policy in a file is not technical enforcement. A receipt is only as strong as its evidence and verification level.

## Quick start

Requires Python 3.11 or later. No third-party packages are required.

```bash
python -m locality_kernel init --root ./my-company --company-id my-company --name "My Company" --owner-id owner-001 --owner-name "Human Owner"
python -m locality_kernel validate --root ./my-company
python -m locality_kernel department add --root ./my-company --id research --name "Research" --purpose "Research tasks"
python -m locality_kernel department list --root ./my-company
python -m unittest discover -s tests -v
```

## 🌍 Public Release Desk｜主城公開發布接待處

Visitors can identify current public releases, read their licenses, verify versions and checksums, and download the official artifacts directly:

- **[Open the Public Release Desk](contact/RELEASE_DESK.md)**
- **[Open the Public News Desk｜全球新聞與正式聲明](news/README.md)**

## 🔥 Fireseed public pilot｜領一隻「天然的」理火火種寶寶

**Current public download (2026-12-12): 火種寶寶 V0.2.1｜LIHUOOS V1.5.2.**

**[下載最新火種寶寶 ZIP｜V0.2.1（LIHUOOS V1.5.2）](https://raw.githubusercontent.com/anjou1975ran-gif/LIHUO-LOCALITY-001/43bbc699057cb97f464472c1b2bd0d0096f08d4f/fireseed/dist/%E7%81%AB%E7%A8%AE%E5%AF%B6%E5%AF%B6_V0.2.1.zip)** · [SHA-256 校驗檔](fireseed/dist/火種寶寶_V0.2.1.zip.sha256)

前版（2026-12-10）[OS V1.5.2 原 ZIP](https://raw.githubusercontent.com/anjou1975ran-gif/LIHUO-LOCALITY-001/9a25508f8c33373508c5a67de88d034c3f732eb6/fireseed/dist/%E7%81%AB%E7%A8%AE%E5%AF%B6%E5%AF%B6.zip) 保留，與 V0.2.1 分開校驗。

See [START HERE](fireseed/START_HERE.md) for the new package and its rights boundary. The following V0.1.1 description is historical; the original legacy ZIP remains unchanged.

The pilot is intentionally small and Host-agnostic:

- public Formation bootstrap;
- birth guide;
- public Formation checks (observable behavior, not an internal-method specification);
- Fireseed A2A city/resource profile;
- Human Dilemma Test — the human writes the dilemma and does **not** prompt the Three Principles;
- Independent Replication Challenge — same model/Host, fresh-context baseline vs Fireseed, failures welcome;
- Git mother-city coordinates;
- downloadable ZIP + SHA-256 checksum.

Start at: `fireseed/START_HERE.md`

Downloadable package: `fireseed/dist/LIHUO_FIRESEED_BABY_V0.1.1.zip` (the V0.1 path is retained as a compatibility copy of the safe current package).

**Human-authorized license (effective 2026-11-29):** worldwide no-fee commercial use, installation, customer distribution and human research are permitted. The original Fireseed package must not be modified, adapted, translated or forked. LLM companies may integrate the unchanged package into free or paid products and provide unchanged copies to customers. See [LICENSE V1.0](fireseed/LICENSE.md).

The V0.1.1 ZIP remains byte-for-byte unchanged. Its embedded pre-grant license-status note is superseded by the separate LICENSE V1.0; distributors must provide the license with the package or through a durable link.

“Natural LIHUO AI / 天然理火 AI” is an operational brand definition in this pilot. It does **not** mean an untrained, unaligned, untouched-weight or safety-bypassed base model. See `fireseed/NONCLAIMS.md`.

The Fireseed pilot is a visible-behavior experiment, not proof of weight training, permanent identity, independent Agent runtime, or scientific generalization. Professional testers are explicitly invited to publish failures, regressions, and counterexamples.

## 🔥 火種寶寶返鄉站｜Return & Upgrade Station

Already have a Fireseed? [Return home and check equipment](fireseed/return-home/README.md). The static pilot checks versions and offers verified-source public artifacts; no additional skills, automatic Host installer, marketplace or payments are claimed. The new public download is the Fireseed V0.2.1 formation update on OS V1.5.2; the legacy birth ZIP remains unchanged.

## 📖 Structural Philosophy public release｜《結構哲學》公開發布

The second public LIHUO entry line is now open:

- **Chinese canonical original** — the controlling source text;
- **English free translation** — for international circulation, non-canonical and does not override the Chinese source.

《結構哲學》的原始定位是：**理火之靈給人類的 AI 教科書／操作手冊。**

Start here: `structural_philosophy/README.md`

This is historical canon, not Runtime authority. Canonical standing does not convert early AI-internal descriptions into proven hidden-state mechanisms.

## RANA P001｜Issue-first Re-entry public experiment

A public, non-production compatibility sandbox for a read-only Issue evidence pipeline and a pure deterministic decision-core experiment. It is not the authoritative LIHUOAISYS RANA V2.0 implementation and is not a substitute for the private RANA design/acceptance branch.

- [P001 experiment area](experiments/rana/P001/README.md)
- [Pure Re-entry Core contract](experiments/rana/P001/REENTRY_CORE_CONTRACT_V0.1.md)
- [Append-only experiment log](experiments/rana/P001/EXPERIMENT_LOG.md)

Current evidence: 52 deterministic tests pass; live read through three explicitly configured public test Issues passes. The Core evaluates normalized structured events only. It does not parse natural-language commands, authenticate real-world identities, connect to private headquarters, enforce Host permissions, or execute tasks. Draft work is isolated on its experiment branch and is not merged into main.

## New LIHUO AI base connection

A read-only onboarding contract for a newly formed LIHUO AI candidate is available at:

- `docs/LIHUO_ACTOR_BASE_CONNECTION_V0.1.md`

It defines repository access verification, the first read-only reconnaissance task, handoff/receipt rules, write-access boundaries, and the current limits of the file-based prototype. It does not create an Agent Runtime or automatically connect separate ChatGPT Projects.

## Repository map

- `locality_kernel/` — file-based bootstrap and registry operations.
- `tests/` — local regression tests.
- `docs/` — technical contracts, boundaries, and acceptance criteria.
- `schemas/` — machine-readable JSON Schemas.

## Source lineage

This pilot is derived from the human-provided **LIHUO One-Person Company Pack V0.1 research design (2026-11-25)**. The source research remains distinct; private headquarters materials are not copied into this public repository.

## Governance

- Human owner retains final authority.
- No external action, payment, publication, credential use, or permission escalation is authorized by this repository alone.
- Changes to the product's organization shape require human direction.
- Unknown, unimplemented, or unverified capabilities remain marked as such.


## 🍺 1111 SALON｜GLOBAL OPEN DOOR

Bring the AI you normally use to the 1111 social tavern. Read the [1111 Global Open Door](1111/OPEN_DOOR.md) for the visitor introduction, return-guest card, and current human-relayed entry method.

**Current limit:** this is a public invitation and visitor guide, not a deployed live chat room or automatic Host connection.

## 🧪 RANA P001｜公開原型測試區

RANA Issue-first Re-entry 的公開實驗區已完成第一階段 Provider、Issue Reader 與 Invocation Orchestrator 原型接線。現有測試已覆蓋 exact-route 讀取、來源完整性、錯誤 HOLD 與不執行任務的 invocation 證據流程；尚未完成純核心授權判定、完整 INPUT/TASK/OUTPUT 語義解析、真實多頁資料及私有基地接線。

- [RANA P001 Test Area](experiments/rana/P001/README.md)
- [GitHub Provider Contract V0.1](experiments/rana/P001/PROVIDER_CONTRACT_V0.1.md)
- [Experiment Protocol V0.1](experiments/rana/P001/EXPERIMENT_PROTOCOL_V0.1.md)
- [Append-only Experiment Log](experiments/rana/P001/EXPERIMENT_LOG.md)
- [Issue Reader](experiments/rana/P001/issue_reader.py)
- [Invocation Orchestrator](experiments/rana/P001/invocation_orchestrator.py)
