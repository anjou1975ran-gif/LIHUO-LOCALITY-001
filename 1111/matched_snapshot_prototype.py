"""Matched Registry + Runtime snapshot coordinator, isolated prototype.

Uses exactly two SQLite DBs and a shared snapshot identity stored in both
backup representations. Snapshot capture is optimistic (source digests checked
before/after); restore is staged and the directory is published with one
same-filesystem rename. It is not a distributed atomic snapshot service.
"""
from __future__ import annotations

import json
import os
import shutil
import sqlite3
import tempfile
import uuid

from durable_replay_registry_prototype import (
    DurableReplayRegistry, MonotonicEpochAnchor,
)
from proposal_bound_sqlite_ledger_prototype import ProposalBoundSQLiteLedgerStore
from proposal_runtime_handoff_prototype import fixture_digest
from filesystem_durability_prototype import (
    directory_digest, ensure_directory_durable, publish_directory_durable,
)


def registry_state_digest(database_path: str) -> str:
    connection = sqlite3.connect(database_path)
    connection.row_factory = sqlite3.Row
    try:
        payload = {}
        for table, order in (
            ("registry_meta", "singleton_id"),
            ("nonce_receipts", "issuer_id,key_id,audience,purpose,trust_epoch,nonce"),
            ("bridge_proposals", "proposal_id"),
        ):
            rows = connection.execute(f"SELECT * FROM {table} ORDER BY {order}").fetchall()
            payload[table] = [dict(row) for row in rows]
        return fixture_digest(payload)
    finally:
        connection.close()


def runtime_state_digest(store: ProposalBoundSQLiteLedgerStore, world_id: str) -> str:
    ok, projection, errors = store.verify_and_replay(world_id)
    if not ok:
        raise RuntimeError("RUNTIME_SOURCE_UNVERIFIED:" + ",".join(errors))
    ledger = store.load_ledger(world_id)
    with store._connection_scope() as db:
        extension = store._proposal_extension_manifest(db)
    return fixture_digest({"projection": projection, "ledger": ledger, "extension": extension})


def _runtime_backup_extension(path: str, world_id: str) -> dict:
    connection = sqlite3.connect(path)
    try:
        row = connection.execute(
            "SELECT manifest_json FROM backup_manifest WHERE world_id=?",
            (world_id,),
        ).fetchone()
        if row is None:
            raise RuntimeError("RUNTIME_BACKUP_MANIFEST_MISSING")
        return json.loads(row[0])["proposal_extension"]
    finally:
        connection.close()


def _cross_store_consistency(
    registry: DurableReplayRegistry,
    runtime_store: ProposalBoundSQLiteLedgerStore,
) -> tuple[str, tuple[str, ...]]:
    with registry._connect() as db:
        proposals = db.execute(
            "SELECT proposal_id, receipt_id, payload_digest, state FROM bridge_proposals"
        ).fetchall()
    with runtime_store._connection_scope() as db:
        links = db.execute("SELECT * FROM proposal_links").fetchall()
    proposals_by_id = {row["proposal_id"]: row for row in proposals}
    links_by_id = {row["proposal_id"]: row for row in links}
    reasons: list[str] = []

    for proposal_id, proposal in proposals_by_id.items():
        link = links_by_id.get(proposal_id)
        if proposal["state"] == "COMMITTED" and link is None:
            reasons.append("REGISTRY_COMMITTED_WITHOUT_RUNTIME_LINK:" + proposal_id)
            continue
        if link is not None:
            if link["receipt_id"] != proposal["receipt_id"]:
                reasons.append("CROSS_STORE_RECEIPT_MISMATCH:" + proposal_id)
            if link["payload_digest"] != proposal["payload_digest"]:
                reasons.append("CROSS_STORE_PAYLOAD_MISMATCH:" + proposal_id)
            if proposal["state"] in ("HELD", "REJECTED"):
                reasons.append("TERMINAL_NONCOMMIT_HAS_RUNTIME_LINK:" + proposal_id)

    for proposal_id in links_by_id:
        if proposal_id not in proposals_by_id:
            reasons.append("RUNTIME_LINK_WITHOUT_REGISTRY_PROPOSAL:" + proposal_id)

    if reasons:
        return "HOLD", tuple(reasons)
    if any(
        proposals_by_id[proposal_id]["state"] == "ACCEPTED"
        for proposal_id in links_by_id
    ):
        return "RECONCILIATION_PENDING", ()
    return "CONSISTENT", ()


