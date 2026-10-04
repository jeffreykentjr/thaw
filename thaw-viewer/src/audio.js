// The browser's sound panel: an enable button (the user gesture that lets
// the page start audio) and one slider per bus. The mixer itself runs in
// Rust; it reads changes from here and shows its own changes back. The
// click calls `start` synchronously, so the mixer's audio context is
// created and resumed inside the gesture, which Safari requires. Until the
// samples have downloaded the button stays disabled, so that click can
// always start the mixer on the spot.
const BUSES = ["Interface", "Effects", "Ambience", "Music", "Radio"];
const state = {
  enabled: false,
  gain: [0.6, 0.8, 0.5, 0.4, 0.8],
  changed: false,
  button: null,
  sliders: [],
  start: null,
  ready: false,
  panel: null,
  details: null,
  debrief: false,
  menu: null,
};

// Keep the browser gesture control clear of the clock and mission caption.
// Small panes use the space below the clock; wider panes have room beside it.
function placePanel(panel) {
  const scale = Math.max(0.83, Math.min(1, window.innerHeight / 1080));
  panel.style.right = "auto";
  panel.style.bottom = "auto";
  if (window.innerWidth < 1200 && state.debrief) {
    panel.style.left = "auto";
    panel.style.top = "auto";
    panel.style.right = "12px";
    panel.style.bottom = "12px";
    panel.style.transform = "none";
    return;
  }
  if (window.innerWidth >= 1200) {
    panel.style.left = `${window.innerWidth / 2 + 150 * scale + 12}px`;
    panel.style.top = "12px";
    panel.style.transform = "none";
  } else {
    panel.style.left = "50%";
    panel.style.top = `${(156 + 28 + 8) * scale}px`;
    panel.style.transform = "translateX(-50%)";
  }
  const rect = panel.getBoundingClientRect();
  const menu = state.menu;
  if (menu && rect.left < menu[0] + menu[2] + 12 && rect.right > menu[0] - 12
      && rect.top < menu[1] + menu[3] + 12 && rect.bottom > menu[1] - 12) {
    const after = menu[0] + menu[2] + 12;
    panel.style.left = `${after + rect.width <= window.innerWidth - 12
      ? after : Math.max(12, menu[0] - rect.width - 12)}px`;
    panel.style.transform = "none";
  }
}

function render() {
  if (!state.button) return;
  state.button.disabled = !state.ready;
  state.button.style.opacity = state.ready ? "1" : "0.6";
  state.button.style.cursor = state.ready ? "pointer" : "default";
  state.button.textContent = !state.ready
    ? "Loading sound\u2026"
    : state.enabled ? "Sound on" : "Enable sound";
  state.button.setAttribute("aria-pressed", String(state.enabled));
  state.sliders.forEach((slider, i) => {
    slider.value = String(Math.round(state.gain[i] * 100));
  });
}

// The game's own sound toggle arms this while the pointer is over it, so
// the release that clicks it starts the mixer inside that same gesture.
let armed = false;
export function audioArmStart(on) { armed = !!on; }

export function audioInit(start) {
  state.start = start;
  if (!state.armListener) {
    state.armListener = true;
    document.addEventListener("pointerup", () => {
      if (armed && !state.enabled && state.start) {
        try { state.start(); } catch (e) { console.warn("sound unavailable", e); }
      }
    }, true);
  }
  if (document.getElementById("thaw-audio")) return;
  const fonts = document.createElement("style");
  const bodyFont = new URL("assets/fonts/barlow/Barlow-Regular.ttf", document.baseURI);
  fonts.textContent = `@font-face { font-family: ThawBody; src: url("${bodyFont.href}") format("truetype"); font-display: swap; }`;
  document.head.append(fonts);
  const panel = document.createElement("div");
  panel.id = "thaw-audio";
  state.panel = panel;
  panel.style.cssText = "position:fixed;z-index:1000;padding:5px 7px;min-width:106px;background:#0a121cf5;border:1px solid #d6ecff61;border-radius:3px;color:#eef4f8;font:14px ThawBody,sans-serif;box-shadow:0 6px 24px #0006";
  placePanel(panel);
  window.addEventListener("resize", () => placePanel(panel));
  const button = document.createElement("button");
  button.type = "button";
  button.style.cssText = "width:100%;padding:5px;background:#152632;border:1px solid #8fe3ff;border-radius:3px;color:#eef4f8;font:inherit;cursor:pointer";
  button.addEventListener("click", () => {
    if (!state.enabled && state.start) {
      try { state.start(); } catch (e) { console.warn("sound unavailable", e); }
    }
    state.enabled = !state.enabled;
    state.changed = true;
    render();
    document.getElementById("thaw-canvas")?.focus();
  });
  panel.append(button);
  state.button = button;
  const details = document.createElement("details");
  state.details = details;
  details.addEventListener("toggle", () => placePanel(panel));
  const summary = document.createElement("summary");
  summary.textContent = "Mix";
  summary.style.cssText = "margin-top:3px;cursor:pointer;text-align:center";
  details.append(summary);
  BUSES.forEach((name, i) => {
    const label = document.createElement("label");
    label.style.cssText = "display:flex;align-items:center;gap:6px;margin-top:6px";
    label.textContent = name;
    const slider = document.createElement("input");
    slider.type = "range";
    slider.min = "0";
    slider.max = "100";
    slider.setAttribute("aria-label", `${name} volume`);
    slider.style.cssText = "width:100px;margin-left:auto;accent-color:#8fe3ff";
    slider.addEventListener("input", () => {
      state.gain[i] = Number(slider.value) / 100;
      state.changed = true;
    });
    label.append(slider);
    details.append(label);
    state.sliders.push(slider);
  });
  panel.append(details);
  panel.addEventListener("keydown", (event) => {
    if (event.key === "Escape") {
      details.open = false;
      document.getElementById("thaw-canvas")?.focus();
      event.preventDefault();
      event.stopPropagation();
    } else if (event.target instanceof HTMLInputElement) {
      // A volume slider's keys belong to it while it has focus.
      event.stopPropagation();
    }
  });
  document.body.append(panel);
  render();
}

export function audioReady() {
  state.ready = true;
  render();
}

export function audioShowDebrief(on) {
  if (state.debrief === !!on) return;
  state.debrief = !!on;
  if (on && state.details) state.details.open = false;
  if (state.panel) placePanel(state.panel);
}

export function audioPlaceMenu(left, top, width, height) {
  const next = width > 0 && height > 0 ? [left, top, width, height] : null;
  if (JSON.stringify(state.menu) === JSON.stringify(next)) return;
  state.menu = next;
  if (state.panel) placePanel(state.panel);
}

export function audioTakeChanges() {
  const changed = state.changed;
  state.changed = false;
  return changed;
}
export function audioEnabled() { return state.enabled; }
export function audioGain(bus) { return state.gain[bus] || 0; }
export function audioShow(enabled, ui, world, ambience, music, radio) {
  state.enabled = enabled;
  state.gain = [ui, world, ambience, music, radio];
  render();
}
