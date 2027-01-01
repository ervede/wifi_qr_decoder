/* WiFi QR Decoder card. Ships with the integration and loads automatically. */

const DOMAIN = "wifi_qr_decoder";
const CARD_TYPE = "wifi-qr-decoder-card";
const MASK = "********";

const TEXTS = {
  en: {
    network: "Network",
    password: "Password",
    show: "Show password",
    hide: "Hide password",
    copy: "Copy password",
    copied: "Copied",
    open: "No password",
    unavailable: "Not available",
    missing: "Select a WiFi network in the card settings.",
    qr: "QR code to join the WiFi network",
  },
  hu: {
    network: "Hálózat",
    password: "Jelszó",
    show: "Jelszó megjelenítése",
    hide: "Jelszó elrejtése",
    copy: "Jelszó másolása",
    copied: "Másolva",
    open: "Nincs jelszó",
    unavailable: "Nem elérhető",
    missing: "Válassz WiFi-hálózatot a kártya beállításaiban.",
    qr: "QR-kód a WiFi-hálózathoz való csatlakozáshoz",
  },
  sk: {
    network: "Sieť",
    password: "Heslo",
    show: "Zobraziť heslo",
    hide: "Skryť heslo",
    copy: "Kopírovať heslo",
    copied: "Skopírované",
    open: "Bez hesla",
    unavailable: "Nedostupné",
    missing: "Vyberte WiFi sieť v nastaveniach karty.",
    qr: "QR kód na pripojenie k WiFi sieti",
  },
};

const STYLE = `
  ha-card { padding: 16px; text-align: center; height: 100%; box-sizing: border-box; }
  [hidden] { display: none !important; }
  .title { font-size: 1.3em; margin-bottom: 12px; }
  .qr {
    display: block; width: 100%; max-width: 260px; margin: 0 auto 12px;
    background: #fff; border-radius: 8px;
  }
  .label { color: var(--secondary-text-color); font-size: 0.9em; }
  .ssid { font-size: 1.2em; font-weight: 500; margin-bottom: 8px; overflow-wrap: anywhere; }
  .row { display: flex; flex-wrap: wrap; align-items: center; justify-content: center; }
  .buttons { display: flex; }
  .password {
    font-family: var(--ha-font-family-code, monospace); font-size: 1.2em; font-weight: 600;
    overflow-wrap: anywhere; white-space: pre-wrap; user-select: text; -webkit-user-select: text;
  }
  .upper { color: var(--wifi-qr-upper-color, #007bff); }
  .lower { color: var(--wifi-qr-lower-color, #d50000); }
  .digit { color: var(--wifi-qr-digit-color, #ff9800); }
  .symbol { color: var(--wifi-qr-symbol-color, #00a844); }
  button {
    flex: none; width: 40px; height: 40px; padding: 8px; border: 0; border-radius: 50%;
    background: none; color: var(--secondary-text-color); cursor: pointer;
  }
  button:hover { color: var(--primary-text-color); }
  button:focus-visible { outline: 2px solid var(--primary-color); }
  .message { color: var(--secondary-text-color); }
`;

const characterClass = (character) => {
  if (/\p{Lu}/u.test(character)) return "upper";
  if (/\p{L}/u.test(character)) return "lower";
  if (/\p{N}/u.test(character)) return "digit";
  return "symbol";
};

const copyText = async (text, root) => {
  // The clipboard API only exists on https and localhost
  if (navigator.clipboard && window.isSecureContext) {
    await navigator.clipboard.writeText(text);
    return;
  }
  const field = document.createElement("textarea");
  field.value = text;
  field.style.cssText = "position:fixed;opacity:0";
  root.appendChild(field);
  field.select();
  const copied = document.execCommand("copy");
  field.remove();
  if (!copied) throw new Error("Copy failed");
};

/** Find the sensors that belong to one WiFi network (device). */
const findSensors = (hass, deviceId) => {
  const sensors = {};
  for (const entry of Object.values(hass.entities || {})) {
    if (entry.platform !== DOMAIN || entry.device_id !== deviceId) continue;
    const state = hass.states[entry.entity_id];
    // Skip sensors left over from before a network was renamed
    if (!state || state.attributes.restored) continue;
    sensors[entry.translation_key] = state;
  }
  return sensors;
};

class WifiQrDecoderCard extends HTMLElement {
  static getConfigForm() {
    return {
      schema: [
        {
          name: "device_id",
          required: true,
          selector: { device: { integration: DOMAIN } },
        },
        { name: "title", selector: { text: {} } },
        { name: "show_qr", default: true, selector: { boolean: {} } },
        { name: "show_password", default: false, selector: { boolean: {} } },
        { name: "color_password", default: true, selector: { boolean: {} } },
      ],
      computeLabel: (field) =>
        ({
          device_id: "WiFi network",
          title: "Title",
          show_qr: "Show QR code",
          show_password: "Always show the password",
          color_password: "Color letters, digits and symbols",
        })[field.name],
    };
  }

  static getStubConfig(hass) {
    const entry = Object.values(hass.entities || {}).find(
      (entity) => entity.platform === DOMAIN && entity.device_id
    );
    return { device_id: entry ? entry.device_id : "" };
  }

