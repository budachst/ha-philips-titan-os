"""Diagnostic sensors for the Philips TV (Titan OS) integration."""

from typing import override

from homeassistant.components.sensor import SensorEntity
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.loader import async_get_integration

from .const import DOMAIN
from .coordinator import PhilipsTVConfigEntry, PhilipsTVDataUpdateCoordinator
from .entity import PhilipsJsEntity


async def async_setup_entry(
    hass: HomeAssistant,
    config_entry: PhilipsTVConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up the configuration entry."""
    integration = await async_get_integration(hass, DOMAIN)
    version = str(integration.version) if integration.version else None
    async_add_entities(
        [PhilipsTVIntegrationVersionSensor(config_entry.runtime_data, version)]
    )


class PhilipsTVIntegrationVersionSensor(PhilipsJsEntity, SensorEntity):
    """Version of this integration, read from manifest.json."""

    _attr_translation_key = "integration_version"
    _attr_entity_category = EntityCategory.DIAGNOSTIC

    def __init__(
        self, coordinator: PhilipsTVDataUpdateCoordinator, version: str | None
    ) -> None:
        """Initialize entity."""
        super().__init__(coordinator)
        self._attr_unique_id = f"{coordinator.unique_id}_integration_version"
        self._attr_native_value = version

    @property
    @override
    def available(self) -> bool:
        """The version is known even when the TV is off."""
        return True
