# Setting Up VIGICam with Frigate

This guide explains the recommended architecture for running VIGICam alongside Frigate
and how to configure each integration to avoid duplicate entities.

---

## Why run both?

VIGICam and Frigate cover different things:

| What you need | Use |
|---------------|-----|
| Live camera stream in HA dashboards | Either — Frigate is more efficient for many streams |
| On-camera AI detection (person, vehicle, intrusion, line crossing) | VIGICam — events come from the camera in real time via ONVIF |
| Frigate AI detection (object recognition, zones, masks) | Frigate |
| Camera controls (night vision, alarm, spotlight, speaker) | VIGICam — Frigate does not control camera hardware |
| SD card sensors | VIGICam |
| 24/7 continuous recording with motion clips | Frigate |
| PTZ control | VIGICam |

In a typical combined setup, Frigate handles video recording and its own object
detection while VIGICam handles camera hardware control and the camera's own on-device
AI events.

---

## Recommended architecture

```
Camera (RTSP)
  ├── Frigate ← streams video, runs object detection, records clips
  └── VIGICam ← controls camera hardware, receives on-camera events
```

Both integrations talk to the camera independently. VIGICam uses the camera's local
HTTPS API and ONVIF event subscription. Frigate uses the RTSP stream. There is no
conflict between them.

---

## Step-by-step setup

### 1. Add the camera to Frigate first

Configure Frigate with your camera's RTSP stream as you normally would. Give the camera
a name in Frigate's config — you will use this name to identify it later.

Confirm Frigate is receiving the stream and detection is working before proceeding.

### 2. Install VIGICam

If you have not already, install VIGICam via Marketplace (HACS before 2026.11) and add the camera:

1. In HA go to **Settings → Devices & Services → Add Integration → VIGI & InSight Cameras**
2. Enter the camera's local IP address and admin credentials
3. The integration will auto-detect the camera's name from its settings

### 3. Configure VIGICam feature groups

VIGICam installs with Camera Stream and Detection Events enabled by default. Since
Frigate is already providing the stream and its own detection, you likely want to
disable those in VIGICam to avoid duplicates:

1. Go to **Settings → Devices & Services → VIGI & InSight Cameras**
2. Find your camera entry and click **Configure**
3. Set the options as follows:

> **Before turning off Camera Stream:** it removes `camera.*_stream`, and every `vigicam.*`
> example in these docs targets that entity. `vigicam.*` services accept **any** entity from
> the camera, so point your `speak`, `play_file` and `ptz` calls at one that always exists —
> for example `sensor.<camera>_ip_address` — before you change this. Otherwise those calls
> fail with "is not a VIGICam camera entity" and stop the automation.
>
> Frigate auto-detection is best-effort and may not recognise your Frigate setup — set the feature groups yourself rather than relying on it.

| Feature group | Frigate users — recommended setting |
|---------------|-------------------------------------|
| **Camera Stream** | **Off** — Frigate's stream entity is sufficient |
| **Detection Events** | **Off** — Frigate handles detection; if you also want the camera's own AI events (intrusion zones, line crossing, loitering etc.) leave this **On** |
| **Image Controls** | Your choice — off by default, turn on if you want to tune image settings from HA |

> **On-camera AI vs Frigate AI:** VIGICam's detection events come from the camera's
> own on-device AI (configured in the VIGI app or camera web UI). These include
> intrusion zones, line crossing, and loitering — features Frigate's general object
> detection does not replicate. Many Frigate users keep VIGICam's Detection Events
> **on** for these zone-based sensors even though they turn off Motion and Person
> Detected (which Frigate covers more accurately).

4. Click **Submit**, then confirm the **Confirm entity removal** dialog. The integration
   reloads with the new configuration.

### 4. Verify there are no duplicate entities

After clicking **Submit**, VIGICam shows a second **Confirm entity removal** dialog listing
the entities that will be deleted. Confirm it, then:
- Check **Settings → Devices & Services → VIGI & InSight Cameras → [your camera]**
- With Camera Stream off, there should be no `camera.*_stream` entity from VIGICam
- Frigate's camera and object detection entities remain under Frigate's own device

