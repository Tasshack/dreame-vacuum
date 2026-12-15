"""Support for Dreame Vacuum Binary Sensors."""

from __future__ import annotations

from dataclasses import dataclass

from homeassistant.components.binary_sensor import (
    ENTITY_ID_FORMAT,
    BinarySensorEntity,
    BinarySensorEntityDescription,
    BinarySensorDeviceClass,
)
from homeassistant.config_entries import ConfigEntry

from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity import EntityCategory
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DOMAIN

from .coordinator import DreameVacuumDataUpdateCoordinator
from .entity import DreameVacuumEntity, DreameVacuumEntityDescription, remove_entities
from .dreame import ATTR_TYPE, ATTR_CODE, ATTR_ITEMS, DreameVacuumProperty


PROBLEM_DEVICE_CLASS = getattr(BinarySensorDeviceClass, "PROBLEM", None)


@dataclass
class DreameVacuumBinarySensorEntityDescription(DreameVacuumEntityDescription, BinarySensorEntityDescription):
    """Describes Dreame Vacuum BinarySensor entity."""


BINARY_SENSORS: tuple[BinarySensorEntityDescription, ...] = (
    ## This entity is required for battery icon to be rendered correctly since vacuum entity attr_charging attribute has been deprecated
    DreameVacuumBinarySensorEntityDescription(
        key="charging_state",
        device_class=BinarySensorDeviceClass.BATTERY_CHARGING,
        icon_fn=lambda value, device: (
            "mdi:power-plug-battery"
            if device.status.charging
            else "mdi:power-plug-off" if not device.status.docked else "mdi:power-plug"
        ),
        value_fn=lambda value, entity: entity.device.status.charging,
    ),
    DreameVacuumBinarySensorEntityDescription(
        property_key=DreameVacuumProperty.ROLLER_COVER_STATUS,
        icon_fn=lambda value, device: "mdi:circle-off-outline" if bool(value) else "mdi:circle-outline",
        device_class=BinarySensorDeviceClass.DOOR,
        value_fn=lambda value, entity: not bool(value),
        exists_fn=lambda description, device: bool(device.capability.roller_cover),
    ),
    DreameVacuumBinarySensorEntityDescription(
        property_key=DreameVacuumProperty.MECHANICAL_FOOT_STATUS,
        icon_fn=lambda value, device: (
            "mdi:arrow-up-bold-circle-outline" if value else "mdi:arrow-down-bold-circle-outline"
        ),
        device_class=BinarySensorDeviceClass.OPENING,
        value_fn=lambda value, entity: value == 1,
        exists_fn=lambda description, device: bool(device.capability.obstacle_crossing),
    ),
    DreameVacuumBinarySensorEntityDescription(
        key="lds_status",
        name="LDS Status",
        property_key=DreameVacuumProperty.LDS_STATE,
        icon_fn=lambda value, device: "mdi:upload-circle" if bool(value) else "mdi:download-circle",
        device_class=BinarySensorDeviceClass.OPENING,
        value_fn=lambda value, entity: bool(value),
        exists_fn=lambda description, device: bool(device.capability.auto_lds_lifting),
        available_fn=lambda device: True,
    ),
    DreameVacuumBinarySensorEntityDescription(
        key="problem",
        icon_fn=lambda value, device: "mdi:alert-circle-outline" if value else "mdi:check-circle-outline",
        device_class=PROBLEM_DEVICE_CLASS,
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=lambda value, entity: entity.device.status.problem,
        attrs_fn=lambda entity: {
            ATTR_TYPE: entity.device.status.problem_type,
            ATTR_CODE: entity.device.status.problem_code,
        },
    ),
    DreameVacuumBinarySensorEntityDescription(
        key="maintenance",
        icon_fn=lambda value, device: "mdi:wrench-clock" if value else "mdi:wrench-check",
        device_class=PROBLEM_DEVICE_CLASS,
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=lambda value, entity: bool(entity.coordinator.maintenance_items),
        attrs_fn=lambda entity: {ATTR_ITEMS: entity.coordinator.maintenance_items},
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up Dreame Vacuum Binary Sensor based on a config entry."""
    coordinator: DreameVacuumDataUpdateCoordinator = hass.data[DOMAIN][entry.entry_id]

    remove_entities(hass, entry, coordinator, "binary_sensor", BINARY_SENSORS)
    async_add_entities(
        DreameVacuumBinarySensorEntity(coordinator, description)
        for description in BINARY_SENSORS
        if description.exists_fn(description, coordinator.device)
    )


class DreameVacuumBinarySensorEntity(DreameVacuumEntity, BinarySensorEntity):
    """Defines a Dreame Vacuum Binary Sensor entity."""

    def __init__(
        self,
        coordinator: DreameVacuumDataUpdateCoordinator,
        description: DreameVacuumBinarySensorEntityDescription,
    ) -> None:
        """Initialize a Dreame Vacuum BinarySensor entity."""
        super().__init__(coordinator, description)
        self._generate_entity_id(ENTITY_ID_FORMAT)

    @property
    def is_on(self) -> bool | None:
        """Return value of binary sensor."""
        value = None
        if self.entity_description.property_key is not None:
            value = self.device.get_property(self.entity_description.property_key)
        if self.entity_description.value_fn is not None:
            return bool(self.entity_description.value_fn(value, self))
        return bool(value)
