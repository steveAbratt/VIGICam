# VIGICam — TP-Link VIGI & InSight Cameras for Home Assistant

[![HACS Default](https://img.shields.io/badge/HACS-Default-41BDF5.svg)](https://github.com/hacs/default)
[![Release](https://img.shields.io/github/v/release/steveAbratt/VIGICam?display_name=tag)](https://github.com/steveAbratt/VIGICam/releases)
[![License](https://img.shields.io/github/license/steveAbratt/VIGICam)](https://github.com/steveAbratt/VIGICam/blob/main/LICENSE)

Full local control of TP-Link VIGI and InSight cameras — real-time smart detection, PTZ,
two-way audio announcements, image configuration, and deep camera management.
No cloud account. No subscription. No dependency on TP-Link servers.

**→ [Full entity & feature reference](https://github.com/steveAbratt/VIGICam/blob/main/docs/USAGE.md)** · **[What's new](https://github.com/steveAbratt/VIGICam/blob/main/CHANGELOG.md)** · **[Releases](https://github.com/steveAbratt/VIGICam/releases)**

---

## Standalone or with Frigate — your choice

**Standalone (no NVR required):** VIGICam uses the camera's own on-device AI for
detection events and event image captures. Motion, person detection, intrusion
zones, and line crossing all fire in real time through ONVIF, directly into Home
Assistant automations. This is a capable, self-contained setup that needs nothing beyond
the camera and Home Assistant.

**Alongside Frigate:** When you add Frigate for recording and advanced detection,
VIGICam steps back gracefully — streams and detection hand off to Frigate while VIGICam
retains exclusive control over the functions Frigate can't reach: PTZ, spotlight, image
tuning, announcements, and alarms. Turn off **Camera Stream** and **Detection Events** in
VIGICam's Configure dialog and it keeps only the hardware controls — see
[Setting up with Frigate](https://github.com/steveAbratt/VIGICam/blob/main/docs/FRIGATE_SETUP.md).

---

## Tested Cameras

| Model | Notes | Confirmed by |
|-------|-------|--------------|
| VIGI C540V | Outdoor PTZ, 4MP, spotlight + IR — full feature set including PTZ | maintainer |
| InSight S245 | Fixed outdoor, 4MP, spotlight + IR, tamper — InSight higher-spec line. On Home Assistant 2026.11, see [live video stops](docs/USAGE.md#live-video-stops-and-the-vigi-app-says-the-streams-are-oversubscribed) | maintainer |
| VIGI C435 | Working | [@MiAutomations](https://github.com/steveAbratt/VIGICam/discussions/76) |
| VIGI C340S-1 | Working | [@MiAutomations](https://github.com/steveAbratt/VIGICam/discussions/76) |
| InSight S385PI | Working | [@MiAutomations](https://github.com/steveAbratt/VIGICam/discussions/76) |
| VIGI C350 | Working. Needs **v0.7.4b2 or later** for night vision, spotlight and status LED, and **v0.7.5 or later** for the Person / Vehicle detection toggles ([#92](https://github.com/steveAbratt/VIGICam/issues/92), confirmed fixed). The master **Alarm** switch does not arm the camera ([#79](https://github.com/steveAbratt/VIGICam/issues/79)) — use Alarm Light and Alarm Sound instead. No physical status LED, though the camera reports the setting | [@ILikeSleeping000](https://github.com/steveAbratt/VIGICam/discussions/76), [@bcdaus](https://github.com/steveAbratt/VIGICam/issues/78) |
| VIGI C540 | Working on **v0.7.5 or later**, PTZ presets included. The master **Alarm** switch does not arm the camera ([#79](https://github.com/steveAbratt/VIGICam/issues/79)); PTZ patrols aren't supported yet | [@BruceTheLoon](https://github.com/steveAbratt/VIGICam/discussions/76) |
| VIGI C340 / C340i | Working, same night-vision caveat as the C350. Firmware 3.0.0 (Build 231229) needs **v0.7.5 or later** to be added and to get detection events ([#110](https://github.com/steveAbratt/VIGICam/pull/110)). The C340i has no white LED; from **v0.7.6b4** it no longer shows a Spotlight, Alarm Light, Full Colour Enhance or the white-light night vision modes ([#78](https://github.com/steveAbratt/VIGICam/issues/78)) | [@bcdaus](https://github.com/steveAbratt/VIGICam/issues/78) |
| VIGI C540S | Streams and reads correctly; the master **Alarm** switch does not arm the camera ([#79](https://github.com/steveAbratt/VIGICam/issues/79)) — use Alarm Light and Alarm Sound instead | [@domdulez](https://github.com/steveAbratt/VIGICam/issues/79) |
| VIGI C330 | Working, tested on v0.7.6b3. Has a light alarm but no siren; from **v0.7.6b4** Alarm Sound and Alarm Sound Repetitions are no longer shown | [@BruceTheLoon](https://github.com/steveAbratt/VIGICam/discussions/76) |
| VIGI C330i | Working, tested on v0.7.6b3. IR-only, with no siren or white light, so no alarm outputs; from **v0.7.6b4** the alarm switches and buttons, Alarm Sound Repetitions, Spotlight, Full Colour Enhance and white-light night vision modes are no longer shown | [@BruceTheLoon](https://github.com/steveAbratt/VIGICam/discussions/76) |

Other VIGI and InSight models using the same local HTTPS API should work. Entities are
created dynamically — only capabilities the camera actually reports appear in HA, and
alarm and white-light controls are left out on cameras without that hardware (see USAGE).

**Tested a model that isn't listed?** Please say so in
[the discussion](https://github.com/steveAbratt/VIGICam/discussions/76) — and if something
misbehaves, a diagnostics download (⋮ → *Download diagnostics*) makes it far quicker to fix.

**A control that shows the right state but won't change it** is nearly always a model
difference with a known fix or workaround — see
[Troubleshooting](https://github.com/steveAbratt/VIGICam/blob/main/docs/USAGE.md#troubleshooting).

**If something else also subscribes to your cameras over ONVIF** — an NVR, Synology
Surveillance Station, a second Home Assistant — be aware these cameras allow only a few
simultaneous event subscriptions and all clients share that limit. Setting an NVR to do its
own analysis rather than taking detection from the camera keeps the budget free. See
[Troubleshooting](https://github.com/steveAbratt/VIGICam/blob/main/docs/USAGE.md#troubleshooting) if detections start arriving intermittently.

---

## Features

### Detection & events
- **Real-time detection** — motion, person, tamper, intrusion, line crossing, smart
  detection fire within seconds via ONVIF pull-point subscription — not the 30 s poll cycle
- **Split detection sensors** — individual binary sensors for vehicle, audio anomaly,
  loitering, scene change, object left/taken, area entry, area exit
  *(requires [OpenAPI](#openapi--extended-detection--sensors))*
- **Last detection image** — snapshot entity per camera updated on each detection event
  (sounds are left out by default on cameras that report them by name);
  uses the camera's own event-captured image when SD card capture is configured,
  otherwise falls back to a live RTSP grab

### Camera controls
- **Spotlight** — on/off with brightness control
- **Night vision** — switch between IR auto, IR always on, spotlight, colour, off
- **Alarm control** — alarm sound and light switched independently, set repeat
  count, trigger or stop manually
- **PTZ** — pan/tilt/zoom buttons, named presets, continuous move, absolute positioning,
  save/delete presets *(absolute position and preset management require
  [OpenAPI](#openapi--extended-detection--sensors))*

### Audio
- **Camera announcements** — speak any text through the camera speaker via
  `vigicam.speak` (TTS → resampled WAV → upload → play, fully automatic)
- **Play pre-recorded files** — play any audio file (WAV, MP3, OGG…) via
  `vigicam.play_file`; accepts HA media browser URLs, `www/` paths, file paths,
  or external URLs
- **Custom sound management** — upload, play on demand, and delete custom audio slots

### Monitoring & diagnostics
- **Live stream** — RTSP sub-stream by default, or the main HD stream, in dashboards and automations
- **Storage monitoring** — SD card used %, free space, total capacity, status, loop
  recording state, recording duration, oldest recording, capacity remaining
  *(extended sensors require [OpenAPI](#openapi--extended-detection--sensors))*
- **Diagnostics** — firmware version, IP address, connection type, MAC address, uptime
  *(uptime requires [OpenAPI](#openapi--extended-detection--sensors))*

---

## Why VIGI and InSight cameras?

Most home security cameras are a compromise: consumer-grade hardware, cloud-dependent
software, and WiFi connectivity that drops out the moment you need it most. VIGI and
InSight cameras take a different approach.

**Built to stay put.** PoE-powered and hardwired, these cameras draw power and data
through a single cable. No batteries to change, no WiFi negotiation on every boot, no
coverage gap when the router reboots. Once installed, they work indefinitely.

**Business-spec hardware at competitive prices.** Metal housings, proper IP66/67 weather
ratings, and firmware update paths you'd expect from enterprise networking gear — TP-Link's
background in business networking shows. The InSight line is their higher-specification
tier: more detection capability, tamper detection, and construction quality suited to
demanding outdoor installations.

**AI on the camera, not a server.** Person, vehicle, intrusion zone, line crossing, audio
anomaly, and loitering detection all run on the device itself. You get smart detection
events without a GPU, without a separate NVR, and without sending footage off-premises.

**Ubiquiti-class features without Ubiquiti pricing.** Configurable detection zones, PTZ
with named presets, two-way audio, smart capture, PoE infrastructure compatibility — the
feature set competes with cameras three times the price.

---

## Installation via HACS / Marketplace

VIGICam is in the **HACS default catalog** (built into Home Assistant 2026.11+ as
**Settings → Marketplace**), so there is no custom repository to add. The button opens
whichever your Home Assistant has.

Requires Home Assistant **2024.11 or newer**.

[![Open in HACS / Marketplace](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=steveAbratt&repository=VIGICam&category=integration)

1. Open **HACS** (before 2026.11) or **Settings → Marketplace** (2026.11+)
2. Search for **VIGI** and open **VIGI & InSight Cameras**
3. Click **Download**
4. Restart Home Assistant

> **Beta releases:** new features land in a pre-release first. Without opting in you only
> get stable releases. To opt in, turn on pre-releases for **VIGI & InSight Cameras**, then
> update as normal:
> - **Marketplace (2026.11+):** its **Pre-release** switch (on its page or under its **⋮** menu).
> - **HACS (before 2026.11):** **⋮** → **Enable Beta Versions**.
>
> What each beta changes is in the [changelog](https://github.com/steveAbratt/VIGICam/blob/main/CHANGELOG.md) and on the [Releases page](https://github.com/steveAbratt/VIGICam/releases)
> (betas are marked **Pre-release**).

## Manual Installation

Copy `custom_components/vigicam/` into your HA `config/custom_components/` directory
and restart. Requires Home Assistant 2024.11 or newer; older versions fail to load it.

---

## Adding a Camera

[![Add integration](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=vigicam)

Give each camera a fixed address (a DHCP reservation in your router) first. If an address
changes later, see [Troubleshooting](https://github.com/steveAbratt/VIGICam/blob/main/docs/USAGE.md#my-cameras-ip-address-changed).

1. **Settings → Devices & Services → + Add Integration**
2. Search for **VIGI**
3. Enter the camera's IP address, username (`admin`) and its **local** password — not your
   TP-Link ID. On the next screen you can name the entry; the device and its entity IDs use
   the name set on the camera itself
4. Click **Submit** — credentials are validated before saving

Repeat for each camera. Each appears as a separate HA device.

---

## OpenAPI — extended detection & sensors

Several features require the camera's local OpenAPI (HTTPS port 20443) to be enabled:

1. Open the camera's web UI (`http://<camera-ip>`) and log in
2. Go to **Settings → Network → OpenAPI** and enable it
3. Reload the integration — the additional entities appear automatically

**What it unlocks:** Vehicle / Audio Anomaly / Loitering / Scene Change / Object Left
or Taken / Area Entry / Area Exit binary sensors, extended SD card sensors (recording
duration, oldest recording, capacity remaining), the Uptime diagnostic, and the
`vigicam.ptz_move_to` / `vigicam.ptz_save_preset` / `vigicam.ptz_delete_preset`
services.

The seven detection sensors (Vehicle to Area Exit) only fire if, on the camera, that
detection type is on **and** its **Processing Mode → Push Notifications** box is ticked
(VIGI app or the camera's web page). VIGICam doesn't change either setting for you. If a
type is on with Push Notifications off, a Repairs notice names it. If the detection itself is off, the sensor
stays quiet and nothing is logged.

> Needs firmware with an OpenAPI menu. Firmware numbers differ between models (a C340 on
> 3.0.0 Build 231229 has none), so if the menu is missing, update the camera firmware via the
> VIGI app or camera web UI.

---

## Camera Announcements (TTS)

Speak a message through the camera's speaker from any automation:

```yaml
action: vigicam.speak
data:
  entity_id: camera.vigi_c540v_stream
  message: "Person detected at the front door — {{ now().strftime('%-I:%M %p') }}"
  tts_engine: tts.cloud
  language: en-GB
  times: 2      # optional — repeat the announcement N times
  pause: 1.5    # optional — seconds between repeats
```

Handles everything automatically: TTS generation → resampled to 8 kHz mono WAV via
ffmpeg → uploaded to camera → played. Works with any configured HA TTS engine.

**Limit:** Keep messages under ~10 seconds (camera hard limit: 15 s / 256 KB).

### Blueprint

1. **Settings → Automations → Blueprints → Import Blueprint**
2. Paste:
   ```
   https://raw.githubusercontent.com/steveAbratt/VIGICam/main/blueprints/automation/vigicam/camera_announce.yaml
   ```
3. Click **Create Automation** — fill in trigger, camera, message, TTS engine, repeat
   count. Done.

---

## Playing Pre-recorded Files

Play any audio file through the camera speaker using `vigicam.play_file`. Accepts WAV,
MP3, OGG, or any other format ffmpeg can read — the integration converts automatically.

**From the HA media browser** (upload via sidebar → Media → My media):

```yaml
action: vigicam.play_file
data:
  entity_id: camera.vigi_c540v_stream
  url: http://192.168.1.x:8123/media/local/alert.wav
  times: 2
  pause: 1.0
```

**From a file path on the HA host:**

```yaml
url: /media/alert.wav   # /config/media/ on a Core (venv) install
```

Media browser URLs (`/media/local/`) and HA www URLs (`/local/`) are resolved to file
paths automatically. External URLs are fetched directly.

### Blueprint

1. **Settings → Automations → Blueprints → Import Blueprint**
2. Paste:
   ```
   https://raw.githubusercontent.com/steveAbratt/VIGICam/main/blueprints/automation/vigicam/camera_play_file.yaml
   ```

---

## PTZ Services

```yaml
action: vigicam.ptz
data:
  entity_id: camera.vigi_c540v_stream
  direction: right   # left / right / up / down / zoom_in / zoom_out
  speed: 0.4
  duration: 3        # seconds (omit to move until vigicam.ptz_stop is called)
```

```yaml
action: vigicam.goto_preset
data:
  entity_id: camera.vigi_c540v_stream
  preset: "Front Gate"
```

The following require [OpenAPI enabled](#openapi--extended-detection--sensors):

```yaml
action: vigicam.ptz_move_to
data:
  entity_id: camera.vigi_c540v_stream
  pan: 0.5     # -1.0 to 1.0 — not degrees
  tilt: -0.1
  zoom: 0.0
```

```yaml
action: vigicam.ptz_save_preset
data:
  entity_id: camera.vigi_c540v_stream
  name: "Entrance View"
```

```yaml
action: vigicam.ptz_delete_preset
data:
  entity_id: camera.vigi_c540v_stream
  name: "Old Position"
```

---

## Full Documentation

For a plain-language explanation of every entity, button, switch, sensor, and service —
including what they actually do, automation examples, and dashboard tips — see:

**[docs/USAGE.md](https://github.com/steveAbratt/VIGICam/blob/main/docs/USAGE.md)**

Also in there: [Troubleshooting](https://github.com/steveAbratt/VIGICam/blob/main/docs/USAGE.md#troubleshooting), covering controls that read
correctly but won't change, which version fixed which model, and how to capture the
diagnostics report and debug log that make a bug report actionable.

---

## Dependencies

Nothing to install on Home Assistant OS or Container. VIGICam uses `cryptography`, part
of Home Assistant, and `ffmpeg`, bundled with HA OS and Container; on a Core (venv)
install, install ffmpeg from your OS's package manager.

---

## Attribution

- **[JurajNyiri/HomeAssistant-Tapo-Control](https://github.com/JurajNyiri/HomeAssistant-Tapo-Control)** (MIT) — entity architecture and coordinator pattern inspiration
- **[JurajNyiri/pytapo](https://github.com/JurajNyiri/pytapo)** (MIT) — authentication flow reference
- **[yetanothercarbot/vigi_camera_lighting](https://github.com/yetanothercarbot/vigi_camera_lighting)** — spotlight/night-vision endpoint reference
- **[Komzpa/ha-vigi-control](https://github.com/Komzpa/ha-vigi-control)** — image control API field reference and Frigate integration approach

MIT licensed. See [LICENSE](https://github.com/steveAbratt/VIGICam/blob/main/LICENSE).
