//! Fog: what each scientist could see, derived in the viewer from the true
//! state in the frames and the header's parameters (tier "derived",
//! `docs/reboot/ui_design.md` section 2.0).
//!
//! `visible` is a copy of the sim's observation filter
//! (`export_observations` in `thaw-sim/src/systems/output.rs`): a zone is in
//! view when its center is within the effective range, a node when its own
//! position is, a route when either endpoint zone's center is, a teammate
//! and a fauna when their position is, and a stalker only within 30 percent
//! of the range unless it is attacking or retreating. The effective range is
//! the perception range times 0.75 while outpost power is down. Distances
//! are computed as the sim computes them, in f32, and the edge is inclusive.
//! The parity fixture that a thaw-sim test writes
//! (`tests/fixtures/fog_visibility.json`) holds this copy to the sim's.
//!
//! `FogTable` is the derived table built from those sets as frames are
//! pushed: per scientist, the first tick each zone and node came into view,
//! the scripted memory `heuristic_mem` keeps (`SightingMemory` in
//! `tools/baselines/fog_memory.py`: one entry per zone and resource type,
//! overwritten with the quantity seen whenever the node is in view, and
//! predicted as `min(quantity_max, quantity + regen_rate * (t - t_seen))`),
//! and where each teammate was last seen. The viewer reads the true
//! quantity where the controller read a noisy estimate; at the fog
//! configs' noise range the two differ by under 0.2 percent. Everything is
//! evaluated at recorded frame ticks only.

use std::any::Any;
use std::collections::BTreeMap;

use bevy::prelude::*;

use crate::replay::{ChangeList, DerivedTable, EpisodeInfo, Frame, MapData};

/// Stalkers are seen only within this fraction of the range unless they
/// are attacking or retreating (the sim's rule).
pub const STALKER_FRACTION: f32 = 0.3;

/// Distance as the sim computes it (`simulation::distance`).
pub fn distance(a: Vec2, b: Vec2) -> f32 {
    let dx = a.x - b.x;
    let dy = a.y - b.y;
    (dx * dx + dy * dy).sqrt()
}

/// The perception range at this frame: the header's range, times 0.75 with
/// outpost power down. None when the source has no perception range.
pub fn effective_range(episode: &EpisodeInfo, frame: &Frame) -> Option<f32> {
    Some(episode.perception_range? * frame.perception_factor())
}

/// Ids of what one scientist had in view at one frame, each list sorted.
#[derive(Debug, Clone, Default, PartialEq, Eq)]
pub struct Visible {
    pub zones: Vec<u32>,
    pub nodes: Vec<u64>,
    pub routes: Vec<u32>,
    pub agents: Vec<u32>,
    pub fauna: Vec<u32>,
}

/// Whether a fauna of `kind` in `state` at `dist` is in view at `range`.
pub fn fauna_in_view(kind: &str, state: &str, dist: f32, range: f32) -> bool {
    if dist > range {
        return false;
    }
    if kind == "stalker" {
        let visibility_range = range * STALKER_FRACTION;
        return dist <= visibility_range || matches!(state, "attacking" | "retreating");
    }
    true
}

/// What scientist `agent` had in view at `frame`, by the sim's rule. None
/// when the source lacks the perception range or the scientist's position.
pub fn visible(
    episode: &EpisodeInfo,
    map: &MapData,
    frame: &Frame,
    agent: usize,
) -> Option<Visible> {
    let range = effective_range(episode, frame)?;
    let me = frame.agents.get(agent)?;
    let pos = Vec2::new(me.x?, me.y?);
    let within = |p: Vec2| distance(pos, p) <= range;
    let mut out = Visible::default();
    for z in &map.zones {
        if within(Vec2::new(z.x, z.y)) {
            out.zones.push(z.id);
        }
    }
    for n in &map.resources {
        if let Some(p) = n.position()
            && within(p)
        {
            out.nodes.push(n.id);
        }
    }
    for r in &map.routes {
        if let Some(id) = r.id
            && (within(Vec2::from(r.a)) || within(Vec2::from(r.b)))
        {
            out.routes.push(id);
        }
    }
    for (i, other) in frame.agents.iter().enumerate() {
        if i != agent
            && let (Some(x), Some(y)) = (other.x, other.y)
            && within(Vec2::new(x, y))
        {
            out.agents.push(i as u32);
        }
    }
    for f in &frame.fauna {
        let dist = distance(pos, Vec2::new(f.x, f.y));
        if fauna_in_view(&f.kind, &f.state, dist, range) {
            out.fauna.push(f.id);
        }
    }
    out.zones.sort_unstable();
    out.nodes.sort_unstable();
    out.routes.sort_unstable();
    out.fauna.sort_unstable();
    Some(out)
}