  setConfig(config) {
    if (!config) throw new Error("Invalid configuration");
    this._config = {
      show_qr: true,
      show_password: false,
      color_password: true,
      ...config,
    };
    this._revealed = false;
    this._rendered = undefined;
    if (this._hass) this._update();
  }

  set hass(hass) {
    this._hass = hass;
    if (this._config) this._update();
  }

  getCardSize() {
    return this._config && this._config.show_qr ? 7 : 3;
  }

  getGridOptions() {
    return { columns: 6, min_columns: 4 };
  }

  _text(key) {
    const language = (this._hass.language || "en").split("-")[0];
    return (TEXTS[language] || TEXTS.en)[key];
  }

  _build() {
    const root = this.shadowRoot || this.attachShadow({ mode: "open" });
    root.innerHTML = `
      <style>${STYLE}</style>
      <ha-card>
        <div class="title"></div>
        <div class="message"></div>
        <div class="content">
          <img class="qr">
          <div class="label network-label"></div>
          <div class="ssid"></div>
          <div class="label password-label"></div>
          <div class="row">
            <span class="password"></span>
            <span class="buttons">
              <button type="button" class="reveal"><ha-icon></ha-icon></button>
              <button type="button" class="copy"><ha-icon icon="mdi:content-copy"></ha-icon></button>
            </span>
          </div>
        </div>
      </ha-card>`;
    this._el = (selector) => root.querySelector(selector);
    this._el(".reveal").addEventListener("click", () => {
      this._revealed = !this._revealed;
      this._update();
    });
    this._el(".copy").addEventListener("click", () => this._copy());
  }

  async _copy() {
    const button = this._el(".copy");
    const icon = button.querySelector("ha-icon");
    try {
      await copyText(this._password, this.shadowRoot);
    } catch (_err) {
      // Copying is blocked: show the password so it can be selected by hand
      this._revealed = true;
      this._update();
      return;
    }
    icon.setAttribute("icon", "mdi:check");
    button.title = this._text("copied");
    setTimeout(() => {
      icon.setAttribute("icon", "mdi:content-copy");
      button.title = this._text("copy");
    }, 2000);
  }

  _update() {
    const config = this._config;
    const sensors = config.device_id
      ? findSensors(this._hass, config.device_id)
      : {};
    const password = sensors.password;
    const status = sensors.decode_status;
    const ok = Boolean(status && status.state === "ok");
    const imageId = status && status.attributes.image_entity;
    const image = imageId && this._hass.states[imageId];

    const view = {
      language: this._hass.language,
      found: Boolean(status),
      ok,
      ssid: ok && sensors.ssid ? sensors.ssid.state : "",
      password: (ok && password && password.attributes.password) || "",
      picture: (ok && image && image.attributes.entity_picture) || "",
      revealed: this._revealed || config.show_password,
    };
    // hass changes many times per minute: only touch the page when needed
    const rendered = JSON.stringify(view);
    if (rendered === this._rendered) return;
    this._rendered = rendered;
    this._render(view);
  }

  _render(view) {
    if (!this._el) this._build();
    const config = this._config;
    const el = this._el;
    this._password = view.password;

    el(".title").textContent = config.title || "";
    el(".title").hidden = !config.title;

    const message = !view.found ? "missing" : !view.ok ? "unavailable" : "";
    el(".message").textContent = message ? this._text(message) : "";
    el(".message").hidden = !message;
    el(".content").hidden = Boolean(message);

    const qr = el(".qr");
    qr.hidden = !config.show_qr || !view.picture;
    qr.alt = this._text("qr");
    if (qr.hidden) {
      qr.removeAttribute("src");
    } else if (qr.getAttribute("src") !== view.picture) {
      qr.setAttribute("src", view.picture);
    }

    el(".network-label").textContent = this._text("network");
    el(".ssid").textContent = view.ssid;
    el(".password-label").textContent = this._text("password");

    const field = el(".password");
    if (!view.password) {
      field.textContent = this._text("open");
    } else if (!view.revealed) {
      field.textContent = MASK;
    } else if (!config.color_password) {
      field.textContent = view.password;
    } else {
      field.replaceChildren(
        ...Array.from(view.password, (character) => {
          const span = document.createElement("span");
          span.className = characterClass(character);
          span.textContent = character;
          return span;
        })
      );
    }

    const reveal = el(".reveal");
    reveal.hidden = !view.password || config.show_password;
    reveal.title = this._text(view.revealed ? "hide" : "show");
    reveal.setAttribute("aria-label", reveal.title);
    reveal
      .querySelector("ha-icon")
      .setAttribute("icon", view.revealed ? "mdi:eye-off" : "mdi:eye");

    const copy = el(".copy");
    copy.hidden = !view.password;
    copy.title = this._text("copy");
    copy.setAttribute("aria-label", copy.title);
  }
}

if (!customElements.get(CARD_TYPE)) {
  customElements.define(CARD_TYPE, WifiQrDecoderCard);
  window.customCards = window.customCards || [];
  window.customCards.push({
    type: CARD_TYPE,
    name: "WiFi QR Decoder",
    description: "Shows the QR code, name and password of a WiFi network.",
    preview: true,
    documentationURL: "https://github.com/ervede/wifi_qr_decoder",
  });
}
