# WiFi QR Decoder – Home Assistant Integration

[![Add to Marketplace / HACS](https://img.shields.io/badge/Marketplace%20%2F%20HACS-Custom%20repository-41BDF5?style=for-the-badge&logo=homeassistantcommunitystore&logoColor=white)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=ervede&repository=wifi_qr_decoder&category=integration)
[![Validate](https://img.shields.io/github/actions/workflow/status/ervede/wifi_qr_decoder/validate.yml?branch=main&label=validate&style=for-the-badge)](https://github.com/ervede/wifi_qr_decoder/actions/workflows/validate.yml)
[![Release](https://img.shields.io/github/v/release/ervede/wifi_qr_decoder?style=for-the-badge)](https://github.com/ervede/wifi_qr_decoder/releases)

The **WiFi QR Decoder** integration extracts WiFi credentials (SSID and password) from a QR code provided by an `image.*` entity in Home Assistant.  
It is ideal for guest WiFi dashboards, automations, and dynamic QR displays.

> ## ⚠️ Requirements
> - Home Assistant **2024.7** or newer.
> - An `image.*` entity that shows a WiFi QR code. The **UniFi Network** integration provides one for each WiFi network, and any other image entity with a WiFi QR code works too.
>
> **UniFi users:** the QR code image entities are **disabled by default**. Go to **Settings → Devices & services → Entities**, show disabled entities, and enable the QR code image of your WiFi network first.

---

## ✨ Features

This integration provides:

- **SSID sensor** – Extracted WiFi network name  
- **Password sensor** – Extracted WiFi password, kept out of history, logbook and the recorder database by default  
- **Decode status sensor** – `ok` or `decode_failed`  
- **Dashboard card** – QR code, network name and password with show and copy buttons  
- **Automatic updates** – Sensors refresh when the QR code image changes, for example after a password change  
- **Force‑decode action** – Manually trigger re-decoding  
- **Works locally** – The image is read inside Home Assistant, no external URL needed  
- **Special characters** – Passwords and network names with characters such as `;`, `:` or `\` are supported  
- **Multi‑SSID support** – Add as many SSIDs as you want  
- **Automatic sensor naming** based on the decoded SSID  
- **Device grouping** in the Integrations UI  

---

## 📡 Sensors and Multiple Networks

Add the integration once for each WiFi network, every time with a different `image.*` entity. There is no limit to how many you can add. Each one gets its own device with three sensors:

| Sensor | State | Attributes |
| --- | --- | --- |
| **\<SSID\> SSID** | Network name | `decoded_ssid` |
| **\<SSID\> Password** | `********` (masked), or `unknown` / `none` for a network without a password | `decoded_ssid`, `password` |
| **\<SSID\> Decode Status** | `ok`, or `decode_failed` if the image has no readable WiFi QR code | `decoded_ssid`, `image_entity` |

If a refresh can't read the image, the sensors become unavailable until the next successful one.

### Entity IDs

Recent Home Assistant versions put the device name in front of the entity ID, so a new sensor can be called something like `sensor.wifi_qr_decoder_image_guest_qr_guest_wifi_password`. Older versions create shorter IDs, such as `sensor.guest_wifi_password`. Sensors you already have keep their IDs.

You find the exact IDs on the device page under **Settings → Devices & services → WiFi QR Decoder**, where you can also rename them. The examples below use the short form, so replace the IDs with your own.

---

## 📱 Dashboard Card

The integration includes a card with the QR code, network name and password, for guests who can't scan a QR code. There is nothing else to install.

<img src="https://raw.githubusercontent.com/ervede/wifi_qr_decoder/main/images/card.png" alt="WiFi QR Decoder card" width="210">

1. Edit your dashboard and select **Add card**.
2. Search for **WiFi QR Decoder** and select it.
3. Choose your WiFi network and save.

The password is hidden until someone selects the eye button, and only shows on that screen. The other button copies it.

| Option | Default | Description |
| --- | --- | --- |
| `device_id` | required | The WiFi network. Choose it in the card editor. |
| `title` | none | Title above the card |
| `show_qr` | `true` | Show the QR code |
| `show_password` | `false` | Always show the password, without the eye button |
| `color_password` | `true` | Use different colors for uppercase letters, lowercase letters, digits and symbols |

The card is available in English, Hungarian and Slovak. Themes can change the password colors with `wifi-qr-upper-color`, `wifi-qr-lower-color`, `wifi-qr-digit-color` and `wifi-qr-symbol-color`.

If the card is missing right after an installation or update, restart Home Assistant and reload the page.

---

## 🔧 Installation

### Via the Marketplace (Home Assistant 2026.11 and newer)

Starting with Home Assistant 2026.11, HACS is built into Home Assistant as the **Marketplace**.

This is a custom repository, so the Marketplace needs a connected GitHub account to install and update it. It asks you to connect one if you haven't yet.

1. Click the button below to open this repository in your Marketplace:

   [![Open your Home Assistant instance and open a repository inside the Marketplace.](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=ervede&repository=wifi_qr_decoder&category=integration)

   Or add it manually: go to **Settings → Marketplace**, select **Add from link** in the upper-right corner, enter `https://github.com/ervede/wifi_qr_decoder` and select **Add**.
2. Open **WiFi QR Decoder**, select **Install**, and restart Home Assistant if prompted.
3. Add the integration:

   [![Open your Home Assistant instance and start setting up a new integration.](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=wifi_qr_decoder)

If you already had this integration installed through HACS, the Marketplace migrates it automatically when Home Assistant starts after the update. Nothing to do.

### Via HACS (Home Assistant 2024.7 to 2026.10)

Use the same button above, or in HACS go to **⋮ → Custom repositories** and add `https://github.com/ervede/wifi_qr_decoder` as an **Integration**. Then download it, restart Home Assistant and add the integration.

### Manual Installation

1. Download or clone this repository.
2. Copy the folder `custom_components/wifi_qr_decoder/` into `config/custom_components/` of your Home Assistant.
3. Restart Home Assistant.

---

## ⚙️ Configuration

[![Open your Home Assistant instance and start setting up a new integration.](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=wifi_qr_decoder)

Or manually:

1. Go to **Settings → Devices & services**
2. Click **Add integration**
3. Search for **WiFi QR Decoder**
4. Select the `image.*` entity that contains your WiFi QR code

Repeat this for each WiFi network.

---

## 🧪 Action: `wifi_qr_decoder.force_decode`

The sensors update by themselves when the image changes. Use this action to refresh them on demand:

```yaml
action: wifi_qr_decoder.force_decode
```

This refreshes all networks. To refresh only one, add its config entry ID:

```yaml
action: wifi_qr_decoder.force_decode
data:
  config_entry_id: "<entry_id>"
```

On Home Assistant versions before 2024.8, use `service:` instead of `action:`.

---

## 🔐 Privacy & Security

**The WiFi password is not stored in your history, logbook or recorder database by default.**

The password sensor never uses the password as its state, because entity states are written to the database. Its state is a masked placeholder (`********`), and the real password is available in the sensor's `password` attribute, which Home Assistant keeps out of the recorder database. The password is only held in memory while Home Assistant is running.

Read it in templates, automations and cards with:

```jinja
{{ state_attr('sensor.guest_wifi_password', 'password') }}
```

Notes:

- The password is still visible to anyone who can view the entity in **Developer Tools → States** or use the Home Assistant API, so restrict access to your instance accordingly.
- The `decoded_ssid` attribute is recorded normally. It is not a secret.
- The password still appears in the QR code image entity itself. This integration only decodes it.
- Version 1.0.11 and older wrote the password to the Home Assistant log when debug logging was on. Don't share debug logs from those versions.

### Upgrading from 1.0.9 or older

These versions put the password in the sensor **state**. If you used `states('sensor.guest_wifi_password')`, change it to `state_attr('sensor.guest_wifi_password', 'password')`.

Passwords recorded by these versions stay in your history until they are purged. To remove them now, run the `recorder.purge_entities` action for the password sensor with `keep_days: 0`.

---

## 🧩 Templates and Other Cards

The password sensor's state is masked, so cards that show the state display `********`. Read the `password` attribute instead, for example in a Markdown card:

```yaml
type: markdown
content: |
  ## Guest WiFi
  **SSID:** {{ states('sensor.guest_wifi_ssid') }}

  **Password:** `` {{ state_attr('sensor.guest_wifi_password', 'password') }} ``
```

---

## 🛠️ Troubleshooting
- **The integration does not appear:** restart Home Assistant.
- **The image entity is missing:** if you use UniFi, enable the QR code image entity (see **Requirements** at the top) and check that UniFi Network is working.
- **The integration shows "Retrying setup":** the image is not available yet. Setup continues by itself once it is.
- **Decode Status is `decode_failed`:** the image was read, but it has no readable WiFi QR code.
- **The sensors are unavailable:** the image could not be read. They recover when the image changes, or when you run `wifi_qr_decoder.force_decode`.
- **You renamed a WiFi network:** UniFi only marks its QR code as changed when the password changes. Reload UniFi Network, then this integration. This creates new sensors, so delete the old ones and update your dashboards.
- **You see old sensors named "Unknown":** remove the integration entry and add it again.

## 📝 Changelog
See [CHANGELOG.md](CHANGELOG.md) for the changes in each version.

## 📜 License
This project is licensed under the MIT License.
See the LICENSE file for details.
