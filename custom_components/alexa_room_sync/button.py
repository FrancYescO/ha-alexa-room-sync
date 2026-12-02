"""Button entities for Alexa Room Sync."""

from __future__ import annotations

import logging

from homeassistant.components.button import ButtonEntity, ButtonEntityDescription
from homeassistant.components.persistent_notification import async_create
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.helpers.translation import async_get_translations

from . import AlexaRoomSyncConfigEntry
from .api import AlexaApiError
from .const import DOMAIN, EVENT_SYNC_FINISHED
from .notifications import (
    format_cleanup_delete_notification,
    format_cleanup_preview_notification,
    format_preview_notification,
    format_sync_notification,
)

_LOGGER = logging.getLogger(__name__)

BUTTONS = (
    ButtonEntityDescription(
        key="verify_area",
        translation_key="verify_area",
        icon="mdi:clipboard-search-outline",
    ),
    ButtonEntityDescription(
        key="sync_area", translation_key="sync_area", icon="mdi:sync"
    ),
    ButtonEntityDescription(
        key="verify",
        translation_key="verify",
        icon="mdi:clipboard-search-outline",
    ),
    ButtonEntityDescription(
        key="sync",
        translation_key="sync",
        icon="mdi:sync",
    ),
    ButtonEntityDescription(
        key="cleanup",
        translation_key="cleanup",
        icon="mdi:broom",
    ),
    ButtonEntityDescription(
        key="delete_stale",
        translation_key="delete_stale",
        icon="mdi:delete-alert-outline",
    ),
)


async def async_setup_entry(
    hass,
    entry: AlexaRoomSyncConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up Alexa Room Sync buttons."""
    async_add_entities(
        AlexaRoomSyncButton(entry, description) for description in BUTTONS
    )


class AlexaRoomSyncButton(ButtonEntity):
    """Run verification or synchronization on demand."""

    _attr_has_entity_name = True

    def __init__(
        self,
        entry: AlexaRoomSyncConfigEntry,
        description: ButtonEntityDescription,
    ) -> None:
        self.entity_description = description
        self._entry = entry
        self._attr_unique_id = f"{entry.entry_id}_{description.key}"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)},
            name="Alexa Room Sync",
            manufacturer="Alexa Room Sync",
            model="Room synchronization service",
        )

    async def async_press(self) -> None:
        """Run the selected action and publish its result."""
        resources = await async_get_translations(
            self.hass, self.hass.config.language, "common", {DOMAIN}
        )

        def tr(message_key: str, *, fallback: str | None = None, **values) -> str:
            key = f"component.{DOMAIN}.common.notification_{message_key}"
            if fallback is not None and key not in resources:
                return fallback
            return resources[key].format(**values)

        try:
            key = self.entity_description.key
            area_id = None
            if key in ("verify_area", "sync_area"):
                area_id = self._entry.runtime_data.selected_area
                if not area_id:
                    raise ValueError(tr("select_area"))
            if key in ("verify", "verify_area"):
                result = (
                    await self._entry.runtime_data.async_plan(self.hass, area_id)
                ).as_dict()
                message = format_preview_notification(result, tr)
                title = tr("title_preview")
            elif key in ("sync", "sync_area"):
                result = await self._entry.runtime_data.async_apply(self.hass, area_id)
                self.hass.bus.async_fire(EVENT_SYNC_FINISHED, result)
                if result.get("mode") == "preview":
                    message = format_preview_notification(result, tr)
                    title = tr("title_preview_only")
                else:
                    message = format_sync_notification(result, tr)
                    title = tr("title_sync")
            elif self.entity_description.key == "cleanup":
                stale = await self._entry.runtime_data.async_prepare_stale_cleanup(
                    self.hass
                )
                message = format_cleanup_preview_notification(stale, tr)
                title = tr("title_stale")
            else:
                result = await self._entry.runtime_data.async_delete_prepared_stale_endpoints(
                    self.hass
                )
                message = format_cleanup_delete_notification(result, tr)
                title = tr("title_cleanup")
        except ValueError as err:
            _LOGGER.warning("Alexa Room Sync button action blocked: %s", err)
            async_create(
                self.hass,
                tr("action_blocked", error=err),
                title=f"Alexa Room Sync · {tr('title_blocked')}",
                notification_id=f"{DOMAIN}_{self.entity_description.key}",
            )
            return
        except AlexaApiError as err:
            _LOGGER.error("Alexa Room Sync button action failed: %s", err)
            async_create(
                self.hass,
                tr("action_failed", error=err),
                title=f"Alexa Room Sync · {tr('title_error')}",
                notification_id=f"{DOMAIN}_{self.entity_description.key}",
            )
            raise HomeAssistantError(str(err)) from err

        async_create(
            self.hass,
            message,
            title=f"Alexa Room Sync · {title}",
            notification_id=f"{DOMAIN}_{self.entity_description.key}",
        )
