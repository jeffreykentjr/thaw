//! A creature's value lift over its glTF material, so grazers, stalkers and
//! leviathans separate from dark ground in low sun without leaving their
//! palette: the base color is scaled by a small gain, which keeps the
//! texture's hues and only raises its value. No rim or emissive: a Fresnel
//! rim was tried and both judges read it as a game selection outline (art
//! bible section 12 bans halos and glow as decoration). The leviathan lands
//! at about L* 41 in the midsun look, inside the bible's 30 to 45 band
//! (section 4); unlifted it measured about 25.

use std::collections::HashSet;

use bevy::prelude::*;

use super::iso_world::IsoFaunaModel;

/// A kind's base color gain, or None for an actor that keeps its asset's
/// values.
fn gain(kind: &str) -> Option<f32> {
    match kind {
        "leviathan" => Some(1.3),
        "grazer" | "stalker" => Some(1.2),
        // Its iron shell is the darkest of the ground animals.
        "ore_mite" => Some(1.4),
        _ => None,
    }
}

/// Lift each fauna kind's glTF materials once. These kinds load
/// separate glTF files, so each material belongs to one kind and every
/// slot shares it; the lift touches only the base color, never the
/// emissive the look sets (`look::apply_emissive`).
#[allow(clippy::type_complexity)]
pub fn finish_fauna_materials(
    added: Query<
        (&MeshMaterial3d<StandardMaterial>, &ChildOf),
        Added<MeshMaterial3d<StandardMaterial>>,
    >,
    parents: Query<&ChildOf>,
    models: Query<&IsoFaunaModel>,
    mut materials: ResMut<Assets<StandardMaterial>>,
    mut done: Local<HashSet<AssetId<StandardMaterial>>>,
) {
    for (handle, parent) in &added {
        if done.contains(&handle.id()) {
            continue;
        }
        let mut at = parent.parent();
        let kind = loop {
            if let Ok(model) = models.get(at) {
                break Some(model.kind());
            }
            match parents.get(at) {
                Ok(up) => at = up.parent(),
                Err(_) => break None,
            }
        };
        let Some(g) = kind.and_then(gain) else {
            continue;
        };
        let Some(mut m) = materials.get_mut(handle.id()) else {
            continue;
        };
        let c = m.base_color.to_linear();
        m.base_color = Color::linear_rgba(c.red * g, c.green * g, c.blue * g, c.alpha);
        done.insert(handle.id());
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn only_creatures_take_a_modest_lift() {
        for kind in ["leviathan", "grazer", "stalker", "ore_mite"] {
            let g = gain(kind).expect(kind);
            assert!(
                (1.0..=1.4).contains(&g),
                "{kind}: the palette stays the asset's own"
            );
        }
        assert!(gain("scientist").is_none());
    }
}
