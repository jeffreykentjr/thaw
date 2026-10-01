//! World tokens of the art theme (art_design.md section 1.1) and the
//! contrast rules the build enforces over them.
//!
//! World tokens color the ground and props only, never identity or state.
//! The rules, checked by `check` and its tests:
//! - no ground token is brighter than `snow_light` (the ground cap);
//! - `TEXT` keeps a contrast of at least 6:1 on every ground token;
//! - every art scientist color keeps at least 3:1 on the base ground
//!   (`snow`); scientists are also outlined, which covers the ridges.
//!
//! Lights (glints, the rim, the biosphere, the station amber) are thin or
//! small and are exempt from the cap. Map text never sits on bare ground:
//! it gets a plate (`plate`).

use bevy::prelude::*;

use crate::palette;

/// A world token: its name, sRGB color and role.
#[derive(Debug, Clone, Copy)]
pub struct Token {
    pub name: &'static str,
    pub rgb: [u8; 3],
    pub role: Role,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Role {
    /// Ground: capped in luminance, and text must read on it.
    Ground,
    /// A thin or small light: exempt from the cap.
    Light,
    /// The backdrop past the map edge.
    Backdrop,
}

impl Token {
    pub const fn color(&self) -> Color {
        Color::srgb(
            self.rgb[0] as f32 / 255.0,
            self.rgb[1] as f32 / 255.0,
            self.rgb[2] as f32 / 255.0,
        )
    }
}

const fn t(name: &'static str, r: u8, g: u8, b: u8, role: Role) -> Token {
    Token {
        name,
        rgb: [r, g, b],
        role,
    }
}

pub const NIGHT: Token = t("night", 0x07, 0x0B, 0x13, Role::Backdrop);
pub const SNOW_SHADOW: Token = t("snow_shadow", 0x26, 0x32, 0x40, Role::Ground);
pub const SNOW: Token = t("snow", 0x3A, 0x4A, 0x5C, Role::Ground);
pub const SNOW_LIGHT: Token = t("snow_light", 0x46, 0x56, 0x68, Role::Ground);
pub const FROST_GLINT: Token = t("frost_glint", 0xAA, 0xE8, 0xFF, Role::Light);
pub const SLUSH_DARK: Token = t("slush_dark", 0x22, 0x2C, 0x30, Role::Ground);
pub const SLUSH: Token = t("slush", 0x30, 0x3C, 0x3E, Role::Ground);
pub const SOIL: Token = t("soil", 0x24, 0x1C, 0x16, Role::Ground);
pub const MOSS: Token = t("moss", 0x26, 0x32, 0x1E, Role::Ground);
pub const WATER_DEEP: Token = t("water_deep", 0x12, 0x30, 0x54, Role::Ground);
pub const WATER: Token = t("water", 0x1E, 0x4E, 0x80, Role::Ground);
pub const OVERGROWN: Token = t("overgrown", 0x34, 0x22, 0x4E, Role::Ground);
pub const BIO_TEAL: Token = t("bio_teal", 0x3D, 0xE0, 0xC8, Role::Light);
pub const BIO_VIOLET: Token = t("bio_violet", 0xA0, 0x70, 0xFF, Role::Light);
pub const MELT_RIM: Token = t("melt_rim", 0xAA, 0xE8, 0xFF, Role::Light);
pub const TRAIL: Token = t("trail", 0x7A, 0x8E, 0xA0, Role::Light);
pub const STATION_AMBER: Token = t("station_amber", 0xFF, 0xB4, 0x5C, Role::Light);
pub const STATION_FILL: Token = t("station_fill", 0x42, 0x2C, 0x16, Role::Ground);

/// Every world token, in the order of the spec's table.
pub const WORLD: [Token; 18] = [
    NIGHT,
    SNOW_SHADOW,
    SNOW,
    SNOW_LIGHT,
    FROST_GLINT,
    SLUSH_DARK,
    SLUSH,
    SOIL,
    MOSS,
    WATER_DEEP,
    WATER,
    OVERGROWN,
    BIO_TEAL,
    BIO_VIOLET,
    MELT_RIM,
    TRAIL,
    STATION_AMBER,
    STATION_FILL,
];

/// The plate behind map text in the art theme; none in classic.
pub fn plate() -> Color {
    if palette::art() {
        palette::BACKGROUND.with_alpha(0.72)
    } else {
        Color::NONE
    }
}

fn channel(c: f32) -> f32 {
    if c <= 0.04045 {
        c / 12.92
    } else {
        ((c + 0.055) / 1.055).powf(2.4)
    }
}

/// WCAG relative luminance of an sRGB color.
pub fn luminance(c: Color) -> f32 {
    let s = c.to_srgba();
    0.2126 * channel(s.red) + 0.7152 * channel(s.green) + 0.0722 * channel(s.blue)
}

/// WCAG contrast ratio of two colors.
pub fn contrast(a: Color, b: Color) -> f32 {
    let (la, lb) = (luminance(a), luminance(b));
    (la.max(lb) + 0.05) / (la.min(lb) + 0.05)
}

/// Contrast floor of `TEXT` on any ground token.
pub const TEXT_ON_GROUND: f32 = 6.0;
/// Contrast floor of a scientist's color on the base ground.
pub const IDENTITY_ON_SNOW: f32 = 3.0;

/// Every rule a token table breaks, as readable lines. Empty when the
/// table passes.
pub fn check(tokens: &[Token], identities: &[Color]) -> Vec<String> {
    let mut out = Vec::new();
    let cap = luminance(SNOW_LIGHT.color());
    for tok in tokens.iter().filter(|t| t.role == Role::Ground) {
        let l = luminance(tok.color());
        if l > cap + 1e-6 {
            out.push(format!(
                "{} is brighter than the ground cap ({l:.3} > {cap:.3})",
                tok.name
            ));
        }
        let c = contrast(palette::TEXT, tok.color());
        if c < TEXT_ON_GROUND {
            out.push(format!("TEXT on {} is {c:.2}:1, under 6:1", tok.name));
        }
    }
    let base = tokens
        .iter()
        .find(|t| t.name == "snow")
        .map_or(SNOW.color(), |t| t.color());
    for (i, id) in identities.iter().enumerate() {
        let c = contrast(*id, base);
        if c < IDENTITY_ON_SNOW {
            out.push(format!("S{i} on snow is {c:.2}:1, under 3:1"));
        }
    }
    out
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn the_token_table_passes_its_rules() {
        let broken = check(&WORLD, &palette::AGENTS_ART);
        assert!(broken.is_empty(), "{broken:#?}");
    }

    #[test]
    fn a_bad_token_fails() {
        // The first mockup draft's ridge color, which dropped TEXT to
        // 4.8:1 and broke the cap.
        let mut table = WORLD;
        table[3] = t("snow_light", 0x56, 0x68, 0x7C, Role::Ground);
        let broken = check(&table, &palette::AGENTS_ART);
        assert!(
            broken.iter().any(|b| b.contains("ground cap")),
            "{broken:?}"
        );
        assert!(broken.iter().any(|b| b.contains("TEXT on snow_light")));
        // A dark identity color fails on snow.
        let broken = check(&WORLD, &[Color::srgb(0.25, 0.3, 0.35)]);
        assert_eq!(broken.len(), 1, "{broken:?}");
    }

    #[test]
    fn contrast_matches_the_spec_table() {
        // art_design.md section 1.1: TEXT on snow 7.5, on soil 13.9.
        assert!((contrast(palette::TEXT, SNOW.color()) - 7.5).abs() < 0.1);
        assert!((contrast(palette::TEXT, SOIL.color()) - 13.9).abs() < 0.1);
    }

    #[test]
    fn classic_keeps_its_six_colors_and_art_leaves_the_amber_band() {
        assert_eq!(
            palette::agent_color_in(false, 0),
            Color::srgb(1.0, 209.0 / 255.0, 102.0 / 255.0)
        );
        for c in palette::AGENTS_ART {
            let h = Hsla::from(c).hue;
            assert!(!(28.0..=47.0).contains(&h), "hue {h} in the amber band");
        }
    }
}
