//! Design tokens for the game HUD, set to the frosted instrument glass kit
//! (art bible section 9, `A_frost_seat.html`): the type scale, spacing,
//! palette, glass surface and motion timings every widget reads. Widget
//! code names slots, never raw values.

use bevy::prelude::*;

const fn rgb(r: u8, g: u8, b: u8) -> Color {
    Color::srgb(r as f32 / 255.0, g as f32 / 255.0, b as f32 / 255.0)
}

const fn rgba(r: u8, g: u8, b: u8, a: f32) -> Color {
    Color::srgba(r as f32 / 255.0, g as f32 / 255.0, b as f32 / 255.0, a)
}

/// Type scale in logical pixels at 1080p (before `UiScale`).
pub mod size {
    /// Small caps captions over panels (.22em tracking).
    pub const CAPTION: f32 = 13.0;
    /// Small labels; the smallest text on screen.
    pub const LABEL: f32 = 14.0;
    /// Body copy. At the smallest `UiScale` (.83) it still renders at 12 px.
    pub const BODY: f32 = 15.0;
    /// Mono timestamps and secondary numbers.
    pub const MONO_SMALL: f32 = 12.5;
    /// Gauge labels (.16em).
    pub const GAUGE_LABEL: f32 = 14.0;
    /// A teammate's name.
    pub const NAME: f32 = 18.0;
    /// Alert text (.08em caps).
    pub const ALERT: f32 = 18.0;
    /// Gauge values.
    pub const GAUGE: f32 = 20.0;
    /// Big stats.
    pub const STAT: f32 = 28.0;
    /// Panel titles (.04em).
    pub const TITLE: f32 = 30.0;
    /// The turn clock's number.
    pub const CLOCK: f32 = 36.0;
    /// Debrief and title screen headlines.
    pub const HERO: f32 = 72.0;
}

/// Letter spacing, as a multiple of the font size.
pub mod tracking {
    pub const CAPTION: f32 = 0.22;
    pub const GAUGE: f32 = 0.16;
    pub const MARKER: f32 = 0.14;
    pub const ALERT: f32 = 0.08;
    pub const TITLE: f32 = 0.04;
}

/// Spacing in logical pixels.
pub mod space {
    pub const XS: f32 = 4.0;
    pub const SM: f32 = 8.0;
    pub const MD: f32 = 12.0;
    pub const LG: f32 = 16.0;
    pub const XL: f32 = 24.0;
    /// Gap from the window edge to a panel (26 at the top).
    pub const EDGE: f32 = 28.0;
    pub const EDGE_TOP: f32 = 26.0;
    /// The same gaps in a small window (under `COMPACT_WIDTH`).
    pub const EDGE_COMPACT: f32 = 12.0;
    /// Panel padding.
    pub const PAD: f32 = 16.0;
}

/// Logical width below which the HUD uses its compact layout.
pub const COMPACT_WIDTH: f32 = 1200.0;

/// `UiScale` bounds: window height over 1080, clamped.
pub const UI_SCALE_MIN: f32 = 0.83;
pub const UI_SCALE_MAX: f32 = 1.0;

/// Corner radii.
pub mod radius {
    pub const PANEL: f32 = 3.0;
}

/// The glass surface.
pub mod glass {
    use super::*;

