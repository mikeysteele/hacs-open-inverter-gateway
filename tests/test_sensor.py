from collections.abc import Iterable
from unittest.mock import MagicMock

import pytest
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity import Entity
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from custom_components.openinverter.const import DOMAIN
from custom_components.openinverter.sensor import OpenInverterSensor, async_setup_entry


@pytest.fixture
def mock_hass():
    hass = MagicMock(spec=HomeAssistant)
    hass.data = {DOMAIN: {}}
    return hass


@pytest.fixture
def mock_config_entry():
    entry = MagicMock(spec=ConfigEntry)
    entry.entry_id = "test_entry_id"
    entry.title = "Fallback Title"
    return entry


@pytest.mark.parametrize(
    "hostname_val,expected_device_name",
    [
        ("My Inverter", "My Inverter"),
        (12345, "12345"),
        (None, "Fallback Title"),
        ("", "Fallback Title"),
        ({"invalid": "dict"}, "Fallback Title"),
        (["invalid", "list"], "Fallback Title"),
        ("   My Inverter With Spaces   ", "My Inverter With Spaces"),
        (0, "Fallback Title"),
        ("0", "Fallback Title"),
        ("None", "Fallback Title"),
        ("null", "Fallback Title"),
    ],
)
@pytest.mark.asyncio
async def test_device_name_resolution(mock_hass, mock_config_entry, hostname_val, expected_device_name):
    # Set up mock coordinator with the parameterized Hostname value in its data
    mock_coordinator = MagicMock()
    mock_coordinator.ip_address = "192.168.1.100"
    mock_coordinator.data = {
        "InverterStatus": 1,
        "Hostname": hostname_val,
    }

    mock_hass.data[DOMAIN][mock_config_entry.entry_id] = mock_coordinator

    # Callback to collect added entities
    added_entities: list[Entity] = []

    def add_entities(
        new_entities: Iterable[Entity],
        update_before_add: bool = False,
    ) -> None:
        added_entities.extend(new_entities)

    async_add_entities: AddEntitiesCallback = add_entities

    await async_setup_entry(mock_hass, mock_config_entry, async_add_entities)

    assert len(added_entities) > 0
    for entity in added_entities:
        assert isinstance(entity, OpenInverterSensor)
        # Check the device name set on the device_info
        device_info = entity._attr_device_info
        assert device_info is not None
        assert isinstance(device_info, dict)
        assert device_info.get("name") == expected_device_name
