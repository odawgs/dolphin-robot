"""Tests for vacuum action semantics."""

from __future__ import annotations

from types import SimpleNamespace

import pytest

from custom_components.mydolphin_plus.managers.coordinator import (
    MyDolphinPlusCoordinator,
)
from homeassistant.components.vacuum import VacuumActivity


@pytest.mark.asyncio
async def test_vacuum_pause_stops_active_robot():
    """Pause should send the power-off command when the robot is active."""
    calls = {"pause": 0}

    coordinator = MyDolphinPlusCoordinator.__new__(MyDolphinPlusCoordinator)
    coordinator._aws_client = SimpleNamespace(
        pause=lambda: calls.__setitem__("pause", calls["pause"] + 1)
    )

    await coordinator._vacuum_pause(None, VacuumActivity.CLEANING)

    assert calls["pause"] == 1


@pytest.mark.asyncio
async def test_vacuum_pause_ignores_docked_robot():
    """Pause should not send another power-off command while docked."""
    calls = {"pause": 0}

    coordinator = MyDolphinPlusCoordinator.__new__(MyDolphinPlusCoordinator)
    coordinator._aws_client = SimpleNamespace(
        pause=lambda: calls.__setitem__("pause", calls["pause"] + 1)
    )

    await coordinator._vacuum_pause(None, VacuumActivity.DOCKED)

    assert calls["pause"] == 0


@pytest.mark.asyncio
async def test_vacuum_stop_always_sends_power_off():
    """Stop must not trust a possibly stale docked state."""
    calls = {"pause": 0}

    coordinator = MyDolphinPlusCoordinator.__new__(MyDolphinPlusCoordinator)
    coordinator._aws_client = SimpleNamespace(
        pause=lambda: calls.__setitem__("pause", calls["pause"] + 1)
    )

    await coordinator._vacuum_stop(None, VacuumActivity.DOCKED)
    await coordinator._vacuum_stop(None, VacuumActivity.CLEANING)

    assert calls["pause"] == 2


@pytest.mark.asyncio
async def test_locate_skips_when_led_already_on():
    """Locate reads the LED's is_on flag, not a missing state key."""
    calls = {"led": 0}

    coordinator = MyDolphinPlusCoordinator.__new__(MyDolphinPlusCoordinator)
    coordinator._aws_client = SimpleNamespace(
        data={"led": {"ledEnable": True}},
        set_led_enabled=lambda _value: calls.__setitem__("led", calls["led"] + 1),
    )

    await coordinator._vacuum_locate(None)

    assert calls["led"] == 0


def test_ensure_cloud_connected_raises_when_link_down():
    """A command with the cloud link down fails visibly instead of vanishing."""
    from custom_components.mydolphin_plus.common.connectivity_status import (
        ConnectivityStatus,
    )
    from homeassistant.exceptions import HomeAssistantError

    coordinator = MyDolphinPlusCoordinator.__new__(MyDolphinPlusCoordinator)
    coordinator._aws_client = SimpleNamespace(status=ConnectivityStatus.DISCONNECTED)

    with pytest.raises(HomeAssistantError):
        coordinator.ensure_cloud_connected()

    coordinator._aws_client = SimpleNamespace(status=ConnectivityStatus.CONNECTED)

    coordinator.ensure_cloud_connected()
