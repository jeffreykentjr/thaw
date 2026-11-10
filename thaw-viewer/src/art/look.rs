//! The game look at full-map zoom (art theme). The map reads as a world
//! first: the station, the resource props, the trails and the scientists.
//! The analysis marks (zone rings and ids, node chips and quantity bars,
//! route lengths, terrain lines and the legend) hide until the analysis
//! layer is on (key A, `--layers analysis`), and every overlay the user
//! turns on (fog, messages, decisions, markers) still draws above the art.

use bevy::prelude::*;

use crate::focus::Layers;
use crate::hud::{LegendKey, MapLegend};
use crate::map::RouteSeg;
use crate::playback::Playback;
use crate::replay::ReplayRes;

use super::{AnalysisOnly, analysis_shown};

fn set_vis(vis: &mut Visibility, on: bool) {
    let target = if on {
        Visibility::Inherited
    } else {
        Visibility::Hidden
    };
    if *vis != target {
        *vis = target;
    }
}

/// Show or hide the analysis marks with the analysis layer.
pub fn show_analysis(
    layers: Res<Layers>,
    added: Query<(), Added<AnalysisOnly>>,
    mut marks: Query<&mut Visibility, With<AnalysisOnly>>,
) {
    if !layers.is_changed() && added.is_empty() {
        return;
    }
    let on = analysis_shown(&layers);
    for mut vis in &mut marks {
        set_vis(&mut vis, on);
    }
}

/// A plain trail is drawn by the ground (`ground.wesl`), so its line hides
/// without the analysis layer. A blocked route keeps its line: the ground
/// does not carry that state.
pub fn update_route_segments(
    replay: Res<ReplayRes>,
    pb: Res<Playback>,
    layers: Res<Layers>,
    mut segs: Query<(&RouteSeg, &mut Visibility)>,
) {
    let routes = replay.try_frame(pb.tick).and_then(|f| f.routes.as_ref());
    let analysis = analysis_shown(&layers);
    for (seg, mut vis) in &mut segs {
        let blocked = seg
            .0
            .and_then(|id| routes.and_then(|rs| rs.iter().find(|r| r.id == id)))
            .is_some_and(|r| !r.ok && r.terrain != "flooded");
        set_vis(&mut vis, analysis || blocked);
    }
}

/// The legend's key hides with the analysis marks; the focus and layers
/// line stays, and the strip hides when it has nothing else to show.
#[allow(clippy::type_complexity)]
pub fn update_legend(
    layers: Res<Layers>,
    mut keys: Query<&mut Node, (With<LegendKey>, Without<MapLegend>)>,
    mut legend: Query<(&mut Node, Option<&Children>), With<MapLegend>>,
    added: Query<(), Added<MapLegend>>,
    others: Query<&Node, (Without<LegendKey>, Without<MapLegend>)>,
) {
    // Anything in the strip that is not the key is the focus and layers
    // line, shown while it has something to say.
    let line_on = legend.iter().next().and_then(|(_, c)| c).is_some_and(|c| {
        c.iter()
            .any(|e| others.get(e).is_ok_and(|n| n.display != Display::None))
    });
    let on = analysis_shown(&layers);
    let display = |on: bool| if on { Display::Flex } else { Display::None };
    if layers.is_changed() || !added.is_empty() {
        for mut node in &mut keys {
            if node.display != display(on) {
                node.display = display(on);
            }
        }
    }
    for (mut node, _) in &mut legend {
        let show = on || line_on;
        if node.display != display(show) {
            node.display = display(show);
        }
    }
}
