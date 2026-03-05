from __future__ import annotations
from typing import Any

from homeassistant.const import CONF_NAME
from homeassistant.helpers.entity import DeviceInfo
from homeassistant.components.switch import SwitchEntity

from .qingping import Qingping
from .qingping.alarm import Alarm
from .entity import async_device_device_info_fn
from .qingping.configuration import Configuration
from .qingping.events import ALARMS_UPDATE, DEVICE_CONFIG_UPDATE

async def async_setup_entry(hass, config_entry, async_add_entities):
    instance: Qingping = config_entry.runtime_data
    added_slots: set[int] = set()

    async def on_alarms_updated(alarms: list[Alarm]):
        new_entities = []
        for alarm in alarms:
            if alarm.is_configured and alarm.slot not in added_slots:
                added_slots.add(alarm.slot)
                new_entities.append(QingpingAlarmSlotSwitch(instance, config_entry, alarm.slot))
        if new_entities:
            async_add_entities(new_entities)

    instance.eventbus.add_listener(ALARMS_UPDATE, on_alarms_updated)

    async_add_entities([
        QingpingAlarmsSwitch(instance, config_entry),
        QingpingNightModeSwitch(instance, config_entry)
    ])


class QingpingAlarmsSwitch(SwitchEntity):
    def __init__(self, instance, config_entry):
        self._instance: Qingping = instance
        self._config_entry = config_entry
        self._attr_name = f"{config_entry.data[CONF_NAME]} Alarms Enabled"
        self._attr_unique_id = f"{instance.name}_alarms_enabled"
        self._attr_is_on = None
        self._attr_icon = "mdi:alarm-check"
        self._attr_extra_state_attributes = {}

        instance.eventbus.add_listener(DEVICE_CONFIG_UPDATE, self.config_updated)
        instance.eventbus.add_listener(ALARMS_UPDATE, self.alarms_updated)

    @property
    def device_info(self) -> DeviceInfo:
        return async_device_device_info_fn(self._instance, self._config_entry.data[CONF_NAME])

    async def async_turn_on(self, **kwargs):
        await self._instance.enable_alarms(True)

    async def async_turn_off(self, **kwargs):
        await self._instance.enable_alarms(False)

    async def config_updated(self, config: Configuration):
        self._attr_is_on = config.alarms_on
        self.schedule_update_ha_state()

    async def alarms_updated(self, alarms: list[Alarm]):
        self._attr_extra_state_attributes = {}
        for alarm in alarms:
            if alarm.is_configured:
                alarm_dict = {}
                alarm_dict["is_on"] = alarm.is_enabled
                alarm_dict["time"] = alarm.time
                alarm_dict["days"] = alarm.days_string
                self._attr_extra_state_attributes[f"alarm_{alarm.slot}"] = alarm_dict
        self.schedule_update_ha_state()


class QingpingAlarmSlotSwitch(SwitchEntity):
    def __init__(self, instance, config_entry, slot: int):
        self._instance: Qingping = instance
        self._config_entry = config_entry
        self._slot = slot
        self._alarm: Alarm | None = None
        self._attr_name = f"{config_entry.data[CONF_NAME]} Alarm {slot + 1}"
        self._attr_unique_id = f"{instance.name}_alarm_{slot}"
        self._attr_icon = "mdi:alarm"
        self._attr_is_on = None
        self._attr_extra_state_attributes = {}

        instance.eventbus.add_listener(ALARMS_UPDATE, self.alarms_updated)

    @property
    def device_info(self) -> DeviceInfo:
        return async_device_device_info_fn(self._instance, self._config_entry.data[CONF_NAME])

    @property
    def available(self) -> bool:
        return self._alarm is not None and self._alarm.is_configured

    async def async_turn_on(self, **kwargs):
        await self._instance.set_alarm(self._slot, is_enabled=True, time=None, days=None, snooze=None)

    async def async_turn_off(self, **kwargs):
        await self._instance.set_alarm(self._slot, is_enabled=False, time=None, days=None, snooze=None)

    async def alarms_updated(self, alarms: list[Alarm]):
        for alarm in alarms:
            if alarm.slot == self._slot:
                self._alarm = alarm
                if alarm.is_configured:
                    self._attr_is_on = alarm.is_enabled
                    self._attr_extra_state_attributes = {
                        "time": str(alarm.time) if alarm.time else None,
                        "days": alarm.days_string,
                        "snooze": alarm.snooze,
                    }
                self.schedule_update_ha_state()
                break


class QingpingNightModeSwitch(SwitchEntity):
    def __init__(self, instance, config_entry):
        self._instance: Qingping = instance
        self._config_entry = config_entry
        self._attr_name = f"{config_entry.data[CONF_NAME]} Night Mode Enabled"
        self._attr_unique_id = f"{instance.name}_night_mode_enabled"
        self._attr_is_on = None
        self._attr_icon = "mdi:sun-clock"
        self._attr_extra_state_attributes = {}

        instance.eventbus.add_listener(DEVICE_CONFIG_UPDATE, self.config_updated)

    @property
    def device_info(self) -> DeviceInfo:
        return async_device_device_info_fn(self._instance, self._config_entry.data[CONF_NAME])

    async def async_turn_on(self, **kwargs):
        await self._instance.set_night_mode(True)

    async def async_turn_off(self, **kwargs):
        await self._instance.set_night_mode(False)

    async def config_updated(self, config: Configuration):
        self._attr_is_on = config.night_mode_enabled
        self.schedule_update_ha_state()
