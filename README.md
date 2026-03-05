# Qingping CGD1 Alarm Clock — Home Assistant Integration

A custom Home Assistant integration for the **Qingping/Cleargrass CGD1 Bluetooth alarm clock**. Connects via BLE to read and control alarms, display settings, night mode, and more.

## Features

- Individual switch entities for each configured alarm (toggle on/off)
- Master "Alarms Enabled" switch (enables/disables all alarms at once)
- Night Mode switch
- Number entities for volume, brightness, screen light time, etc.
- Select entities for language, time format, temperature unit
- Time entities for night mode start/end times
- Services for setting, deleting, and listing alarms
- Automatic BLE reconnect with time sync on connect

## Installation

### Via HACS (recommended)

1. In HACS, go to **Integrations → Custom repositories**
2. Add this repository URL and set category to **Integration**
3. Install **Qingping Alarm Clock** from HACS
4. Restart Home Assistant

### Manual

1. Copy the `qingping_alarm_clock/` folder into your `config/custom_components/` directory
2. Restart Home Assistant

## Configuration

1. Go to **Settings → Devices & Services → Add Integration**
2. Search for **Qingping Alarm Clock**
3. Enter the device name and Bluetooth MAC address of your clock

## Entities

| Entity | Type | Description |
|---|---|---|
| `{name} Alarms Enabled` | Switch | Master toggle for all alarms |
| `{name} Night Mode Enabled` | Switch | Enables/disables night mode |
| `{name} Alarm 1`, `Alarm 2`, … | Switch | Individual alarm on/off toggle |
| `{name} Sound Volume` | Number | Speaker volume (1–5) |
| `{name} Daytime Brightness` | Number | Screen brightness during the day |
| `{name} Nighttime Brightness` | Number | Screen brightness during night mode |
| `{name} Screen Light Time` | Number | Seconds the screen stays on |
| `{name} Night Time Start` | Time | When night mode begins |
| `{name} Night Time End` | Time | When night mode ends |

Individual alarm switch entities show `time`, `days`, and `snooze` as state attributes. They are created dynamically when the clock connects and alarm data is read.

## Services

### `qingping_alarm_clock.set_alarm`
Set or update an alarm in a specific slot.

| Field | Required | Description |
|---|---|---|
| `device_id` | Yes | Target device |
| `slot` | Yes | Alarm slot number (0–18) |
| `time` | No | Time in `HH:MM` format |
| `days` | No | Comma-separated days, e.g. `mon,wed,fri` |
| `enabled` | No | `true` / `false` |
| `snooze` | No | `true` / `false` |

### `qingping_alarm_clock.get_alarms`
Returns a list of all configured alarms. Supports response data.

| Field | Required | Description |
|---|---|---|
| `device_id` | Yes | Target device |
| `only_enabled` | No | If `true`, only return enabled alarms |

### `qingping_alarm_clock.delete_alarm`
Clears an alarm slot.

| Field | Required | Description |
|---|---|---|
| `device_id` | Yes | Target device |
| `slot` | Yes | Alarm slot number (0–18) |

### `qingping_alarm_clock.set_time`
Syncs the clock time.

| Field | Required | Description |
|---|---|---|
| `device_id` | Yes | Target device |
| `time` | Yes | Datetime in `YYYY-MM-DD HH:MM:SS` format |

### `qingping_alarm_clock.refresh`
Forces a BLE reconnect to refresh all data from the device.

| Field | Required | Description |
|---|---|---|
| `device_id` | Yes | Target device |

## Notes

- The clock communicates over Bluetooth LE — your HA host needs a Bluetooth adapter within range of the clock.
- A time sync is performed automatically on every connection.
- The integration disconnects from the clock after 30 seconds of inactivity to conserve resources.
