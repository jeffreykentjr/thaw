//! Offline seat projection for P6 captures.
//!
//! Feed one filtered seat view after its sim tick, then render the returned
//! frame and fog at that exact tick. The caller never supplies spectator state.
//! A capture is available only for the latest view; advancing the projection
//! may grow the known map, so earlier ticks must be captured before advancing.
//! A session with several views at one tick must select its final view first.

use thaw_protocol::seat::{SeatHello, SeatView};

use crate::overlay_fog::FogView;
use crate::replay::{Frame, Replay};

use super::model::{self, SeatFrame, SeatFrames, SeatWorld};

#[allow(
    dead_code,
    reason = "P6 offline capture registration follows this projection slice"
)]
pub struct OfflineSeatProjection {
    hello: SeatHello,
    replay: Replay,
    world: SeatWorld,
    frames: SeatFrames,
}

/// The viewer inputs for one post-tick seat frame. `replay` contains only
/// knowledge this seat had by `tick`; `frame` and `fog` share that tick.
#[allow(
    dead_code,
    reason = "P6 offline capture registration follows this projection slice"
)]
pub struct SeatCapture<'a> {
    pub tick: u64,
    pub replay: &'a Replay,
    pub frame: &'a Frame,
    pub seat_frame: &'a SeatFrame,
    pub fog: FogView,
}

#[allow(
    dead_code,
    reason = "P6 offline capture registration follows this projection slice"
)]
impl OfflineSeatProjection {
    pub fn new(hello: SeatHello) -> Self {
        let (replay, world) = model::replay_from_hello(&hello);
        Self {
            hello,
            replay,
            world,
            frames: SeatFrames::default(),
        }
    }