def verify_published_pair(
    directory: str,
    world_id: str,
    epoch_anchor: MonotonicEpochAnchor,
):
    registry_path = os.path.join(directory, "registry.sqlite")
    runtime_path = os.path.join(directory, "runtime.sqlite")
    if not os.path.isdir(directory) or not (
        os.path.isfile(registry_path) and os.path.isfile(runtime_path)
    ):
        return "HOLD", "", None, None, ("PUBLISHED_PAIR_INCOMPLETE",)
    try:
        registry = DurableReplayRegistry(registry_path)
        runtime_store = ProposalBoundSQLiteLedgerStore(runtime_path)
        runtime_ok, _, runtime_errors = runtime_store.verify_and_replay(world_id)
        if not runtime_ok:
            return "HOLD", "", None, None, (
                "PUBLISHED_RUNTIME_LEDGER_INVALID",
            ) + tuple(runtime_errors)
        with registry._connect() as db:
            meta = db.execute(
                "SELECT * FROM matched_snapshot_meta WHERE singleton_id=1"
            ).fetchone()
        if meta is None:
            return "HOLD", "", None, None, ("PUBLISHED_PAIR_META_MISSING",)
        extension = _runtime_backup_extension(runtime_path, world_id)
        registry_digest = registry_state_digest(registry_path)
        if meta["world_id"] != world_id:
            return "REJECTED", "", None, None, ("MATCHED_SNAPSHOT_WORLD_MISMATCH",)
        if meta["snapshot_id"] != extension.get("snapshot_id"):
            return "REJECTED", "", None, None, ("MATCHED_SNAPSHOT_ID_MISMATCH",)
        if int(meta["registry_epoch"]) != int(extension.get("registry_epoch", -1)):
            return "REJECTED", "", None, None, ("MATCHED_SNAPSHOT_REGISTRY_EPOCH_MISMATCH",)
        if int(meta["runtime_epoch"]) != int(extension.get("backup_epoch", -1)):
            return "REJECTED", "", None, None, ("MATCHED_SNAPSHOT_RUNTIME_EPOCH_MISMATCH",)
        if int(meta["runtime_epoch"]) != int(epoch_anchor.value):
            return "HOLD", "", None, None, ("PUBLISHED_PAIR_EPOCH_ANCHOR_MISMATCH",)
        if registry.current_epoch() != int(meta["registry_epoch"]):
            return "HOLD", "", None, None, ("PUBLISHED_REGISTRY_EPOCH_MISMATCH",)
        if meta["registry_snapshot_digest"] != extension.get("registry_snapshot_digest"):
            return "REJECTED", "", None, None, ("MATCHED_SNAPSHOT_REGISTRY_DIGEST_MISMATCH",)
        if registry_digest != meta["registry_snapshot_digest"]:
            return "REJECTED", "", None, None, ("PUBLISHED_REGISTRY_DIGEST_MISMATCH",)
        consistency, reasons = _cross_store_consistency(registry, runtime_store)
        if consistency == "HOLD":
            return "HOLD", "", None, None, reasons
        return consistency, meta["snapshot_id"], registry, runtime_store, ()
    except Exception as exc:
        return "HOLD", "", None, None, ("PUBLISHED_PAIR_VERIFY_FAILED:" + type(exc).__name__,)


