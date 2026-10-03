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
};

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
  const panel = document.createElement("div");
  panel.id = "thaw-audio";
  panel.style.cssText = "position:fixed;top:8px;left:50%;transform:translateX(-50%);z-index:1000;padding:5px 7px;min-width:106px;background:#13242de8;border:1px solid #527585;border-radius:8px;color:#e8f5f4;font:12px sans-serif;box-shadow:0 3px 15px #0018";
  const button = document.createElement("button");
  button.type = "button";
  button.style.cssText = "width:100%;padding:5px;background:#234552;border:1px solid #81b7c0;border-radius:4px;color:white;cursor:pointer";
  button.addEventListener("click", () => {
    if (!state.enabled && state.start) {
      try { state.start(); } catch (e) { console.warn("sound unavailable", e); }
    }
    state.enabled = !state.enabled;
    state.changed = true;
    render();
  });
  panel.append(button);
  state.button = button;
  const details = document.createElement("details");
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
    slider.style.cssText = "width:100px;margin-left:auto;accent-color:#81b7c0";
    slider.addEventListener("input", () => {
      state.gain[i] = Number(slider.value) / 100;
      state.changed = true;
    });
    label.append(slider);
    details.append(label);
    state.sliders.push(slider);
  });
  panel.append(details);
  document.body.append(panel);
  render();
}

export function audioReady() {
  state.ready = true;
  render();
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