    /// Accept exactly one filtered observation for a tick. Gaps are allowed;
    /// attempting to capture one of the missing ticks is an error.
    pub fn push_view(&mut self, view: &SeatView) -> Result<SeatCapture<'_>, String> {
        if view.obs.agent.id != self.hello.seat {
            return Err(format!(
                "seat view scientist {} differs from projection seat {}",
                view.obs.agent.id, self.hello.seat
            ));
        }
        if view.tick != view.obs.tick {
            return Err(format!(
                "seat view tick {} differs from observation tick {}",
                view.tick, view.obs.tick
            ));
        }
        if let Some(last) = self.replay.frames.last()
            && view.tick <= last.tick
        {
            return Err(format!(
                "seat view tick {} is not after prior tick {}",
                view.tick, last.tick
            ));
        }
        if self.replay.subsystems.is_empty() {
            self.replay.subsystems = model::subsystems(&view.obs);
        }
        if model::grow_nodes(&mut self.replay, &view.obs) {
            self.replay.generation += 1;
        }
        let (frame, seat_frame) = model::frames_from_view(
            &self.replay,
            &mut self.world,
            &self.hello,
            view.tick,
            &view.obs,
        );
        self.replay.push_frame(frame);
        self.frames.push(seat_frame);
        Ok(self
            .capture_at(view.tick)
            .expect("the view just added a frame"))
    }

    /// Only the latest exact tick is safe for capture. No stale frame or
    /// interpolated playhead state is returned for a missing tick.
    pub fn capture_at(&self, tick: u64) -> Option<SeatCapture<'_>> {
        let frame = self.replay.frames.last()?;
        let seat_frame = self.frames.0.last()?;
        if frame.tick != tick || seat_frame.tick != tick {
            return None;
        }
        Some(SeatCapture {
            tick,
            replay: &self.replay,
            frame,
            seat_frame,
            fog: self.frames.fog_view(tick as f32, self.hello.seat as usize),
        })
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::seat::fixtures;
    use thaw_protocol::seat::SeatServerMessage;

    fn fixture() -> (SeatHello, Vec<SeatView>) {
        let mut hello = None;
        let mut views = Vec::new();
        for message in fixtures::session() {
            match message {
                SeatServerMessage::Hello(h) => hello = Some(h),
                SeatServerMessage::View(v) => views.push(v),
                _ => {}
            }
        }
        (hello.expect("fixture hello"), views)
    }

    #[test]
    fn capture_requires_the_same_post_tick_view_and_has_no_stale_fallback() {
        let (hello, views) = fixture();
        let seat = hello.seat;
        let mut projection = OfflineSeatProjection::new(hello);
        let first = &views[0];
        assert!(projection.capture_at(first.tick).is_none());
        let mut misrouted = first.clone();
        misrouted.obs.agent.id = seat + 1;
        assert!(matches!(projection.push_view(&misrouted),
                         Err(error) if error.contains("projection seat")));
        assert!(projection.capture_at(first.tick).is_none());
        let captured = projection.push_view(first).unwrap();
        assert_eq!(captured.tick, first.tick);
        assert_eq!(captured.frame.tick, first.obs.tick);
        assert_eq!(captured.seat_frame.tick, first.obs.tick);
        assert!(captured.fog.on);
        assert!(projection.capture_at(first.tick + 1).is_none());
        assert!(projection.push_view(first).is_err(), "duplicate tick");
        let mut misaligned = views[1].clone();
        misaligned.obs.tick += 1;
        assert!(projection.push_view(&misaligned).is_err());
    }

    #[test]
    fn filtered_view_rejects_hidden_truth_and_keeps_unknown_route_defaults() {
        let (hello, views) = fixture();
        let view = &views[0];
        let hidden_route = hello
            .episode
            .routes
            .iter()
            .find(|r| {
                !view
                    .obs
                    .visible_routes
                    .iter()
                    .any(|visible| visible.route_id == Some(r.route_id))
            })
            .expect("a route is out of view");
        let hidden_zone = hello
            .episode
            .zones
            .iter()
            .find(|z| view.obs.unseen_zones.contains(&z.zone_id))
            .expect("a zone is unseen");
        let baseline = serde_json::to_value(view).unwrap();
        assert!(serde_json::from_value::<SeatView>(baseline.clone()).is_ok());
        for hidden in [
            serde_json::json!({"route_id": 7, "terrain": "frozen", "traversable": true,
                               "zone_thaw": 0.0}),
            serde_json::json!({"route_id": 7, "terrain": "flooded", "traversable": false,
                               "zone_thaw": 1.0}),
        ] {
            let mut leaked = baseline.clone();
            leaked["obs"]["hidden_route_and_world_truth"] = hidden;
            assert!(
                serde_json::from_value::<SeatView>(leaked).is_err(),
                "hidden truth cannot enter a filtered seat observation"
            );
        }
        // This checks the typed projection boundary and fixed inputs. The
        // renderer's hidden-world pixel comparison is a separate P6-UI-1 gate.
        let mut first = OfflineSeatProjection::new(hello.clone());
        let mut second = OfflineSeatProjection::new(hello.clone());
        let a = first.push_view(view).unwrap();
        let b = second.push_view(view).unwrap();
        assert_eq!(a.tick, b.tick);
        let route = a
            .frame
            .routes
            .as_ref()
            .unwrap()
            .iter()
            .find(|r| r.id == hidden_route.route_id)
            .unwrap();
        assert_eq!(route.terrain, hidden_route.initial_terrain);
        assert_eq!(route.ok, hidden_route.initial_traversable);
        let zone = a
            .frame
            .zones
            .as_ref()
            .unwrap()
            .iter()
            .find(|z| z.id == hidden_zone.zone_id)
            .unwrap();
        assert_eq!(zone.terrain, hidden_zone.initial_terrain);
        assert_eq!(format!("{:?}", a.replay.map), format!("{:?}", b.replay.map));
        assert_eq!(format!("{:?}", a.frame), format!("{:?}", b.frame));
        assert_eq!(a.seat_frame, b.seat_frame);
        assert_eq!(a.fog, b.fog);
    }
}
