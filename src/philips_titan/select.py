"""Channel select for the preferred channel list of a Philips TV."""

from typing import override

from homeassistant.components.select import SelectEntity
from homeassistant.core import HomeAssistant, callback
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .coordinator import PhilipsTVConfigEntry, PhilipsTVDataUpdateCoordinator
from .entity import PhilipsJsEntity


async def async_setup_entry(
    hass: HomeAssistant,
    config_entry: PhilipsTVConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up the configuration entry."""
    coordinator = config_entry.runtime_data
    async_add_entities([PhilipsTVChannelSelect(coordinator)])


class PhilipsTVChannelSelect(PhilipsJsEntity, SelectEntity):
    """Select a channel of the preferred channel list (e.g. favsat)."""

    _attr_translation_key = "channel"

    def __init__(self, coordinator: PhilipsTVDataUpdateCoordinator) -> None:
        """Initialize entity."""
        super().__init__(coordinator)
        self._tv = coordinator.api
        self._ccids: dict[str, str] = {}
        self._attr_unique_id = f"{coordinator.unique_id}_channel"
        self._update_from_coordinator()

    def _update_from_coordinator(self) -> None:
        """Build the options from the preferred list and find the current one."""
        self._ccids = {}
        for channel in self._tv.list_channels(self._tv.preferred_list_id):
            name = (channel.get("name") or f"Channel {channel['ccid']}").strip()
            self._ccids.setdefault(name, str(channel["ccid"]))
        self._attr_options = list(self._ccids)

        current = None
        if self._tv.channel_active and (ccid := self._tv.channel_id):
            current = next((n for n, c in self._ccids.items() if c == ccid), None)
            if current is None:
                # Same channel tuned via another list (e.g. allsat duplicate)
                name = ((self._tv.channels or {}).get(ccid) or {}).get("name") or ""
                if name.strip() in self._ccids:
                    current = name.strip()
        self._attr_current_option = current

    @property
    @override
    def available(self) -> bool:
        """Return true if the TV is on and the list has channels."""
        return super().available and bool(self._tv.on) and bool(self._ccids)

    @override
    async def async_select_option(self, option: str) -> None:
        """Switch to the selected channel within the preferred list."""
        if not (ccid := self._ccids.get(option)):
            raise HomeAssistantError(f"Unknown channel {option}")
        if not await self._tv.setChannel(ccid, self._tv.preferred_list_id):
            raise HomeAssistantError(f"TV did not accept channel {option}")
        self._attr_current_option = option
        self.async_write_ha_state()
        await self.coordinator.async_request_refresh()

    @callback
    @override
    def _handle_coordinator_update(self) -> None:
        """Handle updated data from the coordinator."""
        self._update_from_coordinator()
        super()._handle_coordinator_update()