/// One remembered node: what the scientist saw and when.
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct Remembered {
    pub node: u64,
    /// Tick the node was last in view.
    pub tick: u64,
    /// Quantity then.
    pub quantity: f32,
    pub quantity_max: f32,
    pub regen_rate: f32,
}

impl Remembered {
    /// `NodeRecord.predicted`: the quantity seen plus regrowth since,
    /// capped at the node's maximum when it has one.
    pub fn predicted(&self, now: u64) -> f32 {
        let grown = self.quantity + self.regen_rate * now.saturating_sub(self.tick) as f32;
        if self.quantity_max > 0.0 {
            grown.min(self.quantity_max)
        } else {
            grown
        }
    }
}

/// `SightingMemory`'s key: zone and resource type (snake_case here).
pub type MemoryKey = (u32, String);

/// Where a teammate was when this scientist last saw it.
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct Sighting {
    pub tick: u64,
    pub at: Vec2,
}

/// One scientist's derived fog state.
#[derive(Debug, Clone, Default)]
pub struct AgentFog {
    /// First tick each zone was in view.
    pub zone_first: BTreeMap<u32, u64>,
    /// First tick each node was in view.
    pub node_first: BTreeMap<u64, u64>,
    /// Scripted memory, one change list per key.
    pub memory: BTreeMap<MemoryKey, ChangeList<Remembered>>,
    /// Last sighting of each teammate.
    pub teammates: BTreeMap<u32, ChangeList<Sighting>>,
}

impl AgentFog {
    /// Zones seen at or before `tick`.
    pub fn zones_seen(&self, tick: u64) -> Vec<u32> {
        self.zone_first
            .iter()
            .filter(|(_, first)| **first <= tick)
            .map(|(z, _)| *z)
            .collect()
    }

    /// The memory at `tick`, in key order.
    pub fn memory_at(&self, tick: u64) -> Vec<(&MemoryKey, Remembered)> {
        self.memory
            .iter()
            .filter_map(|(k, c)| c.at(tick).map(|r| (k, *r)))
            .collect()
    }

    /// What the memory holds for a node at `tick`, by the node's key.
    pub fn remembered(&self, key: &MemoryKey, tick: u64) -> Option<Remembered> {
        self.memory.get(key).and_then(|c| c.at(tick)).copied()
    }

    pub fn teammate(&self, other: u32, tick: u64) -> Option<Sighting> {
        self.teammates.get(&other).and_then(|c| c.at(tick)).copied()
    }
}

/// Per-scientist fog derived from the frames, plus the team's first
/// sightings. Registered with the model by the fog overlay.
#[derive(Debug, Clone, Default)]
pub struct FogTable {
    pub agents: Vec<AgentFog>,
    /// First tick any scientist had each zone in view.
    pub team_zone_first: BTreeMap<u32, u64>,
    pub team_node_first: BTreeMap<u64, u64>,
    /// The table has seen a frame it could evaluate (the source carries a
    /// perception range).
    pub derived_any: bool,
}

impl FogTable {
    pub fn agent(&self, k: usize) -> Option<&AgentFog> {
        self.agents.get(k)
    }

    /// Zones any scientist saw at or before `tick`.
    pub fn team_zones_seen(&self, tick: u64) -> usize {
        self.team_zone_first
            .values()
            .filter(|t| **t <= tick)
            .count()
    }
}

