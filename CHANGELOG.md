# Changelog

All notable changes to VIGICam are documented here.
Format follows [Keep a Changelog](https://keepachangelog.com/en/1.0.0/).
Versions follow [Semantic Versioning](https://semver.org/): MAJOR.MINOR.PATCH.

- **PATCH** — bug fixes, no new entities or config changes
- **MINOR** — new entities, new features, backwards-compatible
- **MAJOR** — breaking changes that require re-adding the integration

---

## [Unreleased]

### Added

- **Push Notifications** switch: the camera's master switch for VIGI app notifications.
  Off stops the app's notifications from that camera; detection, recording and the
  Home Assistant detection sensors carry on. It appears only on cameras that report the
  setting (seen on a C540).

## [0.7.6b5] - 2026-12-18

> **Restart Home Assistant after updating.**
>
> **If you use `switch.<camera>_privacy_mask` to blank the camera (added in v0.7.6b4), it
> now covers only the areas drawn in the VIGI app, and does nothing if none are drawn.**
> Point those automations and dashboards at the new `switch.<camera>_lens_mask`, which
> blacks out the whole picture as before. If the old Privacy Mask entity shows as "no
> longer provided" (cameras without OpenAPI, or whose OpenAPI has no Privacy Mask), delete
> it once the camera's other entities work.

### Added

- **Privacy Mask** switch for the VIGI app's Privacy Mask, and a **Privacy Mask Style**
  dropdown (black box or mosaic). They need OpenAPI turned on in the camera
  ([#120](https://github.com/steveAbratt/VIGICam/issues/120)).
- The whole-picture mask added in v0.7.6b4 is now the **Lens Mask** switch.

### Fixed

- If the camera can't be reached while you change an OpenAPI setting (Privacy Mask, or
  Detection Person/Vehicle), you now get a "Couldn't reach the camera" message instead of
  a raw error. The change may still have gone through, so check again after a few seconds.

### Docs

- USAGE explains Lens Mask, Privacy Mask and Privacy Mask Style, and lists them under
  OpenAPI; PROTOCOL records the OpenAPI Privacy Mask findings.

## [0.7.6b4] - 2026-12-16

> **Restart Home Assistant after updating.** Once each camera is back online and its other
> entities work, delete any alarm, Spotlight or Full Colour Enhance entity still listed as
> "no longer provided" (device page → the entity → Settings → Delete). If a whole camera's
> entities show it, the camera wasn't reachable: don't delete them.
>
> **A Privacy Mask switch should now appear** (confirmed on an InSight S245; if it doesn't
> on yours, please add diagnostics to [#120](https://github.com/steveAbratt/VIGICam/issues/120)).
> It blacks out the whole picture, so check it isn't exposed to voice assistants or caught
> by "all switches" automations unless you want that.
>
> **Controls for hardware a camera doesn't have are removed:**
> - **IR-only models (C330i, C340i):** the Spotlight light, Alarm Light, the white-light
>   Night Vision Mode options, and Full Colour People/Vehicle Enhance (only there if you
>   turned on Image Controls).
> - **Cameras with no speaker (e.g. C330, C330i):** Alarm Sound and Alarm Sound
>   Repetitions.
> - **Cameras with neither:** the master Alarm switch and the Alarm Trigger and Alarm Stop
>   buttons.
>
> Check that no automation, script or dashboard uses them or selects a removed Night Vision
> option. On a C330, the master Alarm now needs Alarm Light on, as it has no siren.

### Fixed

- **Alarm and white-light controls only appear on cameras with that hardware.** VIGI
  firmware reports every alarm and white-light setting whatever the camera has, so a C330
  showed an Alarm Sound switch with no siren, reading on. A C330i or C340i showed a
  Spotlight and full-colour night vision modes with no white light
  ([#76](https://github.com/steveAbratt/VIGICam/discussions/76),
  [#78](https://github.com/steveAbratt/VIGICam/issues/78)). A camera without a speaker is
  recognised by its audio settings; an IR-only one only by the "i" at the end of its model
  number, since its own data doesn't say. If the camera's settings can't be read together
  at startup, VIGICam uses the last answer, or keeps the siren controls if it has none.

- **The Privacy Mask switch now appears.** VIGICam asked the camera for its lens mask
  under the wrong name. Every camera on record refused it, so the switch was quietly left
  out. It now uses the right setting, checked on an InSight S245: the whole picture goes
  black while it's on
  ([#120](https://github.com/steveAbratt/VIGICam/issues/120), thanks to @carellerac).

### Docs

- VIGI C330 and C330i added to Tested Cameras, thanks to @BruceTheLoon.
- USAGE: which alarm, Spotlight and Night Vision controls each kind of camera gets, the
  new Alarm message, and what Privacy Mask blanks.

## [0.7.6b3] - 2026-11-12

> **If an automation or template checks Last Detection's `detection_type` for
> `smart_event`, add `vehicle`, `loitering` and `audio_anomaly`.** On cameras that name the
> kind, those detections no longer say `smart_event`.
>
> Restart Home Assistant after updating.

### Changed

- **Last Detection's `detection_type` now names the smart detection: `vehicle`,
  `loitering` or `audio_anomaly` instead of `smart_event`.** The camera's Smart Detection
  event says which kind it was, and VIGICam now reads that. Before, an image said `smart_event`
  when OpenAPI didn't report the event by name, and always on a camera without OpenAPI.
  - Seen for vehicles and loitering on an InSight S245, and sounds on a C540V. Other kinds
    (scene change, object left or taken, area entry or exit), and cameras whose events
    don't name the kind, still say `smart_event`.
  - `event_label`, read from the camera's saved file, is unchanged and may still say Smart
    Detection.
  - Sounds named this way are also left out of Last Detection when **Update Last Detection
    on Audio Anomaly** is off, on cameras without OpenAPI too.
  - The Smart Detection sensor is unchanged: it still turns on for every kind.

### Fixed

- **Smart Detection no longer turns off early when two kinds overlap** (0.7.6b1 and b2
  only). The end of one kind, say loitering, turned the sensor off while another was still
  being detected.
- **With OpenAPI, a sound no longer stops a vehicle or loitering image.** An OpenAPI sound
  event at the same moment cancelled Last Detection's update for the camera's vehicle or
  loitering event when OpenAPI hadn't reported that kind itself (its Push Notifications
  off, say). Now only OpenAPI's event of the same kind takes its place.

## [0.7.6b2] - 2026-11-10

> Restart Home Assistant after updating.

### Fixed

- **Turning off the Spotlight no longer resets your Night Vision Mode.** Before, turning
  the spotlight off always set the camera to Auto IR (IR Always On on older firmware), even
  when the spotlight was already off. An automation that turned the spotlight off "just in
  case" switched night vision back on every time it ran, even if you'd set it to Off.
  - Turning off now puts back the mode you had before, so a spotlight that's already off
    keeps its mode (*Off* included, on newer firmware).
  - Colour modes the camera lights on its own (Colour (motion-triggered), Auto Color,
    Human/Vehicle-Triggered Full-Color) are kept; change them with Night Vision Mode.
  - Modes that keep the white light on are never put back. Auto IR (or IR Always On) is used
    instead, and also when the earlier mode isn't known, for example after a restart while
    the spotlight was on.
  - If an automation used Spotlight off to switch night vision back to IR, it now restores
    your previous mode instead, which may be Off. Set Night Vision Mode in the automation if
    you want a fixed mode.
- **Last Detection no longer re-shows an old image as a new detection.** On cameras with
  event image capture, an event that saved no capture made Last Detection fetch the
  camera's newest saved image, the previous detection's, and show it again with a new time.
  A dashboard or automation that reacts to the image changing saw a detection that wasn't
  there. Last Detection now changes only when the camera has saved a new image; it checks
  once more a few seconds later in case the capture is slow to save, and fetches again for
  a detection that arrived while an image was being fetched. It also notes the newest saved
  image at startup, so the first event after a restart doesn't re-show it.

## [0.7.6b1] - 2026-11-06

> **After updating, automations triggered by a detection sensor may run several times per
> visit.** Sensors now turn off when the camera ends a detection, and the camera often ends
> and restarts one while someone moves about. Give notification, siren and recording
> automations a cooldown. See *Binary Sensors — Detection Events* in USAGE for a
> ready-made example. The Speak and Play File blueprints have no cooldown of their own yet: on a
> detection trigger they can repeat within a visit. Your history graph and logbook will also show several short detections
> where they used to show one.

### Fixed

- **Motion, Person, Tamper, Intrusion, Line Crossing and Smart Detection now turn off when
  the camera says the detection has ended.** On the InSight S245, VIGICam read every ONVIF
  event as empty, because the camera sends each field `Value` first and the parser only
  accepted `Name` first.
  As a result:
  - Every "ended" message counted as another detection.
  - Sensors stayed on until 15 seconds after the last message.

  The C540V hasn't been checked yet. The parser now accepts either order.
- **The Last Detection image is no longer grabbed again when a detection ends.**
- **Motion follows both of the camera's motion events** and stays on while either is on.
- **`detection_zone` ignores the camera's fixed rule names** (`MyPeopleDetectorRule`) rather
  than reporting them as a zone.

**Testing this beta:** please report your camera model, and whether the detection sensors turn
on and off as you'd expect. Tell us especially if one turns off while someone is still in
view.

### Changed

- **The Alarm refusal message no longer says Alarm arms the camera** (#79), and the repair
  notice for a camera at the wrong address gives the right example entity ID
  (`camera.front_door_stream`).
- Docs: the Alarm switch's known issue is stated everywhere, a troubleshooting entry for
  live video stopping on Home Assistant 2026.11, and corrected entity names, menu names and
  examples.

---

## [0.7.5] - 2026-11-05

The first stable release since 0.7.4, collecting betas b1–b12. The details of each change are
in the beta sections below; this is what matters if you're coming from 0.7.4.

### Detection events you were missing

- **Cameras that dropped the event connection every couple of minutes went deaf for about 30
  seconds each time** (b11). Some firmware hangs up on VIGICam's ONVIF poll every ~2 minutes,
  and VIGICam waited 15 seconds before listening again, so a person walking up the drive in
  that window was never reported. It now carries straight on.
- **Failed polls left event subscriptions behind on the camera** (b4–b6), each for up to an
  hour, and these cameras allow only a few, especially with an NVR or Synology Surveillance
  Station sharing them. Restarting Home Assistant didn't free them either. **After updating,
  power-cycle your cameras once** to clear subscriptions the old version left behind;
  otherwise you may see the old errors for up to an hour.
- **Older VIGI firmware** (b12, #110, thanks @denisvmiheev): cameras like the C340 on
  firmware 3.0.0 should now be addable, and cameras that answer ONVIF on port 2020 should get
  events. The contributor confirmed this with the same changes on 0.7.4; it hasn't yet been
  confirmed on this release, so please report how it goes.

### Check your Push Notifications settings

- **Earlier versions could switch on Push Notifications** for Vehicle, Audio Anomaly,
  Loitering, Scene Change, Area Entry, Area Exit and Object Left or Taken, even for types you
  had turned off (b10). Every version since 0.5.0 tried this when it first connected; betas b5
  to b9 made it work on more cameras. Check **Processing Mode → Push Notifications** for those
  types in the VIGI app. VIGICam no longer changes camera settings, and a Repairs notice tells
  you about any type that's on with Push Notifications off.

### Changes that can affect your automations

- **A camera that can't be reached shows its entities as unavailable** instead of every switch
  reading "off" (b5). Trigger on `unavailable` if you relied on "off" during an outage.
- **`vigicam.*` actions now stop the automation when they fail** (b9), instead of reporting
  success. Add `continue_on_error: true` to a step that should carry on.
- **The Alarm switch refuses to turn on with neither Alarm Light nor Alarm Sound on** (b9,
  #79), with a message saying so. An automation doing that stops at that step.
- **Last Detection no longer updates on sounds** on cameras with OpenAPI (b11). Turn on
  **Update Last Detection on Audio Anomaly** in the camera's options to keep the old behaviour.
- **Home Assistant 2024.11 or later is required** (b7).

### Also new

- **Re-authentication:** change a camera's password and Home Assistant asks for the new one
  (b4). **A camera whose IP address changed** can be recovered by adding it again at the new
  address, without deleting it first (b5).
- **Each 30-second poll is one request to the camera instead of about twelve** (b8), and no
  extra Python package is installed.
- **HACS installs from a release zip and shows a download count** (b11).
- Many smaller fixes: see the beta sections below.

### Known issues

- **Live video stopped on one camera after upgrading to Home Assistant 2026.11** (an InSight
  S245, which allows three sub-stream connections). Home Assistant's stream server reconnected
  to the sub-stream many times a second until no connections were left, and video stopped in
  both Home Assistant and the VIGI app, which said the streams were oversubscribed. What fixed
  it: turning on **Use main stream (HD, stream1)** in the camera's VIGICam options and turning
  off **Preload stream** on the camera entity, then rebooting the camera. Snapshots still use
  the sub-stream.
- **The Alarm switch doesn't arm the camera** (#79). It changes in Home Assistant, but the
  camera's own Arm setting doesn't follow. The fix needs the camera's separate arm/disarm
  command, still being worked on.
- **Missed detections with an NVR sharing the camera** (#95) are still being investigated.
  The subscription fix above helps, but the reporter's long-term results aren't in yet.

### Thanks

To @VladimirB78 for the #95 diagnosis and A/B testing, @ILikeSleeping000 and @BruceTheLoon
for testing the #92 fixes and the logs and captures behind several others, and
@denisvmiheev for #110.

---

## [0.7.5b12] - 2026-11-04

### Fixed

- **Older VIGI firmware can now be added** (seen on a VIGI C340 with firmware 3.0.0 Build
  231229). These cameras use an older form of HTTPS security that Home Assistant doesn't
  accept by default, so adding one ended in *Cannot connect to camera* even with the right
  address and password. VIGICam now notices this and connects anyway. **To use it:** update,
  restart, then add the camera as normal. Cameras you've already added are not changed.
  Thanks @denisvmiheev (#110).
- **Detection events on cameras that answer ONVIF on port 2020.** The same firmware answers
  ONVIF on port 2020, not 80, so detection sensors never changed and the log showed
  `ONVIF subscribe failed ... Server disconnected`. VIGICam now checks when a camera is set
  up: port 80 is kept whenever it answers at all, and 2020 is used only when 80 doesn't
  reply. Nothing to do after updating. If a camera like this never had working detection
  events, any automation on its sensors will start firing. Thanks @denisvmiheev (#110).

---

## [0.7.5b11] - 2026-11-04

### Fixed

- **Detection events were missed for about 30 seconds of every two minutes on some
  cameras.** Some firmware hangs up on the held-open ONVIF poll every couple of minutes.
  VIGICam treated that as a dead subscription: it released it, waited 15 seconds and
  subscribed again, and nothing was listening in between. A person walking up the drive
  in that window was never reported. It now polls again straight away on the same
  subscription, as it already did for a slow camera, and only rebuilds after three
  failures in a row. The **ONVIF Events** sensor stays on instead of dropping out.

### Changed

- **Last Detection no longer updates on sounds (cameras with OpenAPI).** To keep the old
  behaviour, turn on **Update Last Detection on Audio Anomaly** in the camera's options.
  A sound gives a still of an empty scene, and a camera near a road can report dozens a
  day, each one replacing the last real detection on your dashboard. The **Smart
  Detection** catch-all also fires for sounds, so with OpenAPI the image now follows the
  named event (Vehicle, Loitering…) instead, and only falls back to Smart Detection when
  OpenAPI reports nothing. The **Audio Anomaly** sensor is unchanged.

  Without OpenAPI the camera reports sounds only inside Smart Detection, where VIGICam
  can't tell them from vehicles, so on those cameras sounds still update the image.
- **HACS now installs VIGICam from the release's `vigicam.zip`**, and shows a download count
  for the current version. Every release, including older ones, has the zip, so updating
  and rolling back work as before.

---

## [0.7.5b10] - 2026-11-04

### Fixed

- **VIGICam no longer changes your cameras' notification settings.** If you ran v0.7.5b5–b9
  with OpenAPI enabled, open the VIGI app and check **Processing Mode → Push Notifications**
  for Vehicle, Audio Anomaly, Loitering, Scene Change, Area Entry, Area Exit and Object Left
  or Taken on each camera. Those betas could switch it on, even for detection types you had
  turned off, and updating does not switch it back.

  Turning a type's Push Notifications off also stops its Home Assistant sensor, because the
  camera no longer sends that event. VIGICam now only reads these settings. If a type is on
  but its Push Notifications are off, a Repairs notice names it (Settings → System →
  Repairs), and you can ignore it if that's what you want.

  This came up while investigating #95 (long NVR recordings, Active Defense switching itself
  on). It is **not known to be the cause**: the reporter's symptoms stopped while VIGICam
  was disabled, which a setting written once doesn't explain. That investigation continues.

- **OpenAPI detection events could take two minutes to resume after a camera reconnect.**
  The reconnect delay grew with each drop and never reset, even after hours of healthy
  streaming. It now starts again from 5 seconds once a connection has succeeded.

### Changed

- **Releases now include a `vigicam.zip`.** Nothing changes for you yet. It lets a later
  release have HACS install from the zip and show a download count.

### Documentation

- Tested Cameras: the **C540** is confirmed working (thanks @BruceTheLoon), and the **C350**'s
  Person / Vehicle toggles are confirmed fixed since v0.7.5b5 (thanks @ILikeSleeping000, #92).

---

## [0.7.5b9] - 2026-10-29

### Changed

- **The Alarm switch now says why it won't turn on** (#79). It only arms the camera's alarm:
  with **Alarm Light** and **Alarm Sound** both off, turning it on did nothing and the switch
  flickered back. It now refuses with "Turn on Alarm Light or Alarm Sound first". Cameras
  without separate Light and Sound settings aren't affected.

  **If an automation turns Alarm on while Alarm Light and Alarm Sound are both off, it now
  stops at that step with this error** instead of quietly carrying on. Turn an output on in
  the same action or an earlier step, or add `continue_on_error: true` to that step.
- **`vigicam.*` actions now fail when they fail.** If `speak`, `play_file`, a PTZ move or any
  other VIGICam action couldn't be carried out, it used to log an error and report success, so
  an automation carried on as if it had worked. It now raises an error naming the camera and
  the reason, which stops the automation and shows in its trace. When several cameras are
  targeted, the ones that can do it still do; the error lists the rest.

  **An automation that calls a `vigicam.*` action which fails now stops at that step.** Add
  `continue_on_error: true` to the step if it should carry on.
- **An entity that isn't a VIGICam camera is now refused** before anything is sent, instead of
  being skipped.
- **`vigicam.speak` uses Home Assistant's standard text-to-speech route.** It replaces five
  fallback methods, most of which no longer exist in current Home Assistant. Any TTS engine
  works, given as an entity (`tts.piper`) or a provider name (`cloud`).
- **A switch no longer reads "off" because one poll failed to read it.** It keeps showing the
  last answer for up to three polls.

### Fixed

- `vigicam.play_audio` only accepts the slots that exist: 0 and 1 (built-in) and 101–103.
- Audio of 15 seconds or more is still cut to the camera's 15-second limit, but now says so in
  the log.

### Documentation

- `vigicam.ptz_move_to` takes positions, not steps (checked on a C540V), and the camera needs a
  zoom value, so leaving zoom out sends 0.0.
- Examples and blueprints use `action:` instead of the older `service:`. **Re-import the
  blueprints** to pick this up; the old ones keep working.

---

## [0.7.5b8] - 2026-10-28

Nothing to do after updating.

### Changed

- **Each 30-second poll is now one request to the camera instead of about twelve**
  (2.3 s → 0.3 s on a C540V), so the camera is busy for far less time. A camera that
  refuses the combined request, or leaves something out of it, is detected and polled
  the old way.
- **PTZ presets added, renamed or deleted in the VIGI app or the camera's web page now
  appear within about 30 seconds** instead of up to 5 minutes.
- **No extra Python package is installed any more.** VIGICam now uses the encryption
  library Home Assistant already includes, instead of `pycryptodome`.

Tested on a VIGI C540V and an InSight S245 only. If a switch or sensor goes unavailable or
reads wrongly after this update, please open an issue with a diagnostics download.

---

## [0.7.5b7] - 2026-10-28

### Changed

- `hacs.json` declares a minimum of Home Assistant **2024.11**. From the next release, HACS
  and the Marketplace won't offer VIGICam updates to older versions, which can't load them.
  On an older version, VIGICam stays on its current release until you upgrade Home Assistant.

### Documentation

- Install and beta instructions cover the Home Assistant Marketplace (HACS built in from
  2026.11), including its **Pre-release** switch.

---

## [0.7.5b6] - 2026-10-28

### Fixed

- **Two cameras that swap addresses no longer swap identities.** If the router gives the
  cameras new addresses (after a power cut, for instance) and they share a password, each
  entry used to start controlling the other camera — showing its picture and sending it
  commands. VIGICam now checks the camera's MAC address on every poll; if a different camera
  answers, its entities go unavailable, its `vigicam.*` services stop acting on it, and a repair
  notice explains how to move it to its new address. Cameras added before they reported a MAC
  address can't be checked.

  **If you replaced a camera with a new one at the same address**, it will now go unavailable
  after this update: the new camera has a different MAC. Delete the old camera and add the new
  one, then on its device page rename it to match the start of the old entity IDs and accept
  the offer to rename its entity IDs.
- **Event subscriptions are released when Home Assistant shuts down.** Home Assistant doesn't
  unload integrations on a restart, so every restart left an ONVIF subscription on each camera
  for up to an hour — the subscription exhaustion suspected in #95.
- **A camera whose SD card read fails at startup could reload repeatedly.** VIGICam now
  remembers the last answer instead of assuming there's no card.
- **Requests to a camera that stops answering now time out after 10 seconds** instead of
  holding a poll for up to five minutes, and a timeout or an unreadable reply during startup
  now retries instead of failing outright.
- **Saving or deleting a PTZ preset no longer empties the preset list** until the next poll;
  the list is re-read straight away, and again on the next poll (deleting the last preset
  shows only after that poll).
- Frigate detection matches a camera's address exactly (192.168.1.1 used to match
  192.168.1.10). Detection itself remains best-effort.
- A file-path check in the audio services no longer runs on Home Assistant's event loop.
- Deleting a camera now also clears its repair notices.

### Documentation

Corrections to docs, `services.yaml`, the setup dialog text and the blueprints.

- **Examples that could never work are fixed.** `vigicam.ptz_move_to` takes -1.0 to 1.0, not
  degrees. Six automation examples used binary-sensor entity IDs that don't exist; a trigger on
  a missing entity never fires and never errors.
- **The PTZ move and preset services now have forms** in Developer Tools and the automation
  editor. `ptz_save_preset` documents that with all eight slots full, slot 1 is used again;
  `ptz_move_to` that leaving `zoom` out sends 0.0.
- **The Frigate guides no longer break your announcements.** Turning off Camera Stream removes
  the entity every `vigicam.*` example targets; the guides now say to repoint those calls
  first. Frigate auto-detection is described as best-effort, and the README no longer claims
  entities merge onto the Frigate device.
- **Blueprints:** the camera picker is no longer empty for Frigate users, and the pause slider
  can no longer pick a value the service rejects. **Re-import the blueprints to pick this up**
  (or copy the `blueprints/` folder again, if that's how you installed them) — Home Assistant
  keeps the copy made at install.
- Smaller corrections: long audio is trimmed silently at 15 seconds rather than refused; media
  paths (`/media/` except on Core installs); slider limits matching the services; spotlight
  brightness levels; which diagnostic sensors are hidden by default; Intrusion is always
  created; the C340i white-LED claim; the setup name step; the SD repair's non-existent Fix
  button; example location names; `docs/TESTING.md` known gaps.

---

## [0.7.5b5] - 2026-10-27

**What you'll notice:** a camera that can't be reached now shows its entities as
**unavailable**, instead of every switch quietly reading "off". If an automation relied on
those switches going "off" during an outage, it will no longer fire — trigger on `unavailable`
instead. And a camera whose IP address changed can now be recovered without losing anything:
add it again at the new address, without deleting it first (see *My camera's IP address
changed* in Troubleshooting).

Findings from two review rounds of the b2→b4 changes. Two of b4's fixes did not work, and one
of them would have passed a hardware test.

### Fixed

- **Re-authentication did nothing on cameras without PTZ.** `VIGIAuthError` is a sibling of
  `VIGIError`, not a subclass, so an authentication failure during a poll fell through to the
  coordinator's catch-all, was logged as an "unexpected error" and left that reading empty —
  the refresh then returned normally and never raised `ConfigEntryAuthFailed`. A password
  changed while Home Assistant was running therefore retried forever in silence. It happened
  to work on PTZ models only, because the preset fetch let the error through.

  The event listeners now stop when credentials are rejected, rather than retrying the old
  password every fifteen seconds while you are being asked for the new one — on cameras that
  lock an account after repeated failures, that could get the correct password refused.

- **Re-authentication could bind credentials to the wrong camera.** It verified the password
  against the stored address without checking the camera's identity. On a network where
  addresses are reassigned by DHCP, and with the same password on every camera, it could
  succeed against a different device and silently repoint every entity. It now compares the
  camera's MAC against the one the entry was created with and refuses if they differ.

- **Re-authentication reloads the camera once instead of twice**, still reloads when you
  re-enter the same password (after an account lockout, for instance), and no longer raises an
  error if the camera was removed while the prompt was open. If credentials recover without a
  reauth, the camera reloads to restart its event listeners.

- **A camera whose IP address changed can be recovered.** Add it again at its new address —
  without deleting it first. Home Assistant recognises it by MAC address and moves the existing
  entry, credentials included, keeping its entities. Re-adding with unchanged details also
  retries a camera stuck in "Failed to set up". Previously this aborted with "already
  configured" and there was no way to change the address.

- **An unreachable camera now goes unavailable.** Every switch used to read "off" — motion
  detection, privacy mask, alarm — while the entities stayed available, so automations acted
  on invented state. The log now names which camera stopped responding. A failed storage
  read during polling no longer raises a spurious "SD card missing" notice followed by a full
  reload.

- **A camera closing the connection mid-handshake could freeze Home Assistant** on models with
  event-image capture: the handshake loop spun without yielding at end-of-stream.

- **Diagnostics now redact the camera's name as OpenAPI reports it** (`dev_alias`, seen leaking
  in a public report), plus `dev_name` and `alias` as a precaution.

- **The ONVIF subscription was being renewed every few seconds** instead of hourly. The renew
  never re-read the new expiry time, so once inside the renewal window every poll was preceded
  by a renewal — a reporter's log showed one every nine seconds. A renewal the camera refuses
  is also no longer logged as a success.

- **The event-push setup now sends the whole settings object**, matching what b4 does for the
  detection toggles. Whether these setters reject single-field payloads is still a hypothesis
  (`-10009` has been seen, its meaning is unconfirmed), so this is consistency rather than a
  confirmed fix.

- **`ONVIF subscribe failed` named no cause.** b4 fixed two of the three log lines with this
  problem and missed the one that fires when a camera is out of subscriptions — the fault it
  was released to address.

- **Toggling Person or Vehicle detection could revert the camera's other settings** for that
  detection type. b4 echoed the whole settings object back, but from the last 30-second poll,
  so a change made in the VIGI app and followed by a toggle in Home Assistant was overwritten.
  The settings are now re-read immediately before writing.

- **A persistently slow camera no longer logs the same warning forever** — it is reported once
  per episode, with a message when polling recovers. The timeout counter is also now cleared
  when a subscription is rebuilt, so a fresh subscription could no longer be torn down on its
  first timeout.

- **The ONVIF session could leak** if Home Assistant cancelled a slow unload while the
  subscription was being released.

- **Diagnostics reported `has_onvif_events: true` unconditionally**, because the listener is
  always constructed. It said the same thing with detection events switched off and with every
  subscription failing — and was quoted back as evidence that ONVIF was healthy during exactly
  that fault. It now reports whether a subscription is actually held, plus the current timeout
  count.

### Documentation

- **Troubleshooting gains the symptom that produced the last release**: detections arriving
  intermittently, what the log looks like, that other ONVIF clients share a small fixed budget,
  and that cameras need power-cycling after updating because the stranded subscriptions cannot
  be released by the new code.
- **Sections on changing a camera's password and on a camera whose IP address changed**, and
  why deleting and re-adding a camera is never the fix. The README now recommends a DHCP
  reservation for each camera at setup.
- **The README and entity reference no longer claim v0.7.5b1 fixed the Person / Vehicle
  toggles.** It made the refusal visible; the toggles are still unconfirmed on the affected
  firmware. Both now say so and link to the issue.
- **The ONVIF Events sensor is documented honestly** — it reports that a subscription exists,
  not that polling is working, and can read `on` throughout the fault above.
- The README warns NVR and Surveillance Station owners about the shared subscription budget
  before they install, rather than only in Troubleshooting.

---

## [0.7.5b4] - 2026-10-27

### Fixed

- **Abandoned ONVIF subscriptions piled up on the camera, and starved it of the ability to
  deliver events.** Reported in #95 on a four-camera C540V install: detection events went
  missing intermittently while the VIGI app and a Synology NVR saw them all, and the log
  filled with `ONVIF poll error … re-subscribing in 15 s` — 1306 times in under ten hours.

  When a poll failed, VIGICam dropped the subscription by forgetting its address. That does
  not release it: the camera holds a pull-point subscription until its termination time,
  which VIGICam requests as **one hour**. At a failure every fifteen seconds, each camera
  accumulated hundreds of live subscriptions, and these devices allow only a handful — so
  the camera began refusing or stalling, which caused more poll failures, which orphaned
  more subscriptions. A second ONVIF client on the same camera (an NVR, or Synology
  Surveillance Station) consumes the same budget and brings the limit closer, which is why
  the reporter found the fault tracked their NVR's detection-source setting.

  VIGICam now sends `Unsubscribe` whenever it gives up a subscription — on a poll error, on
  a failed renew, and when the integration stops or reloads.

- **A slow camera no longer costs you events.** `PullMessages` is a long poll, so a timeout
  means the camera was slow to answer, not that the subscription is broken. Tearing it down
  lost every event in the following fifteen seconds. Timeouts are now tolerated, and only a
  run of three in a row rebuilds the subscription, with a log line that says what to check.

- **`ONVIF poll error for <ip>: — re-subscribing`** named no cause, because several of the
  exceptions reaching that line have an empty message. The exception type is now logged.

- **Person and Vehicle detection write the whole settings object back.** A C350 rejected a
  payload carrying only the field being changed with `errCode -10009` (#92); the camera's
  own getter returns six fields, and all of them are now echoed with one value altered.

- **A password changed while Home Assistant was running retried forever in silence.** The
  coordinator reported an authentication failure as a generic communication error, so it
  retried every 30 seconds and logged "Camera communication error" indefinitely, never
  indicating that the credentials were the problem. It now triggers the re-authentication
  prompt above.

### Added

- **Re-authentication.** Change a camera's password and Home Assistant now shows a
  *"Reconfigure"* / needs-attention prompt asking for the new one, keeping the camera's
  existing entities, history and automations.

  Previously there was no reauth step at all. The integration signalled an authentication
  failure correctly, so Home Assistant tried to start a re-authentication flow — and found
  none, producing an `UnknownStep` error in the log and no way to enter the new password
  short of deleting and re-adding the camera. Re-adding assigns fresh entity IDs, so it
  would have broken every automation and dashboard referencing that camera.

---

## [0.7.5b2] - 2026-10-23

Findings from a multi-persona review of the whole integration. Nothing in this release
touches the detection-toggle write path, so the v0.7.5b1 testing still stands.

### Fixed

- **The Documentation and Report-an-issue links inside Home Assistant were dead.** The
  manifest pointed at `github.com/stevebratt/VIGICam` — a real but unrelated account — so
  both links 404'd for every user since the first release, and `codeowners` credited the
  wrong person. Hassfest validates URL shape, not reachability, which is why CI never
  caught it.

- **Re-inserting an SD card raised a `TypeError` instead of reloading.**
  `hass.async_create_task()` was wrapping `async_schedule_reload`, which is a callback
  returning `None`. The reload never happened, and because this ran inside a coordinator
  listener the exception also skipped every listener registered after it for that refresh.

- **`vigicam.speak` and `vigicam.play_file` could hang forever.** The audio conversion
  step called `proc.communicate()` directly instead of the `communicate_or_kill` helper
  written for exactly this problem — a stalled ffmpeg left the service call awaiting with
  no timeout and the child process holding its pipes.

- **`vigicam.goto_preset` could not find presets created after Home Assistant started.**
  The 0.7.4 fix that refreshes presets every five minutes updated the coordinator's copy,
  but this service and the diagnostics preset count still read a snapshot captured once at
  setup. Both now use the refreshed copy.

- **A detection type could be silently disabled on some firmware.** The msg_push setup
  check and the preset lookup treated a reply carrying no status field as a *failure*,
  while the OpenAPI client deliberately treats it as success — several getters return their
  payload with no status at all. On such firmware `msg_push_enabled` was never set and the
  affected OpenAPI detection sensors never fired.

- **The SD card Repairs notice told users to press a Fix button that does not exist.**
  The issue is raised with `is_fixable=False` and there is no repair flow, so the
  instruction described a button Home Assistant never rendered.

### Changed

- Removed dead code: a frozenset of SD card entity suffixes whose comment described a
  repair flow that was never built, an unused module-level logger, two unused imports, and
  a coordinator field written on every poll and read by nothing.

- Two `except` clauses that listed exception types already covered by a bare `Exception`
  now say what they actually do, with a comment explaining why the breadth is deliberate.

- Replaced a real LAN address with `192.168.1.x` in the play-file blueprint. The
  sanitisation pass that cleaned the README, `USAGE.md` and `services.yaml` missed it.

### Documentation

- **New Troubleshooting section in `docs/USAGE.md`** covering the integration's most common
  complaint — a control that shows the right state but won't change it. It separates the three
  causes that produce that symptom (the camera refused the write, accepted but ignores the
  field, or the setting is read-only on that firmware), lists which version fixed which model,
  and gives the steps for capturing both a diagnostics report and a debug log.

- **Microphone Mute and Speaker Mute now document their polarity.** `on` means muted. The VIGI
  app shows the same setting as an enable toggle, so the two read as opposites while both being
  correct — this has been reported as a bug more than once.

- **Night Vision Mode documents both firmware generations.** The option list differs between
  older cameras and C340/C350-class firmware, and only the older set was written down. Also
  notes that models without a white LED offer a reduced list.

- **Corrected the Spotlight entity's documented off behaviour.** It returns to *Auto IR* on
  C340/C350-class firmware, not *IR Always On* as stated — the docs described only the legacy
  path.

- **Known model limitations are now recorded where people look for them**: the master Alarm
  switch not holding on C540S and C350 (#79), Status LED appearing on models with no physical
  LED, and the dual-subsystem behaviour behind the Person and Vehicle detection toggles.

- **Tested Cameras** gains the C540S, per-model caveats with the versions that address them,
  and a pointer to Troubleshooting. Fixed a dead link in the USAGE contents list.

- **`docs/TESTING.md`** — a written-up plan for the test suite this project does not yet have.
  Phase 1 is roughly a dozen pure functions that need nothing but `pytest` — no Home Assistant
  harness, no network — and covers the firmware-returns-anything parsing surface where most of
  this integration's real bugs have lived. It also records eight known-unfixed issues, so a
  test written against today's behaviour does not enshrine them. It is a proposal to revise,
  not a specification.

---

## [0.7.5b1] - 2026-10-23

### Fixed

- **A camera that refused an OpenAPI write used to look like it had accepted it.** The
  OpenAPI client only ever inspected the reply's error code to detect an expired session
  token — every other rejection returned as though the call had succeeded. So the entity
  reported success, Home Assistant showed the new state, and the next poll read the
  unchanged value back off the camera and reverted it, with nothing logged at any level.

  Rejected calls now raise and are logged with the method, error code and parameters. This
  is the second layer of the bug fixed in #90: that fix corrected *where* a write was sent,
  but a write that arrived and was refused was still indistinguishable from one that worked.

- **Detection Person and Detection Vehicle no longer spring back on firmware that answers
  the getter but refuses the setter.** Reported on a VIGI C350 (#92) still failing after
  the #90 fix — that camera returns real data from `getPeopleDetectionSwitch`, so reads and
  writes both went through OpenAPI and the write was silently refused. When an OpenAPI
  write is rejected, the change is now retried through the camera's JSON API rather than
  leaving a toggle that does nothing.

---

## [0.7.4] - 2026-09-23

Everything from the 0.7.4 beta series (b1–b5), now stable.

### Added

- **Download diagnostics** — Settings → Devices & Services → VIGICam → ⋮ → *Download
  diagnostics* now produces a report containing the model, firmware, detected capabilities
  and the full raw payload every entity is built from. Most bugs in this integration turn
  out to be model differences, and this replaces a round-trip of "please open DevTools on
  your camera and paste the JSON". Credentials, network addresses, hardware identifiers and
  the camera's own alias are redacted.

- **`docs/PROTOCOL.md`** — reverse-engineered notes on the VIGI local protocol (login
  crypto, recording catalogue, the `:8443` media daemon and its flow control), contributed
  by @AdrianEddy under the WTFPL. Reference material only; no code changes.

### Changed

- **Tested Cameras** now lists the models the community has confirmed — VIGI C435, C340S-1,
  C350, C340/C340i and InSight S385PI — with credit and links to the reports.

- **Local file paths passed to the audio services are checked against Home Assistant's
  allowlist** before being read.
- The **uptime** sensor gains `device_class: duration`, and the **`native_value`** type hint
  now includes `datetime`.

- **Audio and PTZ services accept multiple cameras** — `entity_id` on every `vigicam.*`
  service now takes either a single entity or a list, so one call can address several
  cameras at once. For `speak`, `play_file` and `upload_audio` the audio is fetched or
  generated once and reused for every camera. A camera that fails is logged and skipped
  rather than aborting the whole call.

### Fixed

- **Person and Vehicle detection toggles sprang back to their previous state** on cameras
  with OpenAPI enabled but the detection methods unsupported. These switches are exposed
  through two independent subsystems: the write always preferred OpenAPI when an OpenAPI
  client existed, while the state was read from OpenAPI *only if it had returned data* and
  otherwise fell back to the JSON API. When those disagreed the change was written somewhere
  the read never looked, so the toggle flipped and reverted on the next poll. The write now
  uses OpenAPI only when the state is read from it too. Reported by @ILikeSleeping000 on a
  VIGI C350 (discussion #76).

- **Orphaned ffmpeg processes exhausted the camera's RTSP sessions** — `asyncio.wait_for`
  cancels the *wait*, not the subprocess, so a timed-out snapshot left ffmpeg running with
  its RTSP connection open. VIGI cameras allow only a handful of concurrent sessions, so
  these accumulated until streams and snapshots failed camera-wide. All three call sites
  (live snapshot, event snapshot, event-image decode) now kill and reap the process.
- **PTZ was disabled on any PTZ camera with no presets saved** — support was inferred from
  the preset count, so a camera with none looked fixed: no jog buttons, no PTZ services, no
  target-tracking switch. Capability is now probed directly; fixed cameras reject the PTZ
  modules with error `-40106`, which is the real signal.
- **A malformed OpenAPI reply could break every coordinator listener** — the person and
  vehicle detection switches indexed `["enabled"]` on the raw result, so an error reply that
  was a non-empty dict without that key raised `KeyError` mid-update.
- **ONVIF events stayed dead if the camera was offline at Home Assistant start** — the poll
  loop was only created when the first subscribe succeeded, so a camera that was rebooting
  needed a manual reload. The loop now always starts and re-subscribes with a backoff, and
  no longer polls an address it does not have.
- **Selecting a PTZ preset that no longer exists raised `StopIteration`**; it is now logged
  and ignored.
- **Rapid PTZ jog presses cut each other short** — the first press's auto-stop fired during
  the second move. The stop timer now belongs to the PTZ client and is superseded.
- **Service entity pickers were empty when the camera-stream feature was off** — the
  selectors filtered to the `camera` domain, but a service only needs any entity of the
  integration to resolve the camera.
- **Spotlight toggle bounced back to off before settling** — the optimistic state was
  cleared as soon as the write returned rather than when fresh data arrived.
- **PTZ presets added or renamed on the camera never reached HA** — they were fetched once
  and cached forever; they now refresh about every 5 minutes.

- **Night Vision Mode failed to set on C340 / C350 / C340i cameras** — newer firmware
  splits the setting in two: `pre_night_vision_mode` holds the writable preference, while
  `night_vision_mode` became a read-only status of which emitter is lit. VIGICam wrote and
  read the status field, so the camera rejected every change and the dropdown showed the
  wrong mode. It now detects `pre_night_vision_mode` and uses it where present, falling
  back to the old single-field behaviour on cameras without it.

  The status field could not have worked: `auto_ir`, `ir_always_on`, `off` and `custom`
  all report `inf_night_vision`, so four different selections were indistinguishable.

  The dropdown now offers the camera's own seven GUI modes, reduced to the four IR-side
  modes on models with no white LED (e.g. C340i). Thanks to @bcdaus for the report and for
  enumerating every mode across three cameras. (#78)
- **Spotlight light entity was broken the same way** on those cameras — turning it on or
  off wrote the read-only status field and was rejected. It now writes
  `pre_night_vision_mode` (`white_led_always_on` / `auto_ir`) on firmware that expects it.

- **`upload_audio` rejected Home Assistant media URLs and unconverted files** — the
  service now resolves `/media/local/` and `/local/` URLs to file paths and transcodes
  the source through ffmpeg to the 8 kHz mono WAV the camera requires, matching what
  `play_file` already did. Previously it uploaded the raw bytes untouched, so anything
  that was not already a conforming WAV failed on the camera.
- **Audio longer than 15 seconds failed instead of being trimmed** — clips are now cut
  to the camera's 15 s / 256 KB limit with a warning, rather than raising an error and
  playing nothing.

---

## [0.7.3] - 2026-08-28

### Fixed
- **RTSP streams failed when credentials contained special characters** — usernames
  and passwords are now percent-encoded before being placed in the RTSP URL. Previously
  a password containing `@`, `:`, `#`, `%`, `/` or `?` made Home Assistant parse the
  URL wrongly, giving `invalid port` or `404 Not Found` when starting the stream.
  Thanks to @tlazarski for the report and fix. (#80, #81)

---

## [0.7.2] - 2026-07-06

### Fixed
- **Driveway camera RTSP connection storm** — `async_camera_image()` opened a brand-new
  ffmpeg/RTSP connection to `stream2` on every single snapshot request (dashboard
  thumbnails, notification snapshots), with no caching or lock against overlapping
  calls. On a camera that only tolerates a handful of concurrent RTSP sessions, this
  routinely piled up alongside the live-view stream and pushed it past its limit,
  causing the camera to start rejecting connections (`429 Too Many Requests`) and the
  live view to fail entirely, including from the camera's own local web UI. Snapshot
  requests are now cached for 10 seconds and serialized behind a lock, so overlapping
  requests share one ffmpeg call instead of each opening a new connection.

---

## [0.7.1] - 2026-06-19

### Added
- **Stream quality option** — new toggle in Configure: "Use main stream (HD, stream1)". Off by default, which uses the sub-stream (stream2) for fast startup and smooth playback on Raspberry Pi and low-powered hardware. Enable for full HD resolution on more powerful hosts.
- Dashboard camera cards now show a live feed (not just a snapshot) when Camera View is set to **Live** in the card editor — documented in USAGE.md.

### Changed
- Default live stream is now stream2 (sub-stream) instead of stream1. Existing installs are unaffected — the option defaults to off, preserving the previous sub-stream behaviour. Users who were relying on stream1 can re-enable it via Configure.

---

## [0.7.0] - 2026-06-18

### Added
- **Target Tracking switch** (PTZ cameras only) — enables/disables the camera's auto-tracking feature, which pans and tilts to follow a detected subject.

---

## [0.6.2] - 2026-06-18

### Fixed
- Removed deprecated `homeassistant` key from `manifest.json` (rejected by hassfest validator).
- Sorted `manifest.json` keys to match required order: `domain`, `name`, then alphabetical.

### Added
- Hassfest validation workflow (`.github/workflows/hassfest.yaml`) for HA integration compliance checks.

---

## [0.6.1] - 2026-06-18

### Changed
- `smart_frame.py` renamed to `event_image.py`; internal function names updated to match
  (`fetch_latest_smart_frame` → `fetch_latest_event_image`, `get_smart_frames` →
  `get_event_images`). No user-visible entity changes.
- Configure dialog capability summary now shows "Event Image Capture" instead of
  "Smart Frame".

---

## [0.6.0] - 2026-06-18

### Added
- **Feature groups** — Options flow (Settings → Devices & Services → VIGICam → Configure)
  lets you enable or disable Camera Stream, Detection Events, and Image Controls per camera.
  Disabling a group removes its entities from the registry immediately.
- **Last Detection image entity** — updates on every detection event. Downloads a still
  from the SD card at the moment of the event if Event Image Capture is configured;
  otherwise falls back to a live RTSP grab. Exposes `source`, `event_label`, and
  `detection_zone` attributes.
- **Event Image Capture capability sensor** — binary sensor indicating whether the camera
  has an SD card partition formatted for image storage. Probed via
  `picture_total_space_accurate` in `hd_info` (verified against live cameras; cameras
  without image storage always return `0B`).
- **PTZ capability, OpenAPI capability, SD Card, and ONVIF Events** capability sensors —
  all five capability sensors appear in the Diagnostics section of each camera device page.
- **Spotlight light entity** — proper HA `light` entity with brightness control
  (0–255 mapped to camera's 1–4 scale). Replaces the old Spotlight Intensity number entity.
- **Privacy Mask switch** — toggle the camera's lens mask on/off.
- **Image controls** — optional tuning entities (brightness, contrast, saturation, WDR,
  HLC, flip, rotate, etc.) available when the Image Controls feature group is enabled.
- **Frigate integration awareness** — detects Frigate at the same IP and suggests which
  feature groups to disable.
- **Entity removal confirmation step** — options flow lists active entities that will be
  removed when a feature group is disabled, so changes aren't accidental.
- **`detection_zone` attribute** on detection binary sensors and the Last Detection image
  entity — identifies which configured zone fired (e.g. `Area1`, `Line1`).
- **OpenAPI detection sensors** (require OpenAPI enabled in camera settings): Vehicle
  Detected, Audio Anomaly, Loitering, Scene Change, Object Left or Taken, Area Entry,
  Area Exit.
- **SD card sensors** (require OpenAPI): Recording Duration, Oldest Recording, Record
  Capacity Remaining, Video Space Free.
- **Uptime** sensor (require OpenAPI) — hours since last camera reboot.
- **PTZ services**: `vigicam.ptz_move_to` (absolute position), `vigicam.ptz_save_preset`,
  `vigicam.ptz_delete_preset`.
- **HACS Action workflow** (`.github/workflows/validate.yaml`) — validates the repository
  against HACS requirements daily and on every push/PR.

### Changed
- `source` attribute on the Last Detection image entity: `"smart_frame"` → `"event_capture"`.
  Update any automations that check this value.
- `smart_frame_label` attribute renamed to `event_label`. Update any automations that
  reference this attribute.
- **"Smart Frame Capture" capability sensor renamed to "Event Image Capture"**
  (`cap_smart_frame` → `cap_event_capture`). Existing installations: delete the old entity
  from the entity registry.
- PTZ preset select entity tracks last-selected preset in HA (camera has no position API).
- Entity naming uses alphabetical prefixes — Alarm, Detection, PTZ clusters in device view.

### Fixed
- Camera dashboard thumbnails work on HA 2026.x+ (replaced removed `FFmpegManager.get_image`).
- SSL certificate errors on cameras using TP-Link internal CA (e.g. VIGI C320I).
- Smart Detection and Line Crossing sensors now show "Clear / Detected" not "Off / On".
- RTSP credentials redacted in log output if a snapshot grab fails.

---

## [0.6.0b13] - 2026-06-18

### Fixed
- **Event Image Capture sensor still false positive on VIGI C540V** — `get_picture_list`
  also returns error_code 0 on both cameras (like `get_media_list`), so the previous fix
  did not help. The probe now reads `picture_total_space_accurate` from `harddisk_manage`
  `hd_info` instead. Cameras with a split SD card partition return a non-zero byte count
  (e.g. `3221225472B` on the InSight S245); cameras without image storage return `0B`
  (VIGI C540V). Verified against live cameras before release.

---

## [0.6.0b12] - 2026-06-18

### Fixed
- **Event Image Capture sensor false positive on VIGI C540V** — the startup probe used
  `get_media_list(media_type=2)`, which both cameras accept regardless of whether SD card
  capture is supported. Switched to `get_picture_list(media_type=2)`, which backs the
  "Capture Playback" submenu in the VIGI app. Cameras without a split SD card partition
  (e.g. VIGI C540V) do not have this submenu and return an error on this call, so the
  sensor now correctly shows Off on those cameras.

---

## [0.6.0b11] - 2026-06-18

### Added
- **Capability diagnostic sensors** — full section in USAGE.md documenting all five
  sensors (PTZ, OpenAPI, Event Image Capture, SD Card, ONVIF Events) with automation
  examples.
- **Event image capture setup guide** in USAGE.md — step-by-step instructions:
  Storage → Capture Management → Event-triggered capture; Storage → Storage Management
  → Capture Capacity slider + disk format; Event → Smart Event → Upload Capture.
  Includes a note clarifying that the VIGI app's "Smart Frame" setting is a separate
  feature (live-view bounding box overlay) and does not need to be enabled for SD card
  image capture to work.
- **`detection_zone` attribute** documentation added to the Binary Sensors and Last
  Detection sections in USAGE.md.
- **Image history guidance** in USAGE.md — explains VIGI app Capture Playback as the
  right tool for reviewing past events; covers Gallery Card + automation approach for
  users who want a HA-based snapshot archive.

### Changed
- **"Smart Frame Capture" capability sensor renamed to "Event Image Capture"**
  (`cap_smart_frame` → `cap_event_capture`). "Smart Frame" is a VIGI app display
  feature (bounding box overlay on the live feed) unrelated to saving images to SD card.
  The sensor now accurately describes what it detects: whether the camera supports
  saving a full-frame still to SD card at the moment of each detection event.
  Existing installations will see a new entity; the old `cap_smart_frame` entity can be
  removed from the entity registry.
- `source` attribute on the Last Detection image entity renamed from `"smart_frame"` to
  `"event_capture"`. Update any automations that check this value.
- `smart_frame_label` attribute on the Last Detection image entity renamed to
  `event_label`. Update any automations that reference this attribute.

---

## [0.6.0b10] - 2026-06-18

### Added
- **Capability diagnostic sensors** — four binary sensor entities now appear in the
  Diagnostics section of every camera device page:
  - **PTZ** — on if pan/tilt/zoom was detected at startup
  - **OpenAPI** — on if the OpenAPI endpoint is reachable
  - **Event Image Capture** — on if the camera supports saving event images to SD card
  - **SD Card** — on/off updated live as the card is inserted or removed
  - **ONVIF Events** — on while the ONVIF pull-point subscription is active; goes off if the subscription drops or detection events are disabled

  These are automation-friendly: use them as conditions to write automations that
  adapt to whichever cameras have PTZ, or to check at a glance what the integration
  detected on a given camera.

---

## [0.6.0b9] - 2026-06-18

### Added
- **Last Detection image entity** — when a detection event fires, the integration
  grabs an image and stores it as a `Last Detection` entity on the device. On cameras
  with Smart Frame enabled (and an SD card), it downloads the AI-cropped Smart Frame.
  On cameras without Smart Frame (e.g. VIGI C540V), it falls back to capturing a still
  from the live RTSP stream two seconds after the event arrives.
- **`detection_zone` attribute on detection binary sensors** — when the camera's ONVIF
  event identifies which detection zone triggered (e.g. `Area1`, `Line1`), that name is
  now exposed as a `detection_zone` attribute on the binary sensor and the Last Detection
  image entity. Use this in automations to distinguish `Area1` from `Area2` on the same
  camera.

### Fixed
- **`DETECTION_EVENT_SUFFIXES` mismatch** — event-driven binary sensors use unique-ID
  suffixes like `event_person`, `event_motion`, etc., but the cleanup set contained the
  bare keys (`person`, `motion`). The mismatch meant disabling Detection Events did not
  remove stale entities from the registry. Corrected to use the actual suffixes.

---

## [0.6.0b8] - 2026-06-18

### Fixed
- Capability summary now appears as hint text **below the Camera Stream toggle** instead
  of in the step description. The step description is not rendered by all HA frontend
  versions; `data_description` (toggle hint text) always renders.
- Frigate note moved into the hint text below the Detection Events toggle.
- Capability line is now compact and single-line:
  `SD card ✓  ·  PTZ ✗  ·  OpenAPI ✓  ·  Smart Frame ✓  ·  Frigate ✗`

---

## [0.6.0b7] - 2026-06-18

### Added
- **Entity removal confirmation step** — when disabling a feature group would remove
  entities that are currently active in HA, the options flow now shows a confirmation
  screen listing those entities before saving. Closing the dialog without submitting
  cancels the change. Entities that are disabled (never individually enabled) are
  removed silently without a prompt.

---

## [0.6.0b6] - 2026-06-18

### Added
- **Capability summary in Configure dialog** — the options flow now shows a
  ✓/✗ list of what was detected at startup: SD card, PTZ controls, OpenAPI,
  Smart Frame capture, and Frigate integration. Useful for confirming the
  integration found a feature, or spotting why an expected feature is missing.
- **Frigate auto-defaults** — when Frigate is detected and the camera has never
  been configured via the options flow before, Camera Stream and Detection Events
  are pre-set to **off** in the dialog to avoid duplicate entities. The user can
  override before saving.

---

## [0.6.0b5] - 2026-06-18

### Added
- **`docs/FRIGATE_SETUP.md`** — step-by-step guide for running VIGICam alongside
  Frigate: recommended architecture, which feature groups to disable, automation
  examples combining both integrations.
- **`docs/MOVING_TO_FRIGATE.md`** — migration checklist for existing standalone
  VIGICam users adding Frigate: what changes, how to update automations, how to
  reverse the change.
- **`docs/USAGE.md` additions:**
  - Feature Groups section — explains the three feature groups, how to configure
    them, and the Repairs notifications.
  - Spotlight light entity — replaces the removed Spotlight Intensity number entity.
  - Privacy Mask switch — blanks the camera feed on demand; includes automation example.
  - Image Controls section — full reference for all image tuning numbers, switches,
    and selects added in v0.6.0b3.

---

## [0.6.0b4] - 2026-06-18

### Added
- **Frigate integration awareness** — VIGICam now detects whether Frigate has a
  camera configured at the same IP address. When detected:
  - The Options flow shows an advisory note suggesting you disable Camera Stream
    and Detection Events to avoid duplicate entities.
  - A `has_frigate` flag is stored in entry data for future features.
- **Frigate gone repair notice** — if VIGICam was previously detected alongside
  Frigate but Frigate is no longer present (removed or reconfigured), a Repairs
  notification appears in HA's Problems section, guiding you to re-enable Camera
  Stream and Detection Events.

### Changed
- Frigate detection logic extracted into its own `frigate.py` module (was an
  inline function in `config_flow.py`). Covers both modern Frigate config entries
  and older builds that embed the camera URL in entity unique IDs.

---

## [0.6.0b3] - 2026-06-18

### Added
- **Image controls** — optional camera tuning entities available when the
  Image Controls feature group is enabled in the integration options. All are
  in the Configuration entity category and hidden by default (enable
  individually from the entity settings gear):
  - **Numbers:** Image Brightness, Contrast, Saturation, Chroma, Sharpness,
    WDR Gain, Exposure Gain (all 0–100 sliders)
  - **Selects:** Flip, Rotate, Flicker (50/60 Hz), White Balance,
    Exposure Type
  - **Switches:** WDR, HLC, Dehaze, EIS, Auto Exposure Anti-flicker,
    Backlight Compensation, Lens Distortion Correction, Full Colour People
    Enhance, Full Colour Vehicle Enhance
- **Privacy Mask switch** — toggle the camera's lens mask (screen blackout)
  on/off. Appears automatically when the camera supports it; always visible
  regardless of the Image Controls feature group setting.
- `image_common` and `lens_mask` are now fetched every coordinator poll cycle
  so all new entities stay up to date.

---

## [0.6.0b2] - 2026-06-18

### Added
- **Spotlight light entity** — the camera spotlight is now a proper HA `light`
  entity with brightness control, replacing the separate Spotlight Intensity
  number entity. Use it in automations with `light.turn_on(brightness=200)`,
  include it in scenes, and control it from the default light card on dashboards.
  Brightness maps the camera's 1–4 internal scale to HA's 0–255 range.

### Removed
- **Spotlight Intensity** number entity — superseded by the spotlight light
  entity's brightness control. Existing automations using the number entity
  should be updated to use `light.turn_on` with `brightness:` instead.
  The entity is removed from the registry automatically on first load.

---

## [0.6.0b1] - 2026-06-18

### Added
- **Feature groups** — new Options flow (Settings → Devices & Services → VIGICam → Configure)
  lets you enable or disable three feature groups per camera:
  - **Camera stream** (on by default) — the RTSP live-feed entity. Disable when Frigate
    provides the stream.
  - **Detection events** (on by default) — motion/person/intrusion binary sensors and
    ONVIF/OpenAPI event subscriptions. Disable when Frigate handles detection.
  - **Image controls** (off by default) — camera tuning entities added in a later release;
    toggle on here when ready.
- **Automatic entity cleanup** — when a feature group is turned off, any entities that
  belonged to it are removed from the entity registry immediately on reload. No stale
  unavailable stubs left behind.
- **SD card removal notification** — if the SD card is removed while HA is running, a
  notice appears in Settings → System → Repairs explaining what happened. Dismiss it to
  keep the entities (e.g. card temporarily removed); it clears automatically when the card
  is reinserted and the integration reloads.
- **Frigate awareness** — the Options flow detects whether Frigate has a camera at the
  same IP and shows a contextual note recommending which feature groups to disable.
- `light` platform stub added (Phase 2 will introduce the spotlight light entity).

### Changed
- README rewritten — new intro selling VIGI/InSight hardware, two-path setup explanation
  (standalone vs Frigate), and a "Why VIGI" section covering PoE, business-spec build
  quality, InSight line, and on-device AI.
- OpenAPI event stream now logs the full raw event payload at DEBUG level, making it
  easier to inspect what the camera sends when zone-based detection fires.

---

## [0.5.0b8] - 2026-06-17

### Fixed
- **Firmware Version** sensor now consistently appears in the Diagnostics
  section when enabled. Previously it had no entity category, so it appeared
  under Information/Sensors on one camera and was invisible on another.
  Still hidden by default — enable via the entity settings gear.

---

## [0.5.0b7] - 2026-06-17

### Fixed
- **Detection Person** and **Detection Vehicle** switches showed wrong state on
  cameras where smart detection is configured via the camera web UI or OpenAPI.
  The camera web UI writes smart detection state through OpenAPI; the JSON API
  `people_enabled` / `vehicle_enabled` fields are legacy and not kept in sync.
  When OpenAPI is available, these switches now read from
  `getPeopleDetectionSwitch` / `getVehicleDetectionSwitch` and write via
  `setPeopleDetectionSwitch` / `setVehicleDetectionSwitch`.
- OpenAPI is now probed before the first coordinator refresh so smart-detection
  state is already correct when HA entities are created on startup.

---

## [0.5.0b6] - 2026-06-17

### Fixed
- PTZ Preset dropdown always showed "unknown" — the camera has no API to report
  its current position, so the dropdown now tracks the last preset selected from
  HA. Selecting from the dropdown, calling `vigicam.goto_preset`, or using button
  jogs / `vigicam.ptz` / `vigicam.ptz_move_to` all update the dropdown correctly.
  State resets to unknown on HA restart (camera may have been moved externally).

---

## [0.5.0b5] - 2026-06-17

### Fixed
- OpenAPI SD card sensors (Recording Duration, Oldest Recording, Record Capacity
  Remaining, Video Space Free) and Uptime sensor all reported "unknown" — the
  coordinator was storing the full raw API response instead of unwrapping the
  inner `result` dict. Sensors now report correct values.
- With loop recording enabled and the video partition full, Record Capacity
  Remaining and Video Space Free correctly report `0`.

### Changed
- **USAGE.md** fully updated for v0.5.0: new "OpenAPI — unlocking additional
  sensors" setup section, automation examples for every binary sensor (all ONVIF
  and all 7 OpenAPI sensors), examples for every service, SD card sensor
  descriptions updated with NVR note and loop-recording behaviour.

---

## [0.5.0b4] - 2026-06-17

### Added
- **`vigicam.ptz_move_to`** service — move the camera to an absolute pan/tilt/zoom
  position (pan and tilt: -1.0 to 1.0, zoom: -1.0 to 1.0). Requires PTZ camera + OpenAPI.
- **`vigicam.ptz_save_preset`** service — save the camera's current position as a named
  preset (slot 1–8). If no slot `id` is given, the first unused slot is chosen automatically.
  Requires PTZ camera + OpenAPI.
- **`vigicam.ptz_delete_preset`** service — delete a preset by name.
  Requires PTZ camera + OpenAPI.
- PTZ Preset select entity refreshes automatically after save/delete (on next 30s poll).

### Notes
- The camera does not expose a current position API — no position sensor is possible.
  Use presets to track meaningful positions via the PTZ Preset select entity.

---

## [0.5.0b3] - 2026-06-17

### Added
- **SD Card Recording Duration** sensor — total hours of video stored on the SD card
  (requires OpenAPI + SD card present).
- **SD Card Oldest Recording** sensor — datetime of the earliest stored clip
  (requires OpenAPI + SD card present).
- **SD Card Record Capacity Remaining** sensor — hours of recording space left
  (diagnostic, requires OpenAPI + SD card present).
- **SD Card Video Space Free** sensor — GB of video storage free
  (diagnostic, requires OpenAPI + SD card present).
- **Uptime** sensor — hours since last camera reboot (diagnostic, hidden by default,
  requires OpenAPI).
- Coordinator now polls `getSdCardStatus` and `getDeviceStatus` via OpenAPI on every
  30s refresh cycle when OpenAPI is available.

---

## [0.5.0b2] - 2026-06-17

### Added
- **Vehicle Detected** binary sensor — fires on vehicle detection events via OpenAPI
  subscribeMsg (previously only available as part of the "Smart Detection" catch-all).
- **Audio Anomaly** binary sensor — fires on sound anomaly detection events.
- **Loitering** binary sensor — fires when loitering is detected (InSight S245 only).
- **Scene Change** binary sensor — fires when the camera scene changes unexpectedly
  (InSight S245 only).
- **Object Left or Taken** binary sensor — fires on abandoned/removed object events.
- **Area Entry** / **Area Exit** binary sensors — fire on configured area crossing events.
- All 7 sensors require OpenAPI to be enabled in camera settings; they appear automatically
  when `has_openapi=True`. Smart Detection (ONVIF) continues as a catch-all fallback.
- The integration enables `msg_push_enabled` for each detection type on first connect so
  events are guaranteed to fire via subscribeMsg.

---

## [0.5.0b1] - 2026-06-17

### Added
- **OpenAPI client** (`openapi.py`) — connects to the TP-Link IPC OpenAPI on port 20443
  using the two-step SHA-256 `doAuth` flow, with a 25-minute stok cache and automatic
  re-authentication. Lays the groundwork for Vehicle Detection, Audio Anomaly, and other
  split detection sensors (coming in v0.5.0b2).
- **OpenAPI feature detection** — at startup the integration probes port 20443; if
  available, `has_openapi=True` is set and the OpenAPI client is activated. If not
  available, an INFO log message explains how to enable it in the camera settings.
  The coordinator re-checks every 5 minutes so the flag activates without a restart if
  the user enables OpenAPI later.
- **SD card detection** (`has_sd_card`) — at startup the integration checks whether a
  usable SD card is present (status `normal` or `full`). SD card sensors (Used %, Total,
  Free, Status) are now only registered when an SD card is detected, keeping the device
  page clean for cameras on NVR-only storage.

---

## [0.4.0] - 2026-06-17

### Added
- **Last Detection image entity** (`image.<camera>_last_detection`) — updates automatically on every detection event (intrusion, line crossing, motion, person detected, smart detection). On cameras with Smart Frame support, downloads the AI-cropped Smart Frame from the SD card via WebSocket; on cameras without Smart Frame support (e.g. VIGI C540V), falls back to grabbing a still from the live RTSP stream. The `source` attribute indicates which method was used (`smart_frame` / `rtsp_snapshot`). Smart Frame images also expose `smart_frame_label` and `file_id` attributes.
- Smart Frame support is now detected automatically at startup — no manual configuration needed.

### Fixed
- Camera dashboard thumbnails were broken in recent HA versions — `FFmpegManager.get_image` no longer exists. Replaced with `asyncio.create_subprocess_exec` throughout.
- Setup failed with SSL certificate errors on cameras using the TP-Link internal CA (e.g. VIGI C320I). Two-stage fix: SSL errors now propagate unwrapped from `api.py` so the config flow's no-verify fallback session can run correctly.
- Config flow had no logger — all setup failures were silently swallowed with no debug output. Errors are now logged at debug level with full exception detail.

---

## [0.4.0b7] - 2026-06-17

### Added
- Last Detection image entity now works on cameras without Smart Frame support (e.g. VIGI C540V). When Smart Frame capture is unavailable, the entity falls back to grabbing a still from the live RTSP stream (stream1) via ffmpeg on any detection event — intrusion, line crossing, motion, person detected, or smart detection. The `source` attribute on the entity indicates `"smart_frame"` or `"rtsp_snapshot"` so you can tell which method was used.

---

## [0.4.0b6] - 2026-06-17

### Fixed
- Setup still fails with SSL error on cameras using the TP-Link internal CA (e.g. VIGI C320I). Root cause identified: `api.py`'s `_post` method was catching `ClientConnectorCertificateError` as a generic `aiohttp.ClientError` and wrapping it in `VIGIError`, so the config flow's SSL-fallback branch never ran. SSL errors now propagate unwrapped from `_post`, allowing Attempt 2 (no-verify session) to execute correctly.

---

## [0.4.0b5] - 2026-06-17

### Fixed
- Setup fails with SSL certificate error on cameras using the TP-Link internal CA (CN=TPRI-CA / CN=TPRI-DEVICE), including the VIGI C320I. The SSL fallback in the config flow was using `async_create_clientsession(verify_ssl=False)` which is unreliable across HA/aiohttp versions. Attempt 2 now uses `session=None` so `VIGICamera` creates its own session with an explicit no-verify SSL context — the same approach used successfully in the rest of the integration.

---

## [0.4.0b4] - 2026-06-17

### Fixed
- Config flow had no logger — connection failures during setup were silently swallowed with no debug output. Errors during `cannot_connect` and `invalid_auth` are now logged at debug level with full exception detail, making it possible to diagnose setup failures on unsupported or different-firmware cameras.

---

## [0.4.0b3] - 2026-06-17

### Added
- Smart Frame support is now detected automatically at startup. Cameras that do not support Smart Frame image capture (e.g. VIGI C540V) will not show the Last Detection image entity. Mirrors the existing PTZ capability detection pattern.

### Changed
- Documented Smart Frame model limitation in `docs/USAGE.md` — the entity will simply be absent on unsupported cameras rather than showing as unavailable.

---

## [0.4.0b2] - 2026-06-16

### Fixed
- Camera dashboard thumbnail was broken — `FFmpegManager.get_image` no longer exists in current HA versions. Replaced with `asyncio.create_subprocess_exec` (same pattern as Smart Frame downloads). Restores stream2 for low-bitrate dashboard thumbnails; stream1 remains the live view source.

### Added
- Documented the Last Detection image entity requirements in `docs/USAGE.md` (Smart Frame capture must be enabled; SD card must be formatted for image storage).

---

## [0.4.0b1] - 2026-06-16

### Added
- **Last Detection image entity** (`image.<camera>_last_detection`) — downloads the most
  recent AI-cropped Smart Frame from the camera's SD card via WebSocket
  (`wss://<ip>:8443/stream`) each time an ONVIF detection event fires. Shows the detected
  object as cropped by the camera's on-device AI, not a raw stream grab.
  Exposes `detection_type` (ONVIF trigger: `"person"`, `"smart_detection"`, etc.) and
  `smart_frame_label` (`"Person"`, `"Smart Detection"`, etc.) as state attributes.
  Requires Smart Frame capture enabled in camera settings (Event → Smart Frame) and an
  SD card inserted; image is unchanged if either is unavailable.
- Added `docs/camera_api_research.md` — local API research notes covering the JSON API,
  ONVIF, RTSP replay, Smart Frame WebSocket protocol, and SD recording behaviour.

---

## [0.3.26] - 2026-06-16

### Fixed
- **Smart Detection and Line Crossing sensors showed "Off" / "On"** instead of "Clear" /
  "Detected". Added `device_class=BinarySensorDeviceClass.MOTION` to both — consistent
  with Motion, Person, Tamper, and Intrusion which already had the correct device class.

### Docs
- Added a note to Smart Detection in USAGE.md clarifying that vehicle detection fires
  this sensor (not a separate entity) — the Detection Vehicle switch only enables the
  feature on camera; the ONVIF event topic is shared across all smart detection types.

---

## [0.3.25] - 2026-06-15

### Fixed
- **RTSP credentials redacted in logs** — if a snapshot grab fails, the error is now
  logged with the password replaced by `***` so credentials cannot appear in the HA log.
  The RTSP URL with credentials is only held in memory and never written to any log output.

---

## [0.3.24] - 2026-06-15

### Performance
- **Sub-stream thumbnails** — dashboard card previews and history snapshots now grab a
  frame from `stream2` (sub-stream, low bitrate) instead of `stream1` (HD). The live
  view when tapping the card still uses the full HD stream1. Significantly reduces CPU
  load on the HA host for thumbnail requests, especially on Raspberry Pi.

---

## [0.3.23] - 2026-06-15

### Added
- **`times` and `pause` inputs in the announce blueprint** (`camera_announce.yaml`) —
  Repeat count (default 1, max 50) and Pause between repeats (default 1 s) added to
  the VIGI Camera — Speak on Trigger blueprint.
- **New blueprint: VIGI Camera — Play Audio File on Trigger** (`camera_play_file.yaml`) —
  trigger-based automation to play a pre-recorded file from the HA media browser, a
  `www/` URL, a file path, or an external URL. Includes slot, repeat count, and pause
  inputs with guidance on getting the media browser URL.

---

## [0.3.22] - 2026-06-15

### Added
- **Device name suggestion during setup** — config flow now has a second step after
  credentials are validated. The camera's configured name (`dev_name` / `alias`,
  URL-decoded) is pre-filled so users can confirm or change it before the entry is
  created. Existing entries are unaffected.
- **MAC Address diagnostic sensor** — shows the camera's MAC address. Hidden by default;
  enable from entity settings. No extra API calls — pulled from the existing `device_info`
  poll.

---

## [0.3.21] - 2026-06-15

### Fixed
- **`times` parameter ignored in `play_file` and `speak`** — `play_audio` was sleeping
  only `pause` seconds (default 1 s) between plays. If the clip was longer than `pause`,
  the next `test_audio` fired while the camera was still playing, and the camera dropped
  it. Fix: `play_audio` now accepts `audio_duration` (calculated from WAV size) and sleeps
  for `audio_duration + pause` between plays, ensuring the clip always finishes first.
  `vigicam.play_audio` (existing slot, unknown duration) falls back to `pause`-only.

---

## [0.3.20] - 2026-06-15

### Fixed
- **`vigicam.play_file` "No such file" on HA OS** — HA OS mounts the media directory at
  `/media/` (a separate partition), not `/config/media/`. Path resolution now uses
  `hass.config.media_dirs.get("local")` which returns the correct base path per
  installation type. Fallback to `config_dir/media/` for Container/Core/Supervised.

---

## [0.3.19] - 2026-06-15

### Fixed
- **`vigicam.play_file` 401 Unauthorized on HA media browser URLs** — HA's `/media/local/`
  endpoint requires authentication that the shared aiohttp session does not carry. URLs
  matching `/media/local/` or `/local/` are now automatically resolved to their equivalent
  file paths on the HA host before fetching, avoiding the auth requirement entirely.
  External URLs are unaffected.

### Added
- **HACS brand icon** — added `custom_components/vigicam/brand/icon.png` (wall-mounted
  CCTV camera). HA 2026.3+ changed icon delivery for custom integrations to a `brand/`
  subdirectory inside the integration folder.

---

## [0.3.18] - 2026-06-15

### Added
- **`vigicam.play_file` service** — fetch any audio file (HTTP URL or absolute path on the
  HA host), convert to 8 kHz mono WAV via ffmpeg, upload to a camera slot, and play it.
  Accepts any format ffmpeg supports. Same 15 s / 256 KB limit as `vigicam.speak`.
  Files in `/config/www/` are reachable as `http://<ha-ip>:8123/local/filename`.
- **`times` and `pause` parameters** added to `vigicam.speak` and `vigicam.play_file` —
  repeat the audio N times with a configurable gap. Range 1–50 (matches camera UI range).
  Note: "Alarm Sound Repetitions" entity controls the alarm trigger button only; use
  `times` in the service call to repeat `speak`/`play_file` announcements.

---

## [0.3.17] - 2026-06-15

### Fixed
- **`vigicam.speak` ffmpeg conversion failing** — `pipe:1` output path was accidentally
  dropped when switching to `-f s16le` in 0.3.16. ffmpeg had no output destination and
  exited with an error before producing any PCM data.

---

## [0.3.16] - 2026-06-15

### Fixed
- **`vigicam.speak` upload rejected (-67306) — root cause fixed.** ffmpeg writing WAV to
  stdout (pipe) cannot seek back to fill in the correct RIFF/data chunk sizes, leaving a
  `0x7FFFFFFF` placeholder that the camera's strict header parser rejects. Fix: output raw
  PCM (`-f s16le`, no header) from ffmpeg and construct the WAV header in Python with the
  exact data size. The codec reverts to `pcm_s16le` 8 kHz mono which is confirmed to work.

---

## [0.3.15] - 2026-06-15

### Fixed
- **`vigicam.speak` upload rejected (-67306)** — switched ffmpeg codec from `pcm_s16le`
  (16-bit linear PCM) to `pcm_mulaw` (G.711 μ-law). IP cameras typically use μ-law as
  their native audio format for alert sounds; 16-bit PCM is rejected at the codec level.

---

## [0.3.14] - 2026-06-15

### Fixed
- **`vigicam.speak` upload rejected (-67306)** — ffmpeg now passes `-map_metadata -1` and
  `-fflags +bitexact` to produce a minimal WAV without extra metadata chunks that the camera
  firmware rejects.
- **Speak: delete slot before uploading** — clears the slot first to avoid rejection when the
  camera treats an already-occupied slot as immutable.

---

## [0.3.13] - 2026-06-15

### Fixed
- `hass.config.version` does not exist in HA 2026.x — replaced with `homeassistant.__version__`.
  This crash was preventing the TTS diagnostic log from printing, masking the root cause.
- Added approach 4: entity_components lookup (HA 2025.x+ entity-based TTS architecture).
- Added approach 5: brute-force scan of all hass.data values for any object with
  `async_get_tts_audio`, as a last resort that works regardless of storage key.
- Diagnostic error log now reliably prints the TTS-related `hass.data` keys so the
  correct access method can be identified if all else fails.

---

## [0.3.12] - 2026-06-15

### Fixed
- **`vigicam.speak` TTS lookup** — import `DATA_TTS_MANAGER` directly from HA so the
  correct `hass.data` key is used regardless of which version renamed it. Added a
  module-level `async_get_tts_audio` fallback (HA 2024.10+ public API). If all three
  approaches fail, the error log now includes the actual TTS-related `hass.data` keys
  present so the correct approach can be identified.

---

## [0.3.11] - 2026-06-15

### Fixed
- **`vigicam.speak` not working** — `tts.get_tts_audio` action is not registered in HA 2025.x+.
  The service now uses the internal TTS manager (`hass.data["tts_manager"]`) directly, which
  is available in all HA 2024.6+ versions and works with any configured TTS engine (Piper,
  Nabu Casa Cloud, etc.). `tts.get_tts_audio` is kept as a fallback for older builds.
- **Alarm Sound Repetitions** max value corrected from 10 → 50 (matches camera web UI range).

---

## [0.3.10] - 2026-06-15

### Fixed
- Blueprint (`camera_announce.yaml`) rejected by HA with "extra keys not allowed" — removed
  invalid `example:` key from the `message` input (not a valid blueprint input field).

---

## [0.3.9] - 2026-06-15

### Added
- **`vigicam.speak` service** — full TTS-to-camera pipeline in one service call.
  Accepts a text message, generates TTS audio via `tts.get_tts_audio`, converts to
  8 kHz mono WAV via ffmpeg (guaranteeing camera compatibility regardless of TTS engine
  output format/bitrate), uploads to the camera, and plays it. Requires HA 2024.6+.
- **Blueprint updated** (`blueprints/automation/vigicam/camera_announce.yaml`) — now uses
  `vigicam.speak` directly. Configure: trigger + camera + message template + TTS engine +
  language. The message field is a template selector so trigger data can be included.

### Notes
- `vigicam.speak` uses `tts.get_tts_audio` (HA 2024.6+, `return_response=True`).
  On older HA the service will log a clear error pointing to the version requirement.
- ffmpeg conversion uses the binary from HA's ffmpeg manager (`ffmpeg` dependency already
  declared in manifest). All TTS engine outputs (MP3, OGG, WAV at any rate) are resampled
  to 8 kHz mono PCM WAV, which is always within the camera's format limits.
- If the converted WAV exceeds 256 KB (about 15 seconds of speech at 8 kHz), the service
  logs an error asking you to shorten the message.

---

## [0.3.8] - 2026-06-15

### Added
- **`vigicam.delete_audio` service** — delete a custom audio slot (101, 102, or 103) from
  the camera. Safe to call on an already-empty slot (camera returns success).
- **`Alarm Sound Repetitions` number entity** — controls how many times the alarm sound
  plays per trigger (was only configurable via the camera web UI). Range 1–10.
  This is what controls the "10 second loop" behaviour of the Alarm Trigger button.
- **`vigicam.play_audio` now supports `times` and `pause` parameters** — repeat the audio
  N times with a configurable gap between plays (default 1s). Useful for announcements
  that should be heard twice.
- **Blueprint: VIGI Camera — Announce on Trigger** (`blueprints/automation/vigicam/camera_announce.yaml`) —
  importable automation blueprint. Configure a trigger + camera + slot; the automation
  plays the pre-uploaded audio when the trigger fires. Repeat count configurable.

### Notes
- Custom audio behaviour summary: `play_audio` / `test_audio` plays a slot once (or N times
  with pause). The Alarm Trigger button uses `manual_msg_alarm` which loops the configured
  alarm type based on `sound_alarm_times` — that is now the Alarm Sound Repetitions entity.
  These are two separate playback paths with different use cases.
- 3 custom slots (101–103). Listing slots is not supported on tested firmware (-40106) but
  upload, play, and delete all work. Overwriting is safe — just re-upload to the same slot.
- Blueprint uses `tts.speak` trigger selector requiring HA 2024.6+.

---

## [0.3.7] - 2026-06-15

### Added
- **`vigicam.upload_audio` service** — uploads an audio file (via URL) to a custom slot on
  the camera (slots 101, 102, or 103). Set `play: true` to play immediately after upload.
  Supported formats: WAV mono 8 kHz ≤15 s ≤256 KB; MP3 mono ≤15 s ≤128 KB ≤64 kbps.
- **`vigicam.play_audio` service** — plays any audio slot through the camera speaker.
  Built-in: slot 0 = Alarm Tone, slot 1 = Ring Tone. Custom: slots 101–103 (uploaded first).

### Notes
- Upload is a two-step API sequence discovered from the camera's web UI JavaScript:
  `DO system/upload_usr_def_audio` to acquire an upload URL, then multipart POST to it.
- TTS workflow: generate TTS audio in HA → use the TTS proxy URL as `url` in
  `vigicam.upload_audio` → camera plays the spoken message through its speaker.
- The camera converts uploaded audio internally; download size may differ from upload size.
- `get usr_def_audio_alarm/usr_def_audio` returns -40106 on tested firmware (listing not
  supported), but upload and playback both work fine.

---

## [0.3.6] - 2026-06-15

### Added
- **Alarm Trigger button** — press to fire the camera's configured alarm sound immediately
  (plays for 10 seconds then auto-stops; works regardless of whether the master Alarm
  switch is on — this is a manual test/trigger, not detection-linked).
- **Alarm Stop button** — press to cancel an in-progress alarm trigger early.

### Notes
- Trigger uses `msg_alarm.manual_msg_alarm {action: start/stop}`, discovered in the
  camera's web UI JavaScript source. The 10-second countdown matches the camera's
  built-in behaviour; calling stop cancels it at any point.
- Sound type (Alarm Tone / Ring Tone / Custom) is whatever is configured in the camera's
  web UI under Active Defence → Sound Alarm. Changing that setting changes what plays
  when the button is pressed.
- Both buttons appear for any camera that reports alarm support (not PTZ-only).

---

## [0.3.5] - 2026-06-15

### Changed
- **Entity name grouping** — related entities now sort together alphabetically in the HA
  device view:
  - Detection switches renamed with `Detection` prefix: `Detection Motion`, `Detection Person`,
    `Detection Tamper`, `Detection Vehicle` (were `Motion Detection` etc.)
  - Alarm switches renamed with `Alarm` prefix: `Alarm Light`, `Alarm Sound`
    (were `Light Alarm`, `Sound Alarm`); `Alarm` unchanged.
  - PTZ jog buttons renamed with `PTZ` prefix: `PTZ Pan Left`, `PTZ Pan Right`,
    `PTZ Tilt Up`, `PTZ Tilt Down`, `PTZ Zoom In`, `PTZ Zoom Out` (were `Pan Left` etc.)
  - Result: Controls section shows three clear clusters — Alarm (A), Detection (D), and
    PTZ (PT) — instead of being scattered across the alphabet.

### Notes
- Display names change; existing entity IDs in the HA registry are preserved for
  existing installations (HA stores entity IDs by `unique_id`, not by name). New
  installations will get entity IDs matching the new names.

---

## [0.3.4] - 2026-06-15

### Added
- **ONVIF PTZ services** — three new HA services for PTZ cameras:
  - `vigicam.ptz` — continuous move in a direction (`left/right/up/down/zoom_in/zoom_out`)
    with configurable `speed` (0.0–1.0) and optional `duration` (auto-stops after N seconds).
    If no duration is given, call `vigicam.ptz_stop` to stop.
  - `vigicam.ptz_stop` — stop all camera movement immediately.
  - `vigicam.goto_preset` — move to a named preset by name (e.g. `"Front Gate"`);
    cleaner alternative to `select.select_option` for automations with many presets.
- **PTZ direction buttons** — six button entities per PTZ camera (Pan Left/Right, Tilt
  Up/Down, Zoom In/Out) that each jog the camera for 1 second then stop. Useful for
  dashboard control cards; for custom durations use the `vigicam.ptz` service.

### Changed
- Per-preset "Go to {name}" buttons removed — they never worked (bug fixed in 0.3.3)
  and don't scale to cameras with many presets. Use the **PTZ Preset select entity** or
  the new `vigicam.goto_preset` service for preset navigation.

### Notes
- ONVIF PTZ uses `profile_1` (mainStream). All tested VIGI firmware versions use this
  token; it is not configurable per-camera currently.
- Continuous move does not time out on the camera side — always call `ptz_stop` (or
  use the `duration` parameter) to prevent runaway movement.

---

## [0.3.3] - 2026-06-15

### Fixed
- **PTZ preset buttons and select never created** — `get_presets()` read field names
  `pan/tilt/zoom` but the camera API returns `position_pan/position_tilt/position_zoom`.
  The IndexError was swallowed by the except clause, so `get_presets()` always returned
  `[]`, causing `has_ptz = False` at startup. Preset buttons and the PTZ Preset select
  entity were therefore never registered for any camera. Now only reads `id` and `name`
  (neither buttons nor select use the position values).
- **Preset names shown URL-encoded** — camera returns `"Zoomed%20Gate%20View"`;
  now decoded with `urllib.parse.unquote()` so entity names and select options show
  the correct human-readable name.

---

## [0.3.2] - 2026-06-15

### Added
- **IP Address** diagnostic sensor — shows the camera's current IP address (from `network.wan`).
- **Connection Type** diagnostic sensor — shows `DHCP` or `Static`, indicating whether the
  camera is using a dynamic or fixed IP address.

---

## [0.3.1] - 2026-06-15

### Added
- **Intrusion** binary sensor (ONVIF `IsIntrusion`) — fires when intrusion zones are
  triggered (configured via VIGI app or web UI)
- **Line Crossing** binary sensor (ONVIF `IsLineCross`) — fires when line crossing rules
  are triggered
- **Smart Detection** binary sensor (ONVIF `IsTPSmartEvent`) — TP-Link catch-all topic
  covering vehicle, sound, loitering, abandoned object and scene change detection; these
  cannot be distinguished at the ONVIF level
- **Light Alarm** switch — controls `light_alarm_enabled` in `msg_alarm` (the camera's
  flashing light response to detection events)
- **Sound Alarm** switch — controls `sound_alarm_enabled` in `msg_alarm`

### Fixed
- ONVIF event dispatch was checking `Value`/`IsMotion` for all event types. VIGI cameras
  use per-topic boolean fields (`IsTamper`, `IsPeople`, `IsIntrusion`, `IsLineCross`,
  `IsTPSmartEvent`). Dispatch now scans the data dict for any `Is*` field.
- ONVIF topic keyword map updated with verified topic names from `GetEventProperties`
  on both cameras; more specific matches (TPSmartEvent, CellMotion) now take priority
  over generic ones.

### Notes
- Smart detection zone/area configuration (line crossing paths, intrusion regions, etc.)
  is not exposed by the local JSON API (-40106). Use the VIGI app or camera web UI to
  configure rules; this integration reports when they fire.
- Vehicle, sound, loitering, abandoned object, scene change detection all share the
  `IsTPSmartEvent` ONVIF topic — they cannot be separated at this level.

---

## [0.3.0] - 2026-06-15

### Added
- **Real-time motion/person/vehicle/tamper binary sensors** via ONVIF pull-point
  subscription. On startup, a background task subscribes to the camera's ONVIF event
  service and long-polls for events every 8 seconds. Events fire immediately rather than
  waiting for the 30-second coordinator cycle.
- Detected state auto-clears after 15 seconds if the camera does not send an explicit
  "active=false" event.
- Subscription auto-renews 5 minutes before the 1-hour expiry. Re-subscribes on error
  after a 15-second backoff.

### Notes
- Auth: VIGI cameras require WS-Security PasswordDigest = SHA1(nonce + created +
  raw_password). Using SHA1(password) first — as the `onvif-zeep-async` library does —
  returns NotAuthorized on these cameras. No external ONVIF library needed.
- Subscription address is returned on port 1024; pull calls go to that address, not
  the main service URL on port 80.
- ONVIF topic → entity mapping uses keyword matching. Unknown topics are logged at DEBUG
  level — add to `TOPIC_KEYWORD_MAP` in `onvif_events.py` as needed.

---

## [0.2.2] - 2026-06-15

### Added
- **Loop Recording** binary sensor — shows whether loop recording is active on the SD card.
  Read from `loop_record_status` in `harddisk_manage` response; cannot be set via the local
  API (all write attempts return -40101). Only created if the camera reports the field.

### Fixed
- **SD Card Used %** was reporting the camera's `percent` field which is inconsistent
  across firmware versions (camera 1 reports 0%, camera 2 reports 100%, both with full
  disks). Now calculated from `total_space_accurate` and `free_space_accurate` (byte
  values) for reliable results across all cameras.

---

## [0.2.1] - 2026-06-15

### Fixed
- SD card sensors (used %, total, free, status) all showing **unknown** — the camera
  wraps disk data one level deeper than expected: `hd_info[0]` returns
  `{"hd_info_1": {...}}`, not the disk dict directly. `get_storage()` now unwraps
  that extra nesting level.
- `_parse_gb()` failed to parse storage values — camera returns `"116.8GB"` and `"0B"`
  but the old parser only stripped `G/M/K` suffixes, not `B`, so `float("116.8GB")`
  raised ValueError and returned None. Now handles GB, MB, KB, B, and G suffixes.

---

## [0.2.0] - 2026-06-15

### Added
- HACS custom repository support (`hacs.json`)
- Tamper detection switch (InSight S245 and other cameras that support it)
- Dynamic entity creation — entities are only registered if the camera reports
  support for that feature in its first API response; works across all camera models
- SSL auto-detection in config flow — tries verified connection first (proper certs),
  falls back to unverified for self-signed certs; stores preference per camera
- Camera thumbnail on device page via ffmpeg frame grab from RTSP stream
- "Visit" link on device info page (`configuration_url` → camera web UI)

### Fixed
- All sensors showing **unknown** — `ssl.create_default_context()` made blocking
  `load_default_certs()` calls inside the async event loop (detected by HA's loop
  guard on Python 3.14+); refactored to use HA's `async_get/create_clientsession`
  helpers which handle SSL context creation correctly
- Binary sensors were showing config-enabled state as live events — motion/person/
  vehicle/tamper all read `enabled: on/off` and HA displayed this as "Detected",
  which was misleading; replaced with switches (which is the correct entity type
  for enable/disable controls)
- Tamper was a binary sensor showing "Tampering: detected" at all times because
  tamper detection was enabled on the camera; moved to a switch
- Firmware version showed full build string ("2.2.0 Build 250904 Rel.60109n") —
  now cleaned to the version number only ("2.2.0")
- Model name included hardware revision ("VIGI C540V 1.0") — now stripped ("VIGI C540V")
- Storage sensors (SD card) showing unknown — coordinator only caught `VIGIError`;
  broader exception handling added; `hd_info` handled as both list and dict (firmware
  version difference between camera models)

### Notes
- Binary sensor platform is now a placeholder — real-time motion/person/vehicle/tamper
  events require ONVIF event subscriptions, planned for a future release

---

## [0.1.0] - 2026-06-15

### Added
- Initial release
- Local HTTPS API client (`api.py`) with VIGI-specific auth (stok at top level,
  not nested under `result` as in Tapo cameras)
- `DataUpdateCoordinator` polling all camera state every 30 seconds
- Config flow — IP, username, password with live credential validation
- **camera** — RTSP HD stream (`stream1`) with `CameraEntityFeature.STREAM`
- **switch** — motion detection, person detection, vehicle detection, status LED,
  alarm, speaker mute, microphone mute
- **select** — night vision mode (5 options), PTZ preset (PTZ cameras only)
- **sensor** — SD card used %, total GB, free GB, status, firmware version
- **button** — one per named PTZ preset (PTZ cameras only, auto-detected)
- **number** — speaker volume, motion sensitivity, spotlight intensity
- **binary_sensor** — placeholder for future ONVIF event support
- MIT licence with attribution to Tapo Control, pytapo, and vigi_camera_lighting