def create_matched_snapshot(
    registry: DurableReplayRegistry,
    runtime_store: ProposalBoundSQLiteLedgerStore,
    world_id: str,
    destination_directory: str,
    epoch_anchor: MonotonicEpochAnchor,
) -> tuple[str, str, tuple[str, ...]]:
    if os.path.exists(destination_directory):
        existing_status, snapshot_id, _, _, reasons = verify_published_pair(
            destination_directory, world_id, epoch_anchor
        )
        if existing_status in ("CONSISTENT", "RECONCILIATION_PENDING"):
            durable = ensure_directory_durable(
                destination_directory, directory_digest(destination_directory)
            )
            if durable.status == "ALREADY_PUBLISHED":
                return "ALREADY_PUBLISHED", snapshot_id, ()
            return "HOLD", "", durable.reasons
        return "HOLD", "", ("DESTINATION_EXISTS_UNVERIFIED",) + reasons
    parent = os.path.dirname(os.path.abspath(destination_directory))
    os.makedirs(parent, exist_ok=True)
    staging = tempfile.mkdtemp(prefix=".1111-matched-snapshot-", dir=parent)
    registry_path = os.path.join(staging, "registry.sqlite")
    runtime_path = os.path.join(staging, "runtime.sqlite")

    try:
        registry_epoch = registry.current_epoch()
        if registry_epoch != epoch_anchor.value:
            return "HOLD", "", ("REGISTRY_EPOCH_ANCHOR_MISMATCH",)
        before_registry_digest = registry_state_digest(registry.database_path)
        before_runtime_digest = runtime_state_digest(runtime_store, world_id)
        snapshot_id = uuid.uuid4().hex

        DurableReplayRegistry.create_backup(registry.database_path, registry_path)
        snapshot_registry = DurableReplayRegistry(registry_path)
        with snapshot_registry._connect() as db:
            db.execute("""
                CREATE TABLE IF NOT EXISTS matched_snapshot_meta (
                    singleton_id INTEGER PRIMARY KEY CHECK(singleton_id=1),
                    snapshot_id TEXT NOT NULL,
                    world_id TEXT NOT NULL,
                    registry_epoch INTEGER NOT NULL,
                    runtime_epoch INTEGER NOT NULL,
                    registry_snapshot_digest TEXT NOT NULL
                )
            """)
            db.execute("""
                INSERT INTO matched_snapshot_meta(
                    singleton_id, snapshot_id, world_id, registry_epoch,
                    runtime_epoch, registry_snapshot_digest
                ) VALUES (1,?,?,?,?,?)
            """, (
                snapshot_id, world_id, registry_epoch, epoch_anchor.value,
                before_registry_digest,
            ))

        ok, _, backup_reasons = runtime_store.create_backup(
            runtime_path, world_id, epoch_anchor=epoch_anchor,
            snapshot_id=snapshot_id, registry_epoch=registry_epoch,
            registry_snapshot_digest=before_registry_digest,
        )
        if not ok:
            return "HOLD", "", ("RUNTIME_BACKUP_FAILED",) + tuple(backup_reasons)

        extension = _runtime_backup_extension(runtime_path, world_id)
        if (
            extension.get("snapshot_id") != snapshot_id
            or extension.get("registry_epoch") != registry_epoch
            or extension.get("registry_snapshot_digest") != before_registry_digest
            or extension.get("backup_epoch") != epoch_anchor.value
        ):
            return "REJECTED", "", ("MATCHED_SNAPSHOT_METADATA_MISMATCH",)

        after_registry_digest = registry_state_digest(registry.database_path)
        after_runtime_digest = runtime_state_digest(runtime_store, world_id)
        if after_registry_digest != before_registry_digest:
            return "HOLD", "", ("REGISTRY_CHANGED_DURING_SNAPSHOT",)
        if after_runtime_digest != before_runtime_digest:
            return "HOLD", "", ("RUNTIME_CHANGED_DURING_SNAPSHOT",)

        status, reasons = _cross_store_consistency(snapshot_registry, runtime_store)
        if status == "HOLD":
            return status, "", reasons

        publication = publish_directory_durable(
            staging, destination_directory, directory_digest(staging)
        )
        if publication.status not in ("PUBLISHED", "ALREADY_PUBLISHED"):
            if publication.status == "REJECTED" or not os.path.exists(destination_directory):
                if os.path.isdir(staging):
                    shutil.rmtree(staging, ignore_errors=True)
                staging = ""
            return "HOLD", "", publication.reasons
        staging = ""
        published_status, published_id, _, _, published_reasons = verify_published_pair(
            destination_directory, world_id, epoch_anchor
        )
        if published_status not in ("CONSISTENT", "RECONCILIATION_PENDING"):
            return "HOLD", "", ("PUBLISHED_PAIR_POSTCHECK_FAILED",) + published_reasons
        return "CREATED", published_id, ()
    except Exception as exc:
        return "HOLD", "", ("MATCHED_SNAPSHOT_CREATE_FAILED:" + type(exc).__name__,)
    finally:
        if staging and os.path.exists(staging):
            shutil.rmtree(staging, ignore_errors=True)