---

## What VIGICam still provides when Camera Stream and Detection Events are off

Even with both disabled, VIGICam continues to provide:

- **Night Vision Mode** select — switch between IR, spotlight, and colour modes on schedule
- **Spotlight** light entity — control brightness from any HA automation
- **Alarm** switches and buttons — Alarm Light and Alarm Sound, trigger the alarm from HA (the master Alarm switch doesn't arm the camera yet, [#79](https://github.com/steveAbratt/VIGICam/issues/79))
- **Speaker** services (`vigicam.speak`, `vigicam.play_file`) — play audio through the camera
- **PTZ** controls (PTZ cameras only) — pan/tilt/zoom, presets, patrol automations
- **Lens Mask** switch — black out the whole picture on demand; **Privacy Mask** (with
  OpenAPI) covers the areas drawn in the VIGI app
- **SD card sensors** — used %, total, free, plus recording duration, oldest recording,
  capacity remaining and video space free with OpenAPI (the **Loop Recording** sensor and the **Last
  Detection** image belong to Detection Events and are removed with it)
- **Status LED** switch
- **Microphone/Speaker Mute** switches
- **Diagnostic sensors** — firmware, IP, uptime

These hardware controls are entirely separate from streaming and detection — they are
always available through VIGICam regardless of the feature group settings.

---

## Automation example: Frigate detection → VIGICam alarm

Use Frigate's object detection to trigger the camera's hardware alarm through VIGICam:

```yaml
automation:
  alias: "Person detected by Frigate — trigger camera alarm"
  trigger:
    - platform: state
      entity_id: binary_sensor.front_gate_person_occupancy   # Frigate entity
      to: "on"
  condition:
    - condition: sun
      after: sunset
      before: sunrise
  action:
    - action: button.press
      target:
        entity_id: button.vigi_c540v_alarm_trigger
    - action: vigicam.speak
      data:
        entity_id: sensor.vigi_c540v_ip_address   # any VIGICam entity of the camera works
        message: "Person detected at the front gate"
        tts_engine: tts.cloud
```

---

## Automation example: notify with Frigate's picture when a camera zone fires

VIGICam's intrusion and line crossing sensors come from the camera's own zone rules.
Pair them with Frigate's camera entity for a notification with a current picture:

```yaml
automation:
  alias: "Intrusion detected — notify with Frigate picture"
  mode: single
  max_exceeded: silent      # at most one notification every 2 minutes; see USAGE → Detection Events
  trigger:
    - platform: state
      entity_id: binary_sensor.vigi_c540v_intrusion
      to: "on"
  action:
    - delay: "00:00:05"   # wait for Frigate to capture the clip
    - action: notify.mobile_app_your_phone
      data:
        title: "Intrusion Alert"
        message: "Zone intrusion detected"
        data:
          image: /api/camera_proxy/camera.front_gate   # your Frigate camera entity
    - delay: "00:02:00"   # cooldown: ignore re-triggers for 2 minutes
```

---

## Troubleshooting

**VIGICam shows a "Frigate camera link lost" repair notice after this setup**

This notice appears if VIGICam previously detected Frigate at this IP but no longer sees
it (e.g. after a Frigate reinstall or config change). Detection is best-effort, so it may
also never appear at all — that does not mean anything is wrong. Once Frigate is running again, the
notice clears automatically on the next HA restart or VIGICam reload.

If you removed Frigate entirely, dismiss the notice and re-enable Camera Stream and
Detection Events in VIGICam's Configure options if you want those features back.

**Both integrations show the same camera stream**

Camera Stream is still on in VIGICam. Go to **Settings → Devices & Services →
VIGI & InSight Cameras → [your camera] → Configure** and turn Camera Stream off.

**Person/motion sensors appear in both Frigate and VIGICam**

Detection Events is still on in VIGICam. Disable it in the Configure options if you
do not need the camera's own zone-based sensors. If you want zone events (intrusion,
line crossing) but not generic motion/person, leave Detection Events on and disable just
those two entities individually: open the entity → ⚙ → turn **Enabled** off.
