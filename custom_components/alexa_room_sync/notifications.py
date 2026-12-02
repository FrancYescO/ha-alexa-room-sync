"""Human-readable persistent notification summaries."""

from __future__ import annotations

from collections.abc import Callable
from functools import partial
from typing import Any

Translation = Callable[..., str]


def format_preview_notification(result: dict[str, Any], tr: Translation) -> str:
    """Format a synchronization preview for Home Assistant."""
    change_count = int(result.get("change_count", 0))
    lines = [
        (
            tr("in_sync")
            if change_count == 0
            else tr("changes_found", count=change_count)
        )
    ]
    if change_count == 0 and (
        result.get("ambiguous")
        or any(a.get("held") for a in result.get("group_actions", []))
    ):
        lines = [tr("no_applicable_changes")]
    sections = (
        (
            tr("group_management"),
            [
                a
                for a in result.get("group_actions", [])
                if a.get("held")
                or a.get("rename")
                or a["kind"] in ("delete", "release", "blocked")
            ],
            partial(_group_action, tr=tr),
        ),
        (
            tr("missing_cloud_devices"),
            [
                f"{name} (`{entity_id}`)"
                for entity_id, name in result.get("missing_in_alexa", {}).items()
            ],
            str,
        ),
        (tr("groups_to_create"), result.get("groups_to_create", []), _name),
        (tr("additions"), result.get("additions", []), partial(_operation, tr=tr)),
        (
            tr("pending_additions"),
            result.get("pending_additions", []),
            partial(_operation, tr=tr),
        ),
        (tr("removals"), result.get("removals", []), partial(_operation, tr=tr)),
        (
            tr("room_name_mismatches"),
            result.get("room_name_mismatches", []),
            partial(_room_mismatch, tr=tr),
        ),
        (
            tr("device_room_issues"),
            result.get("alexa_device_room_issues", []),
            partial(_alexa_device_room_issue, tr=tr),
        ),
        (
            tr("device_room_inventory"),
            result.get("alexa_device_room_inventory", []),
            partial(_alexa_device_room_inventory, tr=tr),
        ),
        (
            tr("ambiguous_mappings"),
            result.get("ambiguous", []),
            partial(_ambiguous, tr=tr),
        ),
        (
            tr("unmatched_endpoints"),
            result.get("unmatched_alexa", []),
            partial(_unmatched_alexa, tr=tr),
        ),
    )
    for title, items, formatter in sections:
        if not items:
            continue
        lines.extend(
            (
                f"\n**{title} ({len(items)})**",
                *[f"- {formatter(item)}" for item in items],
            )
        )
    return "\n".join(lines)


def format_sync_notification(result: dict[str, Any], tr: Translation) -> str:
    """Format a completed synchronization for Home Assistant."""
    count = int(result.get("applied_change_count", 0))
    groups = result.get("created_groups", [])
    operations = result.get("completed", [])
    lines = [tr("sync_completed", count=count)]
    if groups:
        lines.extend(
            (f"\n**{tr('created_rooms')}**", *[f"- {_name(item)}" for item in groups])
        )
    if operations:
        lines.extend(
            (
                f"\n**{tr('completed_operations')}**",
                *[f"- {_operation(item, tr)}" for item in operations],
            )
        )
    return "\n".join(lines)


def format_cleanup_preview_notification(
    items: list[dict[str, Any]], tr: Translation
) -> str:
    """Format the guarded stale-endpoint cleanup preview."""
    if not items:
        return tr("no_stale_endpoints")
    lines = [tr("stale_endpoints_found", count=len(items))]
    lines.extend(f"- {_stale_endpoint(item, tr)}" for item in items)
    return "\n".join(lines)


def format_cleanup_delete_notification(result: dict[str, Any], tr: Translation) -> str:
    """Format a completed guarded stale-endpoint deletion."""
    items = result.get("deleted", [])
    count = int(result.get("deleted_count", 0))
    lines = [tr("cleanup_completed", count=count)]
    lines.extend(f"- {_stale_endpoint(item, tr)}" for item in items)
    return "\n".join(lines)


def _stale_endpoint(item: dict[str, Any], tr: Translation) -> str:
    return tr(
        "stale_endpoint",
        name=item.get("endpoint_name") or tr("unnamed_endpoint"),
        source=item.get("entity_id") or tr("unknown_source"),
    )


def _name(item: Any) -> str:
    if isinstance(item, str):
        return item
    if isinstance(item, dict):
        return str(item.get("name") or item.get("endpoint_name") or item)
    return str(item)