impl DerivedTable for FogTable {
    fn push(&mut self, episode: &EpisodeInfo, map: &MapData, frame: &Frame) {
        let tick = frame.tick;
        for k in 0..frame.agents.len() {
            let Some(seen) = visible(episode, map, frame, k) else {
                continue;
            };
            self.derived_any = true;
            if self.agents.len() <= k {
                self.agents.resize_with(k + 1, AgentFog::default);
            }
            let fog = &mut self.agents[k];
            for z in &seen.zones {
                fog.zone_first.entry(*z).or_insert(tick);
                self.team_zone_first.entry(*z).or_insert(tick);
            }
            for id in &seen.nodes {
                fog.node_first.entry(*id).or_insert(tick);
                self.team_node_first.entry(*id).or_insert(tick);
                let Some(node) = map.resources.iter().find(|n| n.id == *id) else {
                    continue;
                };
                let Some(q) = frame
                    .nodes
                    .as_ref()
                    .and_then(|ns| ns.iter().find(|n| n.id == *id))
                    .map(|n| n.q)
                else {
                    continue;
                };
                let key = (node.zone_id, node.resource_type.clone());
                fog.memory.entry(key).or_default().set(
                    tick,
                    Remembered {
                        node: *id,
                        tick,
                        quantity: q,
                        quantity_max: node.quantity_max.unwrap_or(0.0),
                        regen_rate: node.regen_rate.unwrap_or(0.0),
                    },
                );
            }
            for j in &seen.agents {
                let Some(other) = frame.agents.get(*j as usize) else {
                    continue;
                };
                if let (Some(x), Some(y)) = (other.x, other.y) {
                    fog.teammates.entry(*j).or_default().set(
                        tick,
                        Sighting {
                            tick,
                            at: Vec2::new(x, y),
                        },
                    );
                }
            }
        }
    }

    fn truncate_from(&mut self, tick: u64) {
        for fog in &mut self.agents {
            fog.zone_first.retain(|_, t| *t < tick);
            fog.node_first.retain(|_, t| *t < tick);
            for c in fog.memory.values_mut() {
                c.truncate_from(tick);
            }
            fog.memory.retain(|_, c| !c.is_empty());
            for c in fog.teammates.values_mut() {
                c.truncate_from(tick);
            }
            fog.teammates.retain(|_, c| !c.is_empty());
        }
        self.team_zone_first.retain(|_, t| *t < tick);
        self.team_node_first.retain(|_, t| *t < tick);
    }

    fn clear(&mut self) {
        *self = FogTable::default();
    }

    fn clone_box(&self) -> Box<dyn DerivedTable> {
        Box::new(self.clone())
    }

