# Grizzl-E Connect for Home Assistant

Unofficial Home Assistant integration for Grizzl-E EV chargers linked to a
**Grizzl-E Connect** account (Classic Connect, Mini Connect, Duo, Ultimate…).

It talks to the same cloud as the official app, so the app keeps working.
No OCPP setup is needed.

> ⚠️ The Grizzl-E Connect API is not documented by United Chargers. It may
> change without notice and break this integration.

## Entities

Per-cable entities get a port number (" 1", " 2") on a Duo.

| Entity | Type | Notes |
| --- | --- | --- |
| Mode | select (per cable) | Charging (Active) / Scheduled (Schedule) / Off (Inactive) |
| Status | sensor (per cable) | OCPP status: Available, Preparing, Charging, SuspendedEVSE… |
| Power | sensor (per cable) | kW, 0 when not charging |
| Current | sensor (per cable) | A, 0 when not charging |
| Session energy | sensor (per cable) | Energy dashboard compatible |
| Session time / cost / start | sensors (per cable) | During a session. Cost uses the app's rates |
| Voltage | sensor (per cable, disabled) | During a session |
| Temperature | sensor (per cable, diagnostic) | During a session |
| Error code | sensor (per cable, diagnostic) | |
| Next scheduled charge | sensor | Only reported in Scheduled mode |
| Station error code / status | sensors (diagnostic) | Station status disabled by default |
| Charging / Car connected / Schedule active | binary sensors (per cable) | |
| Connectivity / Problem | binary sensors (diagnostic) | |
| Current limit | number | Between the model minimum and the DIP switch setting |
| Restart | button | Reboots the charger |
| Schedule / Rate zone *name* | switch per schedule | Turn a charging window on or off. Attributes show its times and days |

The cloud is polled every 30 seconds by default. Change it in the
integration's **Configure** (options) dialog, from 15 to 300 seconds. Use
**Reconfigure** to switch to another account or update the password.

## Services

All take the charger as `device_id`. Days are `sunday` … `saturday`, times
are in the charger's time zone. When updating, omitted fields keep their value.

| Service | What it does |
| --- | --- |
| `grizzl_e_connect.set_schedule` | Create a charging schedule, or update one by `schedule_id` |
| `grizzl_e_connect.delete_schedule` | Delete a schedule |
| `grizzl_e_connect.set_rate_zone` | Create or update a time-of-use rate zone |
| `grizzl_e_connect.delete_rate_zone` | Delete a rate zone |
| `grizzl_e_connect.set_base_rate` | Set the base price per kWh |

The `schedule_id` of a schedule or rate zone is an attribute of its switch.

## Installation

**With HACS** (as a custom repository; it isn't listed in the HACS store):
HACS → ⋮ → **Custom repositories**, add
`https://github.com/benoitdesnoyers/ha-grizzl-e_connect` with the type
**Integration**, then download **Grizzl-E Connect** and restart Home Assistant.

**Manually**: copy `custom_components/grizzl_e_connect` to your
`config/custom_components/` folder (or link it) and restart Home Assistant.

Then **Settings → Devices & services → Add integration → Grizzl-E Connect**.

Accounts created with Google or Apple sign-in have no password and can't be
used: create an email/password account and share the charger with it from
the app.

## Development

```bash
ln -s "$(pwd)/custom_components/grizzl_e_connect" ~/.homeassistant/custom_components/grizzl_e_connect
pip install -r requirements_test.txt && pytest
```

Debug logs (every API call and a summary of each station's state):

```yaml
logger:
  logs:
    custom_components.grizzl_e_connect: debug
```

**Settings → Devices & services → Grizzl-E Connect → ⋮ → Download diagnostics**
shows the raw API data, with personal fields and tokens redacted.

## Branding

Icon and logo images are in `custom_components/grizzl_e_connect/brand/`
(Home Assistant 2026.3 or later shows them automatically). The logo belongs
to United Chargers and is used here for personal use only.

## Credits

API details and most controls come from
[mclare/grizzl_e-for-HA](https://github.com/mclare/grizzl_e-for-HA) (MIT, see
[THIRD_PARTY_LICENSES.md](THIRD_PARTY_LICENSES.md)) and
[homebridge-grizzl-e](https://www.npmjs.com/package/homebridge-grizzl-e).