def _operation(item: Any, tr: Translation) -> str:
    if not isinstance(item, dict):
        return str(item)
    endpoint = item.get("endpoint_name", "Endpoint")
    group = item.get("group_name", tr("unknown_room"))
    operation = item.get("operation", "")
    labels = {
        "CREATE": tr("group_created"),
        "RENAME": tr("group_renamed"),
        "DELETE": tr("group_deleted"),
        "RELEASE": tr("group_released"),
    }
    if operation in labels:
        return f"{labels[operation]}: {group}"
    return f"{endpoint} → {group}"


def _ambiguous(item: Any, tr: Translation) -> str:
    if not isinstance(item, dict):
        return str(item)
    name = item.get("endpoint_name") or item.get("entity_id") or "Mapping"
    reason = item.get("reason")
    detail = tr(f"reason_{reason}", fallback=reason) if reason else tr("unknown_reason")
    return f"{name}: {detail}"


def _unmatched_alexa(item: Any, tr: Translation) -> str:
    """Describe an Alexa-side endpoint that has no safe HA match."""
    if not isinstance(item, dict):
        return f"Alexa: {item}"

    name = item.get("name") or tr("unnamed_endpoint")
    details = [tr("alexa_origin")]
    if item.get("category"):
        details.append(tr("endpoint_category", value=item["category"]))
    if item.get("model"):
        details.append(tr("endpoint_model", value=item["model"]))
    if item.get("manufacturer"):
        details.append(tr("endpoint_manufacturer", value=item["manufacturer"]))
    if item.get("source_provider"):
        details.append(tr("endpoint_provider", value=item["source_provider"]))

    source = item.get("source_entity_id")
    source_kind = item.get("source_kind")
    if source_kind == "ha_entity_id" and source:
        details.append(tr("unmatched_source_entity", value=source))
    elif source:
        details.append(tr("alexa_source", value=source))
    else:
        details.append(tr("source_not_exposed"))

    if item.get("endpoint_id"):
        details.append(tr("alexa_endpoint_id", value=item["endpoint_id"]))

    reason = item.get("reason")
    if reason == "source_entity_not_in_managed_ha_area_and_no_exact_name_match":
        details.append(tr("source_entity_unavailable"))
    else:
        details.append(tr("no_exact_match"))
    return f"**Alexa · {name}** — " + " · ".join(details)


def _room_mismatch(item: Any, tr: Translation) -> str:
    """Describe an Alexa group whose name differs from HA."""
    if not isinstance(item, dict):
        return str(item)
    name = item.get("alexa_group_name") or tr("unnamed_group")
    suggested = item.get("suggested_ha_area")
    members = int(item.get("member_count", 0))
    if suggested:
        return tr("room_suggestion", name=name, area=suggested, members=members)
    return tr("room_without_match", name=name, members=members)


def _alexa_device_room_issue(item: Any, tr: Translation) -> str:
    """Describe an Echo/Alexa device in a mismatched room."""
    if not isinstance(item, dict):
        return str(item)
    return tr(
        "room_issue",
        name=item.get("endpoint_name") or tr("alexa_device"),
        current=item.get("current_alexa_group") or tr("unknown_room"),
        expected=item.get("expected_ha_area") or tr("unknown_area"),
    )


def _alexa_device_room_inventory(item: Any, tr: Translation) -> str:
    """Describe the room assignment of one Amazon/Alexa device."""
    if not isinstance(item, dict):
        return str(item)
    rooms = ", ".join(item.get("alexa_room_groups", [])) or tr("no_rooms")
    expected = item.get("expected_ha_area") or tr("no_ha_match")
    status = item.get("status")
    return tr(
        "room_inventory",
        name=item.get("endpoint_name") or tr("alexa_device"),
        rooms=rooms,
        expected=expected,
        status=tr(f"status_{status}", fallback=status) if status else tr("unknown"),
    )


def _group_action(item: dict[str, Any], tr: Translation) -> str:
    labels = {
        "delete": tr("group_deletion"),
        "release": tr("group_release"),
        "blocked": tr("group_blocked"),
    }
    label = (
        tr("group_rename")
        if item.get("rename")
        else labels.get(item["kind"], tr("group_update"))
    )
    reason = item.get("reason")
    suffix = f" — {tr(f'reason_{reason}', fallback=reason)}" if reason else ""
    return f"{label}: {item['name']}{suffix}"
