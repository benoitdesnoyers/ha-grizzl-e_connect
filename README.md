# Grizzl-E Connect for Home Assistant

Unofficial Home Assistant integration for Grizzl-E EV chargers linked to a
**Grizzl-E Connect** account (Smart, Mini Connect, Classic Connect, Duo, Ultimate).

It talks to the same cloud as the official app, so the app keeps working.
No OCPP setup is needed.

> ⚠️ The Grizzl-E Connect API is not documented by United Chargers. It may
> change without notice and break this integration.

## Entities (per charger)

| Entity | Type | Notes |
| --- | --- | --- |
| Mode | select | `Charging` (Active) / `Off` (Inactive). Other modes reported by the API (e.g. *Scheduled*) are added automatically once seen. |
| Status | sensor | OCPP status: Available, Preparing, Charging, SuspendedEVSE, SuspendedEV, Finishing, Faulted… |
| Error code | sensor (diagnostic) | OCPP error code |
| Charging | binary sensor | |
| Car connected | binary sensor | |
| Connectivity | binary sensor (diagnostic) | Charger online in the cloud |
| Problem | binary sensor (diagnostic) | Fault or error code |

The cloud is polled every 30 seconds.

## Installation

### HACS (custom repository)

1. HACS → ⋮ → **Custom repositories** → add this repository, category **Integration**.
2. Install **Grizzl-E Connect**, then restart Home Assistant.
3. **Settings → Devices & services → Add integration → Grizzl-E Connect**, and sign in
   with your Grizzl-E Connect account.

### Manual

Copy `custom_components/grizzl_e_connect` to your `config/custom_components/` folder
and restart Home Assistant.

## Development

```bash
# Link the integration into a local Home Assistant config
ln -s "$(pwd)/custom_components/grizzl_e_connect" ~/.homeassistant/custom_components/grizzl_e_connect
hass
```

Enable debug logs:

```yaml
logger:
  logs:
    custom_components.grizzl_e_connect: debug
```

**Settings → Devices & services → Grizzl-E Connect → ⋮ → Download diagnostics**
shows the raw API data (personal fields redacted).

## Known unknowns

- The API value for the *Scheduled* mode.
- Units of the connector `power` / `maxPower` fields (no power sensor yet).

## Credits

API details from [homebridge-grizzl-e](https://www.npmjs.com/package/homebridge-grizzl-e).
