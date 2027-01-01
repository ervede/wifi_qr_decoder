# WiFi QR Decoder – Home Assistant Integration

[![Add to Marketplace / HACS](https://img.shields.io/badge/Marketplace%20%2F%20HACS-Custom%20repository-41BDF5?style=for-the-badge&logo=homeassistantcommunitystore&logoColor=white)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=ervede&repository=wifi_qr_decoder&category=integration)
[![Validate](https://img.shields.io/github/actions/workflow/status/ervede/wifi_qr_decoder/validate.yml?branch=main&label=validate&style=for-the-badge)](https://github.com/ervede/wifi_qr_decoder/actions/workflows/validate.yml)
[![Release](https://img.shields.io/github/v/release/ervede/wifi_qr_decoder?style=for-the-badge)](https://github.com/ervede/wifi_qr_decoder/releases)

The **WiFi QR Decoder** integration extracts WiFi credentials (SSID and password) from a QR code provided by an `image.*` entity in Home Assistant.  
It is ideal for guest WiFi dashboards, automations, and dynamic QR displays.

> ## ⚠️ Requirement  
> This integration requires the **UniFi Network** integration to be installed and configured.  
> UniFi Network provides the WiFi QR code image entity that this integration decodes.

---

## ✨ Features

This integration provides:

- **SSID sensor** – Extracted WiFi network name  
- **Password sensor** – Extracted WiFi password, kept out of history, logbook and the recorder database by default  
- **Decode status sensor** – Success/error state  
- **Automatic updates** – Sensors refresh when the QR code image changes, for example after a password change  
- **Force‑decode service** – Manually trigger re-decoding  
- **Multi‑SSID support** – Add as many SSIDs as you want  
- **Automatic sensor naming** based on the decoded SSID  
- **Device grouping** in the Integrations UI  

---

## 📡 Multi‑SSID Support

The **WiFi QR Decoder** integration fully supports **multiple SSIDs**, each with its own QR code and its own set of sensors.  
This allows you to decode and manage several WiFi networks at once — perfect for setups with:

- Guest WiFi  
- IoT networks  
- Office / Work VLANs  
- Separate 2.4 GHz / 5 GHz SSIDs  
- Multiple UniFi WiFi networks  

Each SSID is handled as a **separate integration instance**, and each instance creates its own sensors based on the decoded SSID.

### How Multi‑SSID Works

When you add the integration, you select an `image.*` entity containing a WiFi QR code.  
You can repeat this process for **as many SSIDs as you want**.

Each instance automatically creates:

- `sensor.<ssid>_ssid`  
- `sensor.<ssid>_password`  
- `sensor.<ssid>_decode_status`  

Where `<ssid>` is a **safe, normalized version** of the WiFi network name.

### Example

#### Guest WiFi  
Creates:

- `sensor.guest_wifi_ssid`  
- `sensor.guest_wifi_password`  
- `sensor.guest_wifi_decode_status`  

#### Office 5G  
Creates:

- `sensor.office_5g_ssid`  
- `sensor.office_5g_password`  
- `sensor.office_5g_decode_status`  

All sensors appear neatly grouped under their own device in:

**Settings → Devices & Services → WiFi QR Decoder (SSID)**

### Adding Multiple SSIDs

To add another SSID:

1. Go to **Settings → Devices & Services**  
2. Click **Add Integration**  
3. Select **WiFi QR Decoder**  
4. Choose a different `image.*` entity containing another WiFi QR code  

There is **no limit** to how many SSIDs you can add.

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

### Via HACS (Home Assistant 2023.10 to 2026.10)

Use the same button above, or in HACS go to **⋮ → Custom repositories** and add `https://github.com/ervede/wifi_qr_decoder` as an **Integration**. Then download it, restart Home Assistant and add the integration.

### Manual Installation

1. Download or clone this repository.  
2. Copy the folder:

```custom_components/wifi_qr_decoder/```

into your Home Assistant:

```config/custom_components/```

3. Restart Home Assistant.

---

## ⚙️ Configuration

[![Open your Home Assistant instance and start setting up a new integration.](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=wifi_qr_decoder)

Or manually:

1. Go to **Settings → Devices & Services**  
2. Click **Add Integration**  
3. Search for **WiFi QR Decoder**  
4. Select the `image.*` entity that contains your WiFi QR code  

The integration will automatically create:

- `sensor.<ssid>_ssid`  
- `sensor.<ssid>_password`  
- `sensor.<ssid>_decode_status`  

---

## 🧪 Service: `wifi_qr_decoder.force_decode`

You can manually trigger a re-decode using:

service:
```yaml
wifi_qr_decoder.force_decode
```
Optional field:
```yaml
config_entry_id: "<entry_id>" 
```
If omitted, all instances will refresh.

The sensors already update by themselves when the image changes. Use this service to refresh them on demand.

---

## 🔐 Privacy & Security

**The WiFi password is not stored in your history, logbook or recorder database by default.**

The password sensor never uses the password as its state, because entity states are written to the database. Its state is a masked placeholder (`********`), and the real password is available in the sensor's `password` attribute, which Home Assistant keeps out of the recorder database. The password is only held in memory while Home Assistant is running.

Read it in templates, automations and cards with:

```jinja
{{ state_attr('sensor.<ssid>_password', 'password') }}
```

Notes:

- The password is still visible to anyone who can view the entity in **Developer Tools → States** or use the Home Assistant API, so restrict access to your instance accordingly.
- The `decoded_ssid` attribute is recorded normally. It is not a secret.
- The password still appears in the UniFi WiFi QR code image entity itself. This integration only decodes it.

### Upgrading from an earlier version

Earlier versions put the password in the sensor **state**. If you used `states('sensor.<ssid>_password')`, change it to `state_attr('sensor.<ssid>_password', 'password')`.

Passwords recorded by earlier versions stay in your existing history until you purge them. To remove them, call the `recorder.purge_entities` action for `sensor.<ssid>_password` (with `keep_days: 0`), or let your normal purge age them out.

---

## 🧩 Example Dashboard Card
```yaml
type: markdown
content: |
  ## Guest WiFi
  **SSID:** {{ states('sensor.guest_wifi_ssid') }}
  **Password:** {{ state_attr('sensor.guest_wifi_password', 'password') }}
```

---

## 🛠️ Troubleshooting
- If the integration does not appear, restart Home Assistant Core.
- If the image entity is missing, ensure your UniFi Network integration is working.
- If the integration shows **Retrying setup**, the image entity is not available yet. Check that it is enabled and that UniFi Network is running. Setup continues by itself once the image is available.
- If decoding fails, check the Decode Status sensor for details.
- If you see old devices with “Unknown”, remove the integration entry and re-add it.

## 📜 License
This project is licensed under the MIT License.
See the LICENSE file for details.
