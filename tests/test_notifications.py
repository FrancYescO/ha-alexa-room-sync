"""Tests for notification summaries."""

import json
from pathlib import Path

import pytest

from custom_components.alexa_room_sync.notifications import (
    format_cleanup_delete_notification,
    format_cleanup_preview_notification,
    format_preview_notification,
    format_sync_notification,
)


def notification_translator(language):
    translation_file = (
        Path(__file__).parents[1]
        / "custom_components"
        / "alexa_room_sync"
        / "translations"
        / f"{language}.json"
    )
    resources = json.loads(translation_file.read_text())["common"]

    def translate(key, *, fallback=None, **values):
        key = f"notification_{key}"
        if fallback is not None and key not in resources:
            return fallback
        return resources[key].format(**values)

    return translate


@pytest.fixture
def italian():
    return notification_translator("it")


def test_preview_notification_lists_differences(italian) -> None:
    message = format_preview_notification(
        {
            "change_count": 2,
            "groups_to_create": ["Studio"],
            "pending_additions": [{"endpoint_name": "Lampada", "group_name": "Studio"}],
            "ambiguous": [{"entity_id": "light.tavolo", "reason": "duplicate"}],
        },
        italian,
    )
    assert "2 modifiche" in message
    assert "Studio" in message
    assert "Lampada → Studio" in message
    assert "light.tavolo: duplicate" in message


def test_preview_notification_reports_clean_state(italian) -> None:
    assert "già sincronizzata" in format_preview_notification(
        {"change_count": 0}, italian
    )


def test_sync_notification_lists_applied_changes(italian) -> None:
    message = format_sync_notification(
        {
            "applied_change_count": 2,
            "created_groups": ["Studio"],
            "completed": [{"endpoint_name": "Lampada", "group_name": "Studio"}],
        },
        italian,
    )
    assert "2 modifiche applicate" in message
    assert "Lampada → Studio" in message


def test_preview_notification_identifies_unmatched_as_alexa_side(italian) -> None:
    message = format_preview_notification(
        {
            "change_count": 0,
            "unmatched_alexa": [
                {
                    "endpoint_id": "endpoint-1",
                    "name": "Switch3",
                    "category": "SWITCH",
                    "model": "MatterHub",
                    "source_entity_id": "switch.presa_3",
                    "source_kind": "ha_entity_id",
                    "reason": "source_entity_not_in_managed_ha_area_and_no_exact_name_match",
                }
            ],
        },
        italian,
    )
    assert "presenti su Alexa" in message
    assert "Alexa · Switch3" in message
    assert "modello: MatterHub" in message
    assert "`switch.presa_3`" in message
    assert "senza stanza" in message


def test_held_retirement_does_not_claim_the_configuration_is_clean(italian):
    message = format_preview_notification(
        {
            "change_count": 0,
            "group_actions": [
                {
                    "kind": "delete",
                    "name": "Kitchen",
                    "held": True,
                    "reason": "removal_grace_period",
                }
            ],
        },
        italian,
    )
    assert "già sincronizzata" not in message
    assert "15 minuti" in message and "Kitchen" in message


def test_group_lifecycle_operations_have_human_readable_labels(italian):
    message = format_sync_notification(
        {
            "applied_change_count": 1,
            "completed": [
                {"operation": "RENAME", "group_name": "Dining", "endpoint_name": ""}
            ],
        },
        italian,
    )
    assert "Gruppo rinominato: Dining" in message


def test_english_notifications():
    english = notification_translator("en")
    preview = format_preview_notification(
        {
            "group_actions": [
                {
                    "kind": "delete",
                    "name": "Kitchen",
                    "held": True,
                    "reason": "removal_grace_period",
                }
            ],
            "alexa_device_room_inventory": [
                {"endpoint_name": "Bedroom Echo", "status": "wrong_or_multiple_room"}
            ],
        },
        english,
    )
    assert "No changes can be applied" in preview
    assert "waiting at least 15 minutes" in preview
    assert "Bedroom Echo" in preview and "wrong room or multiple rooms" in preview

    assert "Applied changes: **1**" in format_sync_notification(
        {"applied_change_count": 1}, english
    )
    endpoints = [{"endpoint_name": "Bedroom light", "entity_id": "light.bedroom"}]
    assert "HA source: `light.bedroom`" in format_cleanup_preview_notification(
        endpoints, english
    )
    assert "Stale endpoints deleted: **1**" in format_cleanup_delete_notification(
        {"deleted_count": 1, "deleted": endpoints}, english
    )
