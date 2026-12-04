"""Base entity for Aximote."""

from __future__ import annotations

from collections.abc import Iterable
from typing import Any

from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN, ELECTRIC_ONLY_KEYS, FUEL_ONLY_KEYS
from .coordinator import AximoteDataUpdateCoordinator


def _text(value: Any) -> str | None:
    if value is None:
        return None
    text = str(value).strip()
    return text or None


def vehicle_title(vehicle: dict[str, Any] | None, vehicle_id: str) -> str:
    """Name as the Aximote app shows it (catalog name unless the owner typed one)."""
    if vehicle:
        for key in ("title", "name"):
            text = _text(vehicle.get(key))
            if text:
                return text
    return f"Vehicle {vehicle_id[:8]}"


def vehicle_make_name(vehicle: dict[str, Any] | None) -> str | None:
    """Brand name, e.g. "Cupra"; falls back to the head-unit code, e.g. "CU"."""
    if not vehicle:
        return None
    return _text(vehicle.get("makeName")) or _text(vehicle.get("make"))


def vehicle_model_name(vehicle: dict[str, Any] | None) -> str | None:
    """Model name, e.g. "Born"; falls back to the head-unit code, e.g. "CU310"."""
    if not vehicle:
        return None
    return _text(vehicle.get("modelName")) or _text(vehicle.get("model"))


def powertrain(vehicle: dict[str, Any] | None) -> tuple[bool, bool] | None:
    """(has fuel tank, has traction battery) from fuelType; None when unknown."""
    if not vehicle:
        return None
    types = vehicle.get("fuelType")
    if not isinstance(types, list):
        return None
    names = [str(t).strip().lower() for t in types if t is not None and str(t).strip()]
    if not names:
        return None
    electric = any("electric" in name for name in names)
    fuel = any("electric" not in name for name in names)
    return fuel, electric


def applies_to(vehicle: dict[str, Any] | None, key: str) -> bool:
    """False for fuel entities on a battery-electric car and battery entities on a fuel-only car."""
    kind = powertrain(vehicle)
    if kind is None:
        return True
    fuel, electric = kind
    if key in FUEL_ONLY_KEYS:
        return fuel
    if key in ELECTRIC_ONLY_KEYS:
        return electric
    return True


def remove_entities(
    hass: HomeAssistant,
    platform: str,
    unique_ids: Iterable[str],
) -> None:
    """Drop registry entries an earlier version created for entities that do not apply."""
    registry = er.async_get(hass)
    for unique_id in unique_ids:
        entity_id = registry.async_get_entity_id(platform, DOMAIN, unique_id)
        if entity_id is not None:
            registry.async_remove(entity_id)


class AximoteEntity(CoordinatorEntity[AximoteDataUpdateCoordinator]):
    """Base for Aximote entities tied to one vehicle."""

    _attr_has_entity_name = True

    def __init__(
        self,
        coordinator: AximoteDataUpdateCoordinator,
        vehicle_id: str,
    ) -> None:
        super().__init__(coordinator)
        self.vehicle_id = vehicle_id
        vehicle = self._vehicle_dict()
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, vehicle_id)},
            name=vehicle_title(vehicle, vehicle_id),
            manufacturer=vehicle_make_name(vehicle) or "Aximote",
            model=vehicle_model_name(vehicle),
        )

    def _vehicle_dict(self) -> dict[str, Any] | None:
        for v in self.coordinator.data.vehicles:
            if str(v.get("id")) == self.vehicle_id:
                return v
        return None

    def _state_dict(self) -> dict[str, Any] | None:
        return self.coordinator.data.states.get(self.vehicle_id)