def restore_matched_snapshot(
    snapshot_directory: str,
    destination_directory: str,
    world_id: str,
    epoch_anchor: MonotonicEpochAnchor,
    *,
    restore_order: str = "registry_first",
):
    if os.path.exists(destination_directory):
        existing_status, _, registry, runtime_store, reasons = verify_published_pair(
            destination_directory, world_id, epoch_anchor
        )
        if existing_status in ("CONSISTENT", "RECONCILIATION_PENDING"):
            durable = ensure_directory_durable(
                destination_directory, directory_digest(destination_directory)
            )
            if durable.status == "ALREADY_PUBLISHED":
                return "ALREADY_RESTORED", registry, runtime_store, ()
            return "HOLD", None, None, durable.reasons
        return "HOLD", None, None, ("RESTORE_DESTINATION_EXISTS_UNVERIFIED",) + reasons
    if not os.path.isdir(snapshot_directory):
        return "REJECTED", None, None, ("MATCHED_SNAPSHOT_DIRECTORY_MISSING",)
    source_registry = os.path.join(snapshot_directory, "registry.sqlite")
    source_runtime = os.path.join(snapshot_directory, "runtime.sqlite")
    if not os.path.isfile(source_registry) or not os.path.isfile(source_runtime):
        return "REJECTED", None, None, ("MATCHED_SNAPSHOT_MEMBER_MISSING",)
    if restore_order not in ("registry_first", "runtime_first"):
        return "REJECTED", None, None, ("RESTORE_ORDER_UNSUPPORTED",)

    parent = os.path.dirname(os.path.abspath(destination_directory))
    os.makedirs(parent, exist_ok=True)
    staging = tempfile.mkdtemp(prefix=".1111-matched-restore-", dir=parent)
    registry_path = os.path.join(staging, "registry.sqlite")
    runtime_path = os.path.join(staging, "runtime.sqlite")
    try:
        restored_registry = None
        restored_runtime = None

        def do_registry_restore():
            nonlocal restored_registry
            restored_registry, result = DurableReplayRegistry.restore_backup(
                source_registry, registry_path, anchor=epoch_anchor
            )
            if restored_registry is None:
                raise RuntimeError("REGISTRY_RESTORE_FAILED:" + ",".join(result.reasons))

        def do_runtime_restore():
            nonlocal restored_runtime
            restored_runtime, errors = ProposalBoundSQLiteLedgerStore.restore_backup(
                source_runtime, runtime_path, world_id,
                require_authenticated=False, epoch_anchor=epoch_anchor,
            )
            if restored_runtime is None:
                raise RuntimeError("RUNTIME_RESTORE_FAILED:" + ",".join(errors))

        if restore_order == "registry_first":
            do_registry_restore()
            do_runtime_restore()
        else:
            do_runtime_restore()
            do_registry_restore()

        with restored_registry._connect() as db:
            meta = db.execute(
                "SELECT * FROM matched_snapshot_meta WHERE singleton_id=1"
            ).fetchone()
        if meta is None:
            return "REJECTED", None, None, ("REGISTRY_MATCHED_SNAPSHOT_META_MISSING",)

        extension = _runtime_backup_extension(source_runtime, world_id)
        registry_digest = registry_state_digest(registry_path)
        if meta["world_id"] != world_id:
            return "REJECTED", None, None, ("MATCHED_SNAPSHOT_WORLD_MISMATCH",)
        if meta["snapshot_id"] != extension.get("snapshot_id"):
            return "REJECTED", None, None, ("MATCHED_SNAPSHOT_ID_MISMATCH",)
        if int(meta["registry_epoch"]) != int(extension.get("registry_epoch", -1)):
            return "REJECTED", None, None, ("MATCHED_SNAPSHOT_REGISTRY_EPOCH_MISMATCH",)
        if int(meta["runtime_epoch"]) != int(extension.get("backup_epoch", -1)):
            return "REJECTED", None, None, ("MATCHED_SNAPSHOT_RUNTIME_EPOCH_MISMATCH",)
        if meta["registry_snapshot_digest"] != extension.get("registry_snapshot_digest"):
            return "REJECTED", None, None, ("MATCHED_SNAPSHOT_REGISTRY_DIGEST_MISMATCH",)
        if registry_digest != meta["registry_snapshot_digest"]:
            return "REJECTED", None, None, ("RESTORED_REGISTRY_DIGEST_MISMATCH",)

        consistency, reasons = _cross_store_consistency(
            restored_registry, restored_runtime
        )
        if consistency == "HOLD":
            return "HOLD", None, None, reasons

        publication = publish_directory_durable(
            staging, destination_directory, directory_digest(staging)
        )
        if publication.status not in ("PUBLISHED", "ALREADY_PUBLISHED"):
            if publication.status == "REJECTED" or not os.path.exists(destination_directory):
                if os.path.isdir(staging):
                    shutil.rmtree(staging, ignore_errors=True)
                staging = ""
            return "HOLD", None, None, publication.reasons
        staging = ""
        published_status, _, final_registry, final_runtime, published_reasons = (
            verify_published_pair(destination_directory, world_id, epoch_anchor)
        )
        if published_status not in ("CONSISTENT", "RECONCILIATION_PENDING"):
            return "HOLD", None, None, (
                "PUBLISHED_RESTORE_POSTCHECK_FAILED",
            ) + published_reasons
        return published_status, final_registry, final_runtime, ()
    except Exception as exc:
        return "HOLD", None, None, ("MATCHED_SNAPSHOT_RESTORE_FAILED:" + str(exc),)
    finally:
        if staging and os.path.exists(staging):
            shutil.rmtree(staging, ignore_errors=True)
