"""Tests for how the robot's reported state maps to Home Assistant states."""

from __future__ import annotations

from custom_components.mydolphin_plus.common.calculated_state import CalculatedState
from custom_components.mydolphin_plus.models.system_details import SystemDetails
from homeassistant.components.vacuum import VacuumActivity

START = 1_000_000.0


def _shadow(pws_state: str, robot_state: str, mode: str = "all") -> dict:
    return {
        "systemState": {"pwsState": pws_state, "robotState": robot_state},
        "cycleInfo": {"cleaningMode": {"mode": mode}},
    }


def test_power_supply_off_is_docked():
    details = SystemDetails()
    details.update(_shadow("off", "notConnected"), START)

    assert details.calculated_state == CalculatedState.OFF
    assert details.vacuum_state == VacuumActivity.DOCKED


def test_power_supply_on_waits_for_robot():
    """Supply on but robot silent is not yet cleaning."""
    details = SystemDetails()
    details.update(_shadow("on", "notConnected"), START)

    assert details.calculated_state == CalculatedState.WAITING
    assert details.vacuum_state == VacuumActivity.IDLE


def test_robot_silent_for_three_minutes_is_not_responding():
    details = SystemDetails()
    details.update(_shadow("on", "notConnected"), START)
    details.update(_shadow("on", "notConnected"), START + 179)

    assert details.calculated_state == CalculatedState.WAITING

    details.update(_shadow("on", "notConnected"), START + 180)

    assert details.calculated_state == CalculatedState.NOT_RESPONDING
    assert details.vacuum_state == VacuumActivity.ERROR


def test_robot_reporting_in_clears_the_wait():
    details = SystemDetails()
    details.update(_shadow("on", "notConnected"), START)
    details.update(_shadow("on", "init"), START + 30)

    assert details.calculated_state == CalculatedState.INIT
    assert details.vacuum_state == VacuumActivity.CLEANING

    details.update(_shadow("on", "scanning"), START + 120)

    assert details.calculated_state == CalculatedState.CLEANING
    assert details.vacuum_state == VacuumActivity.CLEANING


def test_wait_restarts_after_power_supply_goes_off():
    """A new start gets a fresh three minutes."""
    details = SystemDetails()
    details.update(_shadow("on", "notConnected"), START)
    details.update(_shadow("off", "notConnected"), START + 100)
    details.update(_shadow("on", "notConnected"), START + 200)

    assert details.calculated_state == CalculatedState.WAITING


def test_robot_dropping_out_mid_cycle_does_not_look_finished():
    details = SystemDetails()
    details.update(_shadow("on", "scanning"), START)
    details.update(_shadow("on", "notConnected"), START + 60)

    assert details.calculated_state == CalculatedState.WAITING
    assert details.vacuum_state == VacuumActivity.CLEANING

    details.update(_shadow("on", "notConnected"), START + 60 + 180)

    assert details.calculated_state == CalculatedState.NOT_RESPONDING
    assert details.vacuum_state == VacuumActivity.ERROR


def test_finished_robot_is_docked():
    details = SystemDetails()
    details.update(_shadow("on", "finished"), START)

    assert details.calculated_state == CalculatedState.OFF
    assert details.vacuum_state == VacuumActivity.DOCKED


def test_pickup_mode_is_returning():
    details = SystemDetails()
    details.update(_shadow("on", "scanning", "pickup"), START)

    assert details.vacuum_state == VacuumActivity.RETURNING