    fn as_any(&self) -> &dyn Any {
        self
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::replay::{AgentFrame, FaunaFrame, NodeFrame, Replay, ResourceNode, Route, Zone};

    fn zone(id: u32, x: f32, y: f32) -> Zone {
        Zone {
            id,
            name: format!("Zone {id}"),
            x,
            y,
            is_outpost: id == 0,
            terrain: None,
        }
    }

    fn node(id: u64, zone_id: u32, rtype: &str, x: f32, y: f32) -> ResourceNode {
        ResourceNode {
            id,
            zone_id,
            resource_type: rtype.into(),
            quantity_max: Some(80.0),
            requires_thaw_level: 0.0,
            x: Some(x),
            y: Some(y),
            regen_rate: Some(0.5),
            quality: Some(1.0),
        }
    }

    fn at(x: f32, y: f32) -> AgentFrame {
        AgentFrame {
            x: Some(x),
            y: Some(y),
            ..default()
        }
    }

    /// Zone 0 at the origin, zone 1 at (60, 0) (exactly R from the origin),
    /// zone 2 at (61, 0); zone 3's node sits 30 units off its center.
    fn model() -> Replay {
        let mut r = Replay::default();
        r.episode.perception_range = Some(60.0);
        r.map.zones = vec![
            zone(0, 0.0, 0.0),
            zone(1, 60.0, 0.0),
            zone(2, 61.0, 0.0),
            zone(3, 0.0, 100.0),
        ];
        r.map.routes = vec![
            Route {
                id: Some(0),
                a: [0.0, 0.0],
                b: [0.0, 100.0],
                length: Some(100.0),
            },
            Route {
                id: Some(1),
                a: [61.0, 0.0],
                b: [0.0, 100.0],
                length: None,
            },
        ];
        r.map.resources = vec![
            node(10, 1, "cryo_crystal", 60.0, 0.0),
            node(11, 3, "geothermal_ore", 0.0, 70.0),
        ];
        r
    }

    fn frame(tick: u64, agents: Vec<AgentFrame>) -> Frame {
        Frame {
            tick,
            agents,
            nodes: Some(vec![
                NodeFrame {
                    id: 10,
                    q: 40.0,
                    acc: true,
                    by: None,
                },
                NodeFrame {
                    id: 11,
                    q: 20.0,
                    acc: true,
                    by: None,
                },
            ]),
            ..default()
        }
    }

    #[test]
    fn range_edge_is_inclusive() {
        let r = model();
        let v = visible(&r.episode, &r.map, &frame(1, vec![at(0.0, 0.0)]), 0).unwrap();
        assert_eq!(v.zones, vec![0, 1], "exactly R in, R + 1 out");
        assert_eq!(v.nodes, vec![10]);
    }

    #[test]
    fn nodes_are_tested_by_their_own_position() {
        let r = model();
        // 35 from node 11, 65 from zone 3's center.
        let v = visible(&r.episode, &r.map, &frame(1, vec![at(0.0, 35.0)]), 0).unwrap();
        assert!(v.nodes.contains(&11));
        assert!(!v.zones.contains(&3));
    }

    #[test]
    fn power_down_shrinks_the_range() {
        let r = model();
        let mut f = frame(1, vec![at(0.0, 0.0)]);
        f.power_ok = Some(false);
        assert_eq!(effective_range(&r.episode, &f), Some(45.0));
        let v = visible(&r.episode, &r.map, &f, 0).unwrap();
        assert_eq!(v.zones, vec![0]);
        assert!(v.nodes.is_empty());
        // Unknown power status is no penalty.
        f.power_ok = None;
        assert_eq!(effective_range(&r.episode, &f), Some(60.0));
    }

    #[test]
    fn routes_are_seen_by_either_endpoint() {
        let r = model();
        // Near zone 3 only: route 0 (0 to 3) and route 1 (2 to 3).
        let v = visible(&r.episode, &r.map, &frame(1, vec![at(0.0, 95.0)]), 0).unwrap();
        assert_eq!(v.routes, vec![0, 1]);
        // At the origin: route 0 by its zone 0 end; route 1's ends are 61
        // and 100 away.
        let v = visible(&r.episode, &r.map, &frame(1, vec![at(0.0, 0.0)]), 0).unwrap();
        assert_eq!(v.routes, vec![0]);
    }

    #[test]
    fn stalkers_are_seen_within_thirty_percent_unless_attacking_or_retreating() {
        for (state, near, far) in [
            ("patrolling", true, false),
            ("lurking", true, false),
            ("hunting", true, false),
            ("attacking", true, true),
            ("retreating", true, true),
        ] {
            // 25 and 35 percent of 60.
            assert_eq!(fauna_in_view("stalker", state, 15.0, 60.0), near, "{state}");
            assert_eq!(fauna_in_view("stalker", state, 21.0, 60.0), far, "{state}");
            assert!(!fauna_in_view("stalker", state, 61.0, 60.0));
        }
        assert!(
            fauna_in_view("stalker", "patrolling", 18.0, 60.0),
            "edge inclusive"
        );
        assert!(fauna_in_view("grazer", "patrolling", 50.0, 60.0));
        // With power down, 15 is past 30 percent of 45.
        assert!(!fauna_in_view("stalker", "patrolling", 15.0, 45.0));
        let r = model();
        let mut f = frame(1, vec![at(0.0, 0.0), at(0.0, 60.0), at(0.0, 60.5)]);
        f.fauna = vec![FaunaFrame {
            id: 4,
            kind: "stalker".into(),
            x: 21.0,
            y: 0.0,
            state: "attacking".into(),
            zone: None,
            ..Default::default()
        }];
        let v = visible(&r.episode, &r.map, &f, 0).unwrap();
        assert_eq!(v.fauna, vec![4]);
        assert_eq!(v.agents, vec![1], "teammates by the same range, edge in");
    }

    // ------------------------------------------------------------------
    // Parity with the sim (docs/reboot/ui_design.md section 3.5). The
    // fixtures are written by the thaw-sim test
    // fog_visibility_fixture_is_current and by
    // tools/viewer/fog_parity_memory.py; both check that they are current.
    // ------------------------------------------------------------------

    fn fixture(name: &str) -> serde_json::Value {
        let path = std::path::Path::new(env!("CARGO_MANIFEST_DIR"))
            .join("tests/fixtures")
            .join(name);
        let text = std::fs::read_to_string(&path)
            .unwrap_or_else(|e| panic!("cannot read {}: {e}", path.display()));
        serde_json::from_str(&text).expect("fixture parses")
    }

    /// The fixture's spectator messages through the adapter, with the fog
    /// table registered before the first frame as the viewer does.
    fn fixture_model(fx: &serde_json::Value) -> Replay {
        let mut r = Replay::default();
        r.register::<FogTable>();
        for m in fx["messages"].as_array().unwrap() {
            let msg: thaw_protocol::SpectatorMessage =
                serde_json::from_value(m.clone()).expect("spectator message");
            crate::adapter::apply(&mut r, msg);
        }
        r
    }

    fn ids(v: &serde_json::Value) -> Vec<u64> {
        v.as_array()
            .unwrap()
            .iter()
            .map(|x| x.as_u64().unwrap())
            .collect()
    }

    #[test]
    fn fog_parity_visible_sets_equal_the_sims_observations() {
        let fx = fixture("fog_visibility.json");
        let r = fixture_model(&fx);
        let obs = fx["observations"].as_array().unwrap();
        assert!(obs.len() >= 100, "the fixture covers the scripted path");
        let mut power_down = 0;
        for o in obs {
            let tick = o["tick"].as_u64().unwrap();
            let agent = o["agent"].as_u64().unwrap() as usize;
            let frame = r
                .frames
                .iter()
                .find(|f| f.tick == tick)
                .unwrap_or_else(|| panic!("no frame at tick {tick}"));
            assert_eq!(
                frame.power_ok == Some(false),
                o["power_down"].as_bool().unwrap(),
                "power status at tick {tick}"
            );
            power_down += usize::from(frame.power_ok == Some(false));
            let v = visible(&r.episode, &r.map, frame, agent).unwrap();
            let at = format!("tick {tick}, S{agent}");
            assert_eq!(
                v.zones.iter().map(|z| *z as u64).collect::<Vec<_>>(),
                ids(&o["zones"]),
                "zones at {at}"
            );
            assert_eq!(v.nodes, ids(&o["nodes"]), "nodes at {at}");
            assert_eq!(
                v.routes.iter().map(|z| *z as u64).collect::<Vec<_>>(),
                ids(&o["routes"]),
                "routes at {at}"
            );
            assert_eq!(
                v.agents.iter().map(|z| *z as u64).collect::<Vec<_>>(),
                ids(&o["agents"]),
                "agents at {at}"
            );
            assert_eq!(
                v.fauna.iter().map(|z| *z as u64).collect::<Vec<_>>(),
                ids(&o["fauna"]),
                "fauna at {at}"
            );
        }
        assert!(power_down > 0, "the path runs with power down");
    }

    #[test]
    fn fog_parity_memory_matches_sighting_memory() {
        let fx = fixture("fog_visibility.json");
        let r = fixture_model(&fx);
        let expected = fixture("fog_memory.json");
        let table = r.table::<FogTable>().unwrap();
        // The noise bound: estimates are off by at most 0.3 * distance /
        // noise range of the quantity, and distance is at most the range
        // (both scale by 0.75 with power down, so their ratio holds).
        let range = r.episode.perception_range.unwrap();
        let noise = r.episode.perception_noise_range.unwrap_or(range);
        let bound = 0.3 * range / noise;
        let mut compared = 0;
        let mut stale = 0;
        for row in expected["rows"].as_array().unwrap() {
            let tick = row["tick"].as_u64().unwrap();
            let agent = row["agent"].as_u64().unwrap() as usize;
            let at = format!("tick {tick}, S{agent}");
            let fog = table.agent(agent).expect("scientist in the table");
            assert_eq!(
                fog.zones_seen(tick)
                    .iter()
                    .map(|z| *z as u64)
                    .collect::<Vec<_>>(),
                ids(&row["zones_seen"]),
                "zones seen at {at}"
            );
            let mine = fog.memory_at(tick);
            let theirs = row["nodes"].as_array().unwrap();
            let keys: Vec<(u32, String)> = theirs
                .iter()
                .map(|n| {
                    (
                        n["zone"].as_u64().unwrap() as u32,
                        crate::adapter::snake_case(n["resource_type"].as_str().unwrap()),
                    )
                })
                .collect();
            assert_eq!(
                mine.iter().map(|(k, _)| (*k).clone()).collect::<Vec<_>>(),
                keys,
                "memory keys at {at}"
            );
            for ((_, m), n) in mine.iter().zip(theirs) {
                assert_eq!(m.tick, n["tick"].as_u64().unwrap(), "seen tick at {at}");
                assert_eq!(Some(m.node), n["node_id"].as_u64(), "node at {at}");
                let q = n["quantity"].as_f64().unwrap() as f32;
                assert!(
                    (m.quantity - q).abs() <= m.quantity * bound + 1e-3,
                    "quantity at {at}: viewer {} vs memory {q}",
                    m.quantity
                );
                let p = n["predicted"].as_f64().unwrap() as f32;
                let mp = m.predicted(tick);
                assert!(
                    (mp - p).abs() <= mp * bound + 1e-3,
                    "prediction at {at}: viewer {mp} vs memory {p}"
                );
                if (mp - frame_quantity(&r, tick, m.node)).abs() > 1.0 {
                    stale += 1;
                }
                compared += 1;
            }
        }
        assert!(compared > 50, "memory entries compared: {compared}");
        assert!(stale > 0, "the path leaves some memory stale");
    }

    fn frame_quantity(r: &Replay, tick: u64, node: u64) -> f32 {
        r.frames
            .iter()
            .find(|f| f.tick == tick)
            .and_then(|f| f.nodes.as_ref())
            .and_then(|ns| ns.iter().find(|n| n.id == node))
            .map(|n| n.q)
            .unwrap()
    }

    #[test]
    fn table_remembers_first_sightings_memory_and_teammates() {
        let mut r = model();
        r.register::<FogTable>();
        // S0 at the origin sees node 10; S1 far away sees nothing.
        r.push_frame(frame(4, vec![at(0.0, 0.0), at(500.0, 500.0)]));
        let mut f = frame(8, vec![at(-100.0, 0.0), at(500.0, 500.0)]);
        f.nodes.as_mut().unwrap()[0].q = 5.0;
        r.push_frame(f);
        let t = r.table::<FogTable>().unwrap();
        let s0 = t.agent(0).unwrap();
        assert_eq!(s0.zone_first.get(&1), Some(&4));
        assert_eq!(s0.zones_seen(8), vec![0, 1]);
        let key = (1, "cryo_crystal".to_string());
        let mem = s0.remembered(&key, 8).unwrap();
        assert_eq!((mem.tick, mem.quantity), (4, 40.0), "stale: seen at 40");
        assert_eq!(mem.predicted(8), 42.0);
        assert_eq!(mem.predicted(1000), 80.0, "capped");
        assert!(s0.remembered(&key, 3).is_none());
        assert!(t.agent(1).unwrap().memory.is_empty());
        assert_eq!(t.team_zones_seen(8), 2);
        assert!(s0.teammate(1, 8).is_none());
        // A rewind drops what the lost frames derived.
        r.push_frame(frame(4, vec![at(500.0, 500.0), at(500.0, 500.0)]));
        let t = r.table::<FogTable>().unwrap();
        assert!(t.agent(0).unwrap().memory.is_empty());
        assert_eq!(t.team_zones_seen(100), 0);
    }
}