    /// Panel fill: teal-slate, as the target glass reads (a* about -3.8).
    /// Alpha .96 lets the frost, corner frost and glow lift the glass to
    /// about L* 20-26 while glass over lit snow stays under the contrast
    /// floor of 30 (the gallery's floor check).
    pub const FILL: Color = rgba(8, 20, 26, 0.96);
    /// Alert panel fill: the warm glass.
    pub const ALERT_FILL: Color = rgba(40, 22, 4, 0.96);
    /// A command key's hexagon fill.
    pub const KEY_FILL: Color = rgba(10, 18, 28, 0.72);
    /// The 1 px edge.
    pub const EDGE: Color = rgba(214, 236, 255, 0.38);
    /// Hairline dividers.
    pub const HAIR: Color = rgba(214, 236, 255, 0.16);
    /// The inner top highlight.
    pub const HIGHLIGHT: Color = rgba(255, 255, 255, 0.22);
    /// The inner glow at the top edge.
    pub const GLOW: Color = rgba(160, 220, 255, 0.08);
    /// Corner frost (top left, bottom right), kept to the corners.
    pub const FROST_TL: Color = rgba(235, 248, 255, 0.12);
    pub const FROST_BR: Color = rgba(235, 248, 255, 0.08);
    /// The frost texture's tint: a pale teal, so the grain reads as frosted
    /// teal-slate glass rather than neutral grey.
    pub const FROST_TINT: Color = rgb(196, 236, 230);
    pub const SHADOW: Color = rgba(0, 0, 0, 0.35);
    /// Corner bracket size and stroke.
    pub const BRACKET: f32 = 14.0;
    pub const BRACKET_STROKE: f32 = 2.0;
}

/// Palette slots.
pub mod color {
    use super::*;

    pub const INK: Color = rgb(0xee, 0xf4, 0xf8);
    pub const DIM: Color = rgb(0x9f, 0xb3, 0xc2);
    /// Accent and focus.
    pub const ICE: Color = rgb(0x8f, 0xe3, 0xff);
    /// Warnings.
    pub const AMBER: Color = rgb(0xff, 0xb5, 0x47);
    pub const THERMAL: Color = rgb(0xff, 0x8a, 0x3d);
    pub const POWER: Color = rgb(0x4f, 0xd2, 0xff);
    pub const BIOFILTER: Color = rgb(0xb5, 0x8c, 0xff);
    /// Good news and energy.
    pub const OK: Color = rgb(0x7e, 0xf0, 0xb8);
    /// A loss.
    pub const LOSS: Color = rgb(0xff, 0x6b, 0x5a);
    pub const LOSS_FILL: Color = rgba(120, 20, 10, 0.35);
    /// The glass edge color at full alpha, for tracks.
    pub const EDGE: Color = rgb(214, 236, 255);
    /// Full-screen scrims behind the pause, title and debrief screens.
    pub const SCRIM: Color = rgba(4, 10, 18, 0.72);
    /// Empty segments and tracks.
    pub const TRACK: Color = rgba(255, 255, 255, 0.12);
    /// A shadow under text drawn straight over the world.
    pub const TEXT_SHADOW: Color = rgba(0, 0, 0, 0.65);

    /// Older slot names, kept so callers read naturally.
    pub const INK_MUTED: Color = DIM;
    pub const INK_FAINT: Color = rgb(0x74, 0x88, 0x96);
    pub const ACCENT: Color = ICE;
    pub const GOOD: Color = OK;
    pub const WARN: Color = AMBER;
    pub const CRITICAL: Color = LOSS;
}

/// A reserve lane's slot color.
pub fn lane_color(lane: &str) -> Color {
    match lane {
        "thermal" => color::THERMAL,
        "power" => color::POWER,
        "biofilter" => color::BIOFILTER,
        _ => color::ICE,
    }
}

/// Motion timings in seconds, on real time.
pub mod motion {
    /// Panel entrance, with a 6 px rise.
    pub const PANEL: f32 = 0.18;
    pub const RISE: f32 = 6.0;
    /// Value changes.
    pub const VALUE: f32 = 0.25;
    /// Count-ups on the debrief.
    pub const COUNT: f32 = 0.9;
    /// The amber alert pulse.
    pub const PULSE: f32 = 1.2;
    /// How long a toast stays before it leaves.
    pub const TOAST: f32 = 4.0;
}

/// A value's fraction at or below which a reserve reads as low (amber).
pub const LOW_FRACTION: f32 = 0.3;
