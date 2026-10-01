//! Icy dark palette shared by the map and the HUD.
//!
//! Two themes share it: classic (today's look, the default) and art
//! (`--art`, `docs/reboot/art_design.md`). The theme is chosen once at
//! startup, before any view is built, and a few colors depend on it: the
//! scientists' identity colors, the fauna colors and the station color.
//! Every other color is the same in both themes.

use std::sync::atomic::{AtomicBool, Ordering};

use bevy::prelude::*;

/// The theme of this process: false for classic, true for art. Set once by
/// `set_art` in `main` before the app runs.
static ART: AtomicBool = AtomicBool::new(false);
static ISOMETRIC: AtomicBool = AtomicBool::new(false);

/// Choose the theme for the process. Called once at startup.
pub fn set_art(on: bool) {
    ART.store(on, Ordering::Relaxed);
}

/// Whether the art theme is on.
pub fn art() -> bool {
    ART.load(Ordering::Relaxed)
}

/// The mesh-based isometric world is independent of the classic and flat
/// analysis skins. Chosen once before the Bevy app starts.
pub fn set_isometric(on: bool) {
    ISOMETRIC.store(on, Ordering::Relaxed);
}

pub fn isometric() -> bool {
    ISOMETRIC.load(Ordering::Relaxed)
}

const fn rgb(r: u8, g: u8, b: u8) -> Color {
    Color::srgb(r as f32 / 255.0, g as f32 / 255.0, b as f32 / 255.0)
}

const fn rgba(r: u8, g: u8, b: u8, a: f32) -> Color {
    Color::srgba(r as f32 / 255.0, g as f32 / 255.0, b as f32 / 255.0, a)
}

pub const BACKGROUND: Color = rgb(9, 16, 28);
pub const PANEL: Color = rgba(14, 24, 40, 0.94);
pub const PANEL_EDGE: Color = rgb(34, 54, 80);
pub const TRACK: Color = rgb(24, 38, 58);

/// World-facing field desk surfaces. The neutral mineral tint lets station
/// amber, role colors, and reserve warnings carry the information hierarchy.
pub const FIELD_PANEL: Color = rgba(13, 21, 22, 0.89);
pub const FIELD_CARD: Color = rgba(28, 38, 38, 0.76);
pub const FIELD_EDGE: Color = rgb(93, 112, 105);

pub fn hud_panel() -> Color {
    if isometric() { FIELD_PANEL } else { PANEL }
}

pub fn hud_card() -> Color {
    if isometric() {
        FIELD_CARD
    } else {
        PANEL_EDGE.with_alpha(0.28)
    }
}

pub fn hud_edge() -> Color {
    if isometric() { FIELD_EDGE } else { PANEL_EDGE }
}

pub const TEXT: Color = rgb(222, 236, 248);
pub const TEXT_MUTED: Color = rgb(158, 180, 202);
pub const TEXT_FAINT: Color = rgb(117, 142, 168);

pub const ROUTE: Color = rgb(44, 70, 98);
pub const ZONE_FILL: Color = rgb(20, 34, 52);
pub const ZONE_RING: Color = rgb(78, 122, 162);
pub const OUTPOST: Color = rgb(150, 228, 255);
pub const OUTPOST_FILL: Color = rgb(24, 58, 84);

/// Live-stream badge, and a lost connection.
pub const LIVE: Color = rgb(255, 92, 92);
/// Connection states.
pub const OK: Color = rgb(94, 224, 160);
pub const WARN: Color = rgb(255, 200, 87);

/// Speech-bubble background.
pub const BUBBLE: Color = rgba(26, 42, 66, 0.94);

/// Floodwater: flooded zones and routes.
pub const FLOOD: Color = rgb(64, 150, 255);
/// A route that cannot be traversed.
pub const BLOCKED: Color = rgb(150, 60, 70);

/// Biosphere activity glow behind thawed zones.
pub const BIOSPHERE: Color = rgb(96, 230, 200);

/// Fauna: grazers a pale lime that stands out from the biosphere glow,
/// stalkers the one hostile red, leviathans a deep violet.
pub const GRAZER: Color = rgb(200, 245, 110);
pub const STALKER: Color = rgb(255, 84, 84);
pub const LEVIATHAN: Color = rgb(196, 120, 255);
/// Built structures share the station amber.
pub const STRUCTURE: Color = rgb(255, 184, 92);

/// Art theme fauna: grazers take the biosphere's teal (they live in it),
/// leviathans the deep violet; the stalker keeps the one hostile red.
pub const GRAZER_ART: Color = rgb(92, 232, 196);
pub const LEVIATHAN_ART: Color = rgb(176, 124, 255);

pub fn fauna_color(kind: &str) -> Color {
    fauna_color_in(art(), kind)
}

