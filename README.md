<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="images/dark_logo.png">
    <img src="images/logo.png" alt="Tonies Cloud" width="440">
  </picture>
</p>

<p align="center">
  <a href="https://hacs.xyz"><img src="https://img.shields.io/badge/HACS-Custom-41BDF5.svg" alt="HACS"></a>
  <a href="https://github.com/M-Rapske/ha-tonies-cloud/releases"><img src="https://img.shields.io/github/v/release/M-Rapske/ha-tonies-cloud" alt="Release"></a>
  <a href="https://github.com/M-Rapske/ha-tonies-cloud/actions/workflows/validate.yml"><img src="https://github.com/M-Rapske/ha-tonies-cloud/actions/workflows/validate.yml/badge.svg" alt="Validate"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-yellow.svg" alt="MIT"></a>
</p>

[Deutsch](https://github.com/M-Rapske/ha-tonies-cloud/blob/main/README.de.md) · **English**

# Tonies Cloud

Tonieboxes, Creative Tonies and the whole collection in Home Assistant, with four ready-made cards. The integration uses your my.tonies.com account. The box itself stays untouched.

> Unofficial community project. Not affiliated with or supported by tonies GmbH. The interface is not open to third parties and can change at any time.

![Overview](images/en/overview.png)

![Creative Tonie](images/en/creative-tonie.png)

![Collection](images/en/collection.png)

![Analysis](images/en/analysis.png)

![Toniebox 2](images/en/toniebox-2.png)

All pictures show invented example data.

## Installation with HACS

[![HACS](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=M-Rapske&repository=ha-tonies-cloud&category=integration)

1. Open **HACS** and search for **Tonies Cloud**.
2. Download it and restart Home Assistant.

Not in the search yet? Then add `https://github.com/M-Rapske/ha-tonies-cloud` under **HACS → ⋮ → Custom repositories** with type **Integration**.

Without HACS: copy `custom_components/tonies_cloud` to `/config/custom_components/` and restart.

### Setup

[![Setup](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=tonies_cloud)

1. **Settings → Devices & services → Add integration → Tonies Cloud**.
2. Log in with your my.tonies.com email address and password.
3. The cards are included, no resource needed. Reload the page once after the installation.

## Requirements

- Home Assistant 2026.8 or newer
- For the time awake of a first generation box: a device tracker, for example from FRITZ!Box Tools, UniFi or Nmap

## Features

**Toniebox** (first generation)

- Maximum volume for speaker and headphones, LED, tap and tilt, tap direction, name
- **Night mode:** its own schedule for volume and LED. It catches up after an outage. Manual changes stay until the next switch. After every switch you have to press an ear on the box, see below.
- **Time awake:** minutes and starts per day, last awake
- A hint while the box has not fetched new settings yet

**Toniebox 2** (not yet tested on a real box, see below)

- **Player:** current Tonie with picture, chapter and position, plus play, pause, chapter choice, seeking and volume
- Battery, charging and headphones, plus an event when a Tonie is placed or removed
- **Sleep timer, alarm and send to sleep**, switch bedtimes from the app on and off, create and delete them
- Volume in percent, light ring, separate values for bedtime, tapping, tilting and age mode
- **Real playing time** per day and the most played Tonies
- Settings arrive at once while the box is awake. No need to press an ear.

**Creative Tonies**

- Upload files, several at once if you like, or record right in the card
- Order, rename, delete, sort and shuffle chapters
- Podcasts, media folders and text-to-speech with actions
- FFmpeg converts other formats to MP3 first

**Collection**

- All Tonies with picture, series, chapters and playing time, with search and random pick
- Event when a Tonie joins or leaves
- Lock Tonies to the household, remove Tunes

### What a first generation box cannot do

For these boxes the cloud does not tell which Tonie is on the box, what is playing or how full the battery is. Playback cannot be controlled either. That takes a Toniebox 2 (see below) or [TeddyCloud](https://github.com/toniebox-reverse-engineering/teddycloud).

### Toniebox 2: feedback wanted

I do not own a Toniebox 2. The support is built from what other projects measured and was only checked with a simulated box, **not with a real one**. So something may be missing or not work. First generation boxes, Creative Tonies and the collection are not affected.

Do you have a Toniebox 2? Then your feedback helps a lot: [open an issue](https://github.com/M-Rapske/ha-tonies-cloud/issues/new?title=Toniebox%202%3A%20) and tell me what works and what is missing. Ideally attach the diagnostics file (**Devices & services → Tonies Cloud → ⋮ → Download diagnostics**). The integration does not write passwords, names or MAC addresses into it. Please have a quick look before you publish it anyway.

## Cards

| Card | Content |
|---|---|
| `custom:tonies-cloud-card` | Overview, collection and analysis |
| `custom:tonies-box-card` | One box or all |
| `custom:tonies-creative-card` | One Creative Tonie |
| `custom:tonies-collection-card` | Collection |

```yaml
type: custom:tonies-cloud-card
```

| Option | Default | Meaning |
|---|---|---|
| `title` | – | Heading |
| `view` | `overview` | Start view of the large card: `overview`, `collection` or `analysis` |
| `collapsed` | `false` | `true`: boxes and sections start collapsed |
| `box` | all | Device id of the box, `tonies-box-card` only |
| `tonie` | first | Device id of the Creative Tonie, `tonies-creative-card` only |

Everything can be set in the visual editor.

**Collapsing:** tap the arrow at a box, at the night mode or at a heading. Every browser remembers this for itself. If an ear has to be pressed, the hint stays visible even when the box is collapsed.

## Actions

| Action | Purpose |
|---|---|
| `add_audio` | Add a file, an address, media or speech |
| `load_podcast` | Load podcast episodes |
| `load_folder` | Load files of a media folder |
| `edit_chapters` | Order, rename and delete several chapters in one step |
| `remove_chapter`, `rename_chapter`, `move_chapter`, `sort_chapters`, `clear` | Single changes |
| `set_lock`, `remove_tune` | Tonies of the collection |
| `sleep_timer`, `set_alarm` | Sleep timer and alarm, Toniebox 2 only |
| `save_bedtime`, `delete_bedtime` | Bedtimes, Toniebox 2 only |
| `get_collection` | Returns the collection |
| `read_messages`, `refresh` | Mark messages as read, load everything again |

Only administrators may call `load_podcast` and use addresses in `add_audio`, because Home Assistant requests the address itself. Automations with their own trigger are not affected.

Example: the three latest episodes of a podcast every morning.

```yaml
triggers:
  - trigger: time
    at: "05:30:00"
actions:
  - action: tonies_cloud.load_podcast
    data:
      device_id: YOUR_DEVICE_ID
      feed_url: https://example.com/podcast.xml
      episodes: 3
```

### Get a reminder on your phone

Tells you when the box does not have new settings yet, which includes a night mode switch.

```yaml
triggers:
  - trigger: state
    entity_id: binary_sensor.YOUR_BOX_settings_pending
    to: "on"
    for: "00:01:00"
actions:
  - action: notify.mobile_app_YOUR_PHONE
    data:
      message: "Please hold an ear of the Toniebox for 3 seconds."
```

## Good to know

- **Getting changes onto the box (first generation):** hold one ear for about 3 seconds until you hear a sound. Until then the old setting applies.
- **Night mode needs the ear (first generation):** the schedule only changes the value in the cloud. Press an ear after the night starts and again after the switch in the morning, otherwise the box keeps the old volume. The card reminds you.
- **Toniebox 2 asleep?** Then it takes no commands. It can only be woken at the box itself.
- **Time awake is not playing time (first generation).** It counts how long the box is on the WLAN. Routers often report a sleeping box a few minutes late. On the charging station it may stay awake.
- **Device tracker not found?** In FRITZ!Box Tools it is often disabled. Enable the entity and choose it with the **gear icon** of Tonies Cloud.
- **Creative Tonies** hold 90 minutes and 99 chapters.
- **Recording** needs HTTPS and permission to use the microphone.
- **Password:** Home Assistant stores it unencrypted in `.storage`, as with many integrations. Use a separate password and encrypt your backups. It is only sent to `login.tonies.com`. After a rejection the integration does not try again, so the account does not get locked.
- **Network:** the integration talks to `login.tonies.com`, `api.prod.tcs.toys` and the storage the cloud names for uploads, plus podcasts and addresses you enter. With a Toniebox 2 it also uses `ici.tonie.cloud`, the live connection of the app. Your browser loads pictures directly from tonies.

## Preview without Home Assistant

`index.html` shows the cards with example data (`python3 -m http.server`).

## Thanks

These projects made it possible to understand what the cloud returns: [HA-Toniebox](https://github.com/git4sim/HA-Toniebox), [tonies-ha](https://github.com/david120378/tonies-ha), [ha-storybox-plus](https://github.com/n-schilling/ha-storybox-plus) (live connection of the Toniebox 2) and [tonie-api](https://github.com/Wilhelmsson177/tonie-api).

## Translations

German, English, Dutch, French, Italian, Spanish and Polish. Actions are in German and English. German is the original, the other languages were translated with AI help. Improvements are welcome.

## License

[MIT](LICENSE)