pub fn fauna_color_in(art: bool, kind: &str) -> Color {
    match (kind, art) {
        ("grazer", false) => GRAZER,
        ("grazer", true) => GRAZER_ART,
        ("stalker", _) => STALKER,
        ("leviathan", false) => LEVIATHAN,
        ("leviathan", true) => LEVIATHAN_ART,
        _ => TEXT_MUTED,
    }
}

/// Station amber (art theme): artificial warmth and occupied-place light.
pub const STATION_AMBER: Color = rgb(255, 180, 92);

/// Isometric projection cues. The route is a low-emission mineral mark so
/// amber can retain its heat/station meaning. Focus uses a two-value target
/// that survives light ice, dark soil, and hue deficiency.
pub const ISO_ROUTE_NORMAL: Color = Color::srgb(0.32, 0.37, 0.36);
pub const ISO_FOCUS_DARK: Color = Color::srgb(0.025, 0.04, 0.055);
pub const ISO_FOCUS_LIGHT: Color = Color::srgb(0.96, 0.98, 1.0);

/// The station's footprint (art theme).
pub const STATION_FILL: Color = rgb(66, 44, 22);

/// The station's color: classic ice blue, or the art theme's amber.
pub fn outpost() -> Color {
    if art() { STATION_AMBER } else { OUTPOST }
}

/// The station's footprint color.
pub fn outpost_fill() -> Color {
    if art() { STATION_FILL } else { OUTPOST_FILL }
}

/// Terrain names in the order the legend shows them.
pub const TERRAINS: [&str; 5] = ["frozen", "thawing", "thawed", "flooded", "overgrown"];

pub const THERMAL: Color = rgb(255, 140, 80);
pub const POWER: Color = rgb(92, 200, 255);
pub const BIOFILTER: Color = rgb(186, 142, 255);

/// Scientist identity colors, classic theme. The first six are the colors
/// every existing screenshot uses; S6 and S7 are the art theme's, for
/// teams larger than six.
pub const AGENTS: [Color; 8] = [
    rgb(255, 209, 102),
    rgb(255, 111, 163),
    rgb(124, 240, 176),
    rgb(244, 241, 222),
    rgb(255, 170, 60),
    rgb(160, 255, 240),
    rgb(217, 184, 255),
    rgb(176, 184, 200),
];

/// Scientist identity colors, art theme (art_design.md section 1.1 and its
/// review). S0 moves from amber to lemon and S4 from orange to periwinkle,
/// out of the hue band the station owns. S4 is periwinkle, not the spec's
/// lime, because lime and lemon collapse under deuteranopia and in
/// grayscale.
pub const AGENTS_ART: [Color; 8] = [
    rgb(247, 228, 99),
    rgb(255, 111, 163),
    rgb(124, 240, 176),
    rgb(244, 241, 222),
    rgb(143, 168, 255),
    rgb(160, 255, 240),
    rgb(217, 184, 255),
    rgb(176, 184, 200),
];

/// Zone fill by terrain: frozen is the blue-grey base, thawed ground is
/// dark soil, flooded is deep water, overgrown is bioluminescent violet.
pub fn terrain_color(terrain: &str) -> Color {
    match terrain {
        "thawing" => rgb(26, 50, 60),
        "thawed" => rgb(58, 44, 30),
        "flooded" => rgb(22, 72, 150),
        "overgrown" => rgb(52, 34, 82),
        _ => ZONE_FILL,
    }
}

pub fn agent_color(index: usize) -> Color {
    agent_color_in(art(), index)
}

pub fn agent_color_in(art: bool, index: usize) -> Color {
    let colors = if art { &AGENTS_ART } else { &AGENTS };
    colors[index % colors.len()]
}

pub fn lane_color(lane: &str) -> Color {
    match lane {
        "thermal" => THERMAL,
        "power" => POWER,
        "biofilter" => BIOFILTER,
        _ => TEXT_MUTED,
    }
}

pub fn resource_lane(resource_type: &str) -> &'static str {
    match resource_type {
        "geothermal_ore" => "thermal",
        "cryo_crystal" => "power",
        "xenoflora_sample" => "biofilter",
        _ => "",
    }
}

/// Green when healthy, amber in the middle, red when failing.
pub fn health_color(frac: f32) -> Color {
    let good = Vec3::new(94.0, 224.0, 160.0);
    let warn = Vec3::new(255.0, 200.0, 87.0);
    let bad = Vec3::new(255.0, 93.0, 93.0);
    let f = frac.clamp(0.0, 1.0);
    let c = if f > 0.5 {
        warn.lerp(good, (f - 0.5) * 2.0)
    } else {
        bad.lerp(warn, f * 2.0)
    };
    Color::srgb(c.x / 255.0, c.y / 255.0, c.z / 255.0)
}
