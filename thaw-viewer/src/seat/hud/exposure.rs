//! Exposure gauges for the scientists the player commands, and a warning
//! before exposure takes hold. Absent from missions without exposure.
//!
//! A companion's exposure is not in the player's view, so it has no gauge.

use super::instrument::{PAPER, RAIL, WARNING};
use super::*;
use crate::seat::treatment;
use std::collections::BTreeMap;
use thaw_protocol::seat::{SeatControlledScientist, SeatEpisode};

pub(super) fn install(app: &mut App) {
    app.init_resource::<Watch>().add_systems(
        Update,
        (watch, draw).chain().run_if(resource_exists::<LocalPanels>),
    );
}

#[derive(Clone, Copy, Debug, Default)]
struct Trend {
    level: f64,
    tick: u64,
    /// Change per tick over the last two views.
    rate: f64,
}

/// How fast each scientist's exposure is changing.
#[derive(Resource, Default)]
struct Watch {
    session: String,
    tick: u64,
    crew: BTreeMap<u32, Trend>,
}

impl Watch {
    fn read(&mut self, session: &str, obs: &SeatObservation) {
        if self.session != session || obs.tick < self.tick {
            *self = Self {
                session: session.into(),
                ..default()
            };
        }
        self.tick = obs.tick;
        for one in &obs.controlled_scientists {
            let Some(level) = one.exposure else { continue };
            let last = self.crew.get(&one.scientist).copied();
            let rate = match last {
                Some(last) if obs.tick > last.tick => {
                    (level - last.level) / (obs.tick - last.tick) as f64
                }
                Some(last) => last.rate,
                None => 0.0,
            };
            self.crew.insert(
                one.scientist,
                Trend {
                    level,
                    tick: obs.tick,
                    rate,
                },
            );
        }
    }
}

/// How a scientist is, the most pressing first.
#[derive(Clone, Copy, Debug, PartialEq, PartialOrd)]
enum State {
    /// No longer follows orders.
    Lost,
    /// Orders can go astray.
    Affected,
    /// Ticks until exposure takes hold at the present rate.
    Rising(u64),
    /// Ticks of treatment left.
    Treated(u64),
    Well,
}

fn state(
    one: &SeatControlledScientist,
    ep: &SeatEpisode,
    obs: &SeatObservation,
    watch: &Watch,
) -> State {
    let treated = obs
        .quarantined_until
        .iter()
        .flatten()
        .find(|q| q.agent_id == one.scientist)
        .and_then(|q| q.until_tick)
        .filter(|until| *until > obs.tick);
    if let Some(until) = treated {
        return State::Treated(until - obs.tick);
    }
    match one.corruption_phase.as_deref() {
        Some("assimilated") => return State::Lost,
        Some("blending") => return State::Affected,
        _ => {}
    }
    let (Some(rules), Some(trend)) = (ep.exposure.as_ref(), watch.crew.get(&one.scientist)) else {
        return State::Well;
    };
    if trend.rate <= 0.0 {
        return State::Well;
    }
    let ticks = ((rules.onset - trend.level).max(0.0) / trend.rate).ceil() as u64;
    // A gauge that fills only after the shift is over is no warning.
    let left = ep.max_ticks.map(|end| end.saturating_sub(obs.tick));
    if left.is_some_and(|left| ticks > left) {
        State::Well
    } else {
        State::Rising(ticks)
    }
}

/// Exposure as a share of the level where it takes hold.
fn share(one: &SeatControlledScientist, ep: &SeatEpisode) -> Option<f32> {
    let rules = ep.exposure.as_ref()?;
    Some((one.exposure? / rules.onset).clamp(0.0, 1.0) as f32)
}

/// Rounded down, so a gauge reads full only once exposure has taken hold.
fn percent(share: f32) -> String {
    format!("{:.0}%", (share * 100.0).floor())
}

fn sentence(state: State, ep: &SeatEpisode, pace: f32) -> Option<String> {
    let treat = match ep.exposure.as_ref().and_then(|e| e.treatment.as_ref()) {
        Some(_) => ". Treat from Nansen",
        None => "",
    };
    Some(match state {
        State::Lost => format!("no longer follows orders{treat}"),
        State::Affected => format!("orders may go astray{treat}"),
        State::Rising(ticks) => format!("affected in {} at this rate", words::span(ticks, pace)),
        State::Treated(ticks) => format!(
            "in treatment for {}, {}",
            words::span(ticks, pace),
            treatment::limits(ep)
        ),
        State::Well => return None,
    })
}

/// What a teammate's place in the crew row says: how exposed they are, or why
/// they can't simply be sent out.
fn standing(state: State, share: f32) -> String {
    match state {
        State::Lost => "Unresponsive".into(),
        State::Affected => "Affected".into(),
        State::Treated(_) => "In treatment".into(),
        State::Rising(_) | State::Well => format!("{} exposed", percent(share)),
    }
}

fn capital(text: String) -> String {
    let mut chars = text.chars();
    chars
        .next()
        .map(|c| c.to_uppercase().chain(chars).collect())
        .unwrap_or_default()
}

/// The selected scientist's line.
fn own_line(obs: &SeatObservation, ep: &SeatEpisode, watch: &Watch, pace: f32) -> Option<String> {
    let own = obs
        .controlled_scientists
        .iter()
        .find(|s| s.scientist == obs.agent.id)?;
    sentence(state(own, ep, obs, watch), ep, pace).map(capital)
}

/// The most pressing of the others. A slow rise far from the limit can wait.
fn crew_line(obs: &SeatObservation, ep: &SeatEpisode, watch: &Watch, pace: f32) -> Option<String> {
    obs.controlled_scientists
        .iter()
        .filter(|s| s.scientist != obs.agent.id)
        .map(|s| (s, state(s, ep, obs, watch)))
        .filter(|(s, state)| match state {
            State::Rising(_) => share(s, ep).is_some_and(high),
            State::Well => false,
            _ => true,
        })
        .min_by(|a, b| a.1.partial_cmp(&b.1).unwrap_or(std::cmp::Ordering::Equal))
        .and_then(|(s, state)| {
            let name = words::scientist_name(s.scientist as usize);
            Some(format!("{name}: {}", sentence(state, ep, pace)?))
        })
}

/// As close to the limit as a low reserve is to empty.
fn high(share: f32) -> bool {
    share >= 1.0 - tokens::LOW_FRACTION
}

/// Whose exposure an element shows.
#[derive(Component, Clone, Copy)]
enum Whose {
    Own,
    Mate(usize),
}

#[derive(Component)]
struct Gauge;
#[derive(Component)]
struct Level;
#[derive(Component)]
struct Percent;
/// A warning line: the selected scientist's, or the crew's.
#[derive(Component)]
struct Line;

fn track(p: &mut ChildSpawnerCommands, whose: Whose, height: f32) {
    p.spawn((
        Node {
            height: Val::Px(height),
            flex_grow: 1.0,
            ..default()
        },
        BackgroundColor(RAIL),
    ))
    .with_child((
        whose,
        Level,
        Node {
            height: Val::Percent(100.0),
            width: Val::Percent(0.0),
            ..default()
        },
        BackgroundColor(PAPER),
    ));
}

/// The gauge and warning under the selected scientist's readings.
pub(super) fn own(p: &mut ChildSpawnerCommands, kit: &UiKit) {
    p.spawn((
        Whose::Own,
        Gauge,
        Node {
            display: Display::None,
            ..hbox(8.0)
        },
    ))
    .with_children(|r| {
        r.spawn(kit.text("Exposure", Face::Strong, 17.0, PAPER));
        track(r, Whose::Own, 9.0);
        r.spawn((
            Whose::Own,
            Percent,
            kit.text("", Face::Strong, 18.0, PAPER),
            TextLayout::justify(Justify::Right),
            Node {
                width: Val::Px(52.0),
                ..default()
            },
        ));
    });
    p.spawn((
        Whose::Own,
        Line,
        kit.text("", Face::Strong, 17.0, WARNING),
        Node {
            display: Display::None,
            ..default()
        },
    ));
}

/// A teammate's place in the crew row, gone when there is no such teammate.
#[derive(Component)]
pub(super) struct Slot(pub usize);

/// The gauge under a teammate's name.
pub(super) fn mate(p: &mut ChildSpawnerCommands, kit: &UiKit, i: usize) {
    p.spawn((
        Whose::Mate(i),
        Gauge,
        Node {
            display: Display::None,
            padding: UiRect::right(Val::Px(10.0)),
            ..column(2.0)
        },
    ))
    .with_children(|c| {
        c.spawn(hbox(0.0))
            .with_children(|r| track(r, Whose::Mate(i), 7.0));
        c.spawn((
            Whose::Mate(i),
            Percent,
            kit.text("", Face::Body, 16.0, PAPER),
        ));
    });
}

/// The warning for the crew.
pub(super) fn crew(p: &mut ChildSpawnerCommands, kit: &UiKit) {
    p.spawn((
        Whose::Mate(usize::MAX),
        Line,
        kit.text("", Face::Strong, 17.0, WARNING),
        Node {
            display: Display::None,
            ..default()
        },
    ));
}

fn watch(seat: Res<SeatRes>, mut watch: ResMut<Watch>) {
    if let (Some(hello), Some(view)) = (seat.hello.as_ref(), seat.latest.as_ref())
        && hello.episode.exposure.is_some()
        && (view.obs.tick != watch.tick || hello.session_id != watch.session)
    {
        watch.read(&hello.session_id, &view.obs);
    }
}

#[allow(clippy::type_complexity)]
fn draw(
    seat: Res<SeatRes>,
    watch: Res<Watch>,
    mut gauges: Query<(&Whose, &mut Node), (With<Gauge>, Without<Level>, Without<Line>)>,
    mut slots: Query<(&Slot, &mut Node), (Without<Gauge>, Without<Level>, Without<Line>)>,
    mut levels: Query<(&Whose, &mut Node, &mut BackgroundColor), With<Level>>,
    mut texts: Query<(&Whose, &mut Text, &mut TextColor), (With<Percent>, Without<Line>)>,
    mut lines: Query<(&Whose, &mut Text, &mut Node), (With<Line>, Without<Level>)>,
) {
    let (Some(hello), Some(view)) = (seat.hello.as_ref(), seat.latest.as_ref()) else {
        return;
    };
    let (ep, obs) = (&hello.episode, &view.obs);
    let pace = hello.arm.pace_tps as f32;
    let on = ep.exposure.is_some();
    let who = |whose: &Whose| {
        let id = match whose {
            Whose::Own => obs.agent.id,
            Whose::Mate(i) => teammate(hello, *i)?.agent_id,
        };
        obs.controlled_scientists.iter().find(|s| s.scientist == id)
    };
    let reading = |whose: &Whose| {
        let one = who(whose)?;
        let sick = matches!(
            one.corruption_phase.as_deref(),
            Some("blending" | "assimilated")
        );
        share(one, ep).map(|s| if sick { 1.0 } else { s })
    };
    let paint = |share: f32| if high(share) { WARNING } else { PAPER };
    let show = |node: &mut Mut<Node>, on: bool| {
        let display = if on { Display::Flex } else { Display::None };
        if node.display != display {
            node.display = display;
        }
    };
    for (slot, mut node) in &mut slots {
        show(&mut node, teammate(hello, slot.0).is_some());
        // Gauges share the row evenly. Names alone keep their own spacing.
        let width = if on { Val::Percent(100.0) } else { Val::Auto };
        if node.width != width {
            node.width = width;
        }
    }
    for (whose, mut node) in &mut gauges {
        show(&mut node, reading(whose).is_some());
    }
    for (whose, mut node, mut color) in &mut levels {
        let share = reading(whose).unwrap_or(0.0);
        let width = Val::Percent(100.0 * share);
        if node.width != width {
            node.width = width;
        }
        color.set_if_neq(BackgroundColor(paint(share)));
    }
    for (whose, mut text, mut color) in &mut texts {
        let share = reading(whose);
        let words = match (whose, share, who(whose)) {
            (Whose::Mate(_), Some(share), Some(one)) => {
                standing(state(one, ep, obs, &watch), share)
            }
            _ => share.map(percent).unwrap_or_default(),
        };
        set(&mut text, words);
        color.set_if_neq(TextColor(paint(share.unwrap_or(0.0))));
    }
    for (whose, mut text, mut node) in &mut lines {
        let line = match whose {
            _ if !on => None,
            Whose::Own => own_line(obs, ep, &watch, pace),
            Whose::Mate(_) => crew_line(obs, ep, &watch, pace),
        };
        show(&mut node, line.is_some());
        set(&mut text, line.unwrap_or_default());
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::seat::fixtures;
    use thaw_protocol::seat::{SeatQuarantinedUntil, SeatServerMessage as Server};

    const PACE: f32 = 30.0;

    /// Fourier selected, Kepler beside them; exposure takes hold at 0.4.
    fn pair() -> (SeatEpisode, SeatObservation) {
        let read = |name: &str| {
            let text = fixtures::SERVER.iter().find(|(n, _)| *n == name).unwrap().1;
            serde_json::from_str::<Server>(text).unwrap()
        };
        let (Server::Hello(hello), Server::View(view)) =
            (read("server_hello"), read("server_view"))
        else {
            panic!("the fixtures changed type");
        };
        let mut obs = view.obs;
        obs.agent.id = 0;
        obs.tick = 100;
        obs.quarantined_until = Some(vec![]);
        obs.station_log = None;
        let mut own = obs.controlled_scientists[0].clone();
        own.scientist = 0;
        own.exposure = Some(0.0);
        let mut mate = own.clone();
        mate.scientist = 1;
        obs.controlled_scientists = vec![own, mate];
        (hello.episode, obs)
    }

    fn pass(watch: &mut Watch, obs: &mut SeatObservation, ticks: u64, levels: [f64; 2]) {
        obs.tick += ticks;
        for (one, level) in obs.controlled_scientists.iter_mut().zip(levels) {
            one.exposure = Some(level);
        }
        watch.read("a", obs);
    }

    #[test]
    fn a_rising_gauge_warns_before_exposure_takes_hold() {
        let (ep, mut obs) = pair();
        let mut watch = Watch::default();
        watch.read("a", &obs);
        assert_eq!(own_line(&obs, &ep, &watch, PACE), None);
        pass(&mut watch, &mut obs, 30, [0.1, 0.1]);
        assert_eq!(
            own_line(&obs, &ep, &watch, PACE).unwrap(),
            "Affected in 3 s at this rate"
        );
        // Kepler is rising too, still far from the limit.
        assert_eq!(crew_line(&obs, &ep, &watch, PACE), None);
        pass(&mut watch, &mut obs, 30, [0.05, 0.35]);
        assert_eq!(own_line(&obs, &ep, &watch, PACE), None);
        let line = crew_line(&obs, &ep, &watch, PACE).unwrap();
        assert!(line.starts_with("Kepler: affected in "), "{line}");
        let kepler = share(&obs.controlled_scientists[1], &ep).unwrap();
        assert_eq!(percent(kepler), "87%");
        assert!(high(kepler));
        assert_eq!(percent(0.999), "99%");
    }

    #[test]
    fn a_rise_too_slow_to_matter_this_shift_is_not_a_warning() {
        let (mut ep, mut obs) = pair();
        ep.max_ticks = Some(2700);
        let mut watch = Watch::default();
        watch.read("a", &obs);
        pass(&mut watch, &mut obs, 1, [0.000001, 0.0]);
        assert_eq!(own_line(&obs, &ep, &watch, PACE), None);
        pass(&mut watch, &mut obs, 1, [0.01, 0.0]);
        assert!(own_line(&obs, &ep, &watch, PACE).is_some());
    }

    #[test]
    fn an_affected_scientist_is_named_with_the_remedy_and_a_patient_with_the_wait() {
        let (ep, mut obs) = pair();
        let mut watch = Watch::default();
        watch.read("a", &obs);
        obs.controlled_scientists[1].corruption_phase = Some("blending".into());
        assert_eq!(
            crew_line(&obs, &ep, &watch, PACE).unwrap(),
            "Kepler: orders may go astray. Treat from Nansen"
        );
        let label = |obs: &SeatObservation, watch: &Watch| {
            standing(state(&obs.controlled_scientists[1], &ep, obs, watch), 1.0)
        };
        assert_eq!(label(&obs, &watch), "Affected");
        obs.controlled_scientists[1].corruption_phase = Some("assimilated".into());
        assert_eq!(label(&obs, &watch), "Unresponsive");
        assert_eq!(
            crew_line(&obs, &ep, &watch, PACE).unwrap(),
            "Kepler: no longer follows orders. Treat from Nansen"
        );
        obs.quarantined_until = Some(vec![SeatQuarantinedUntil {
            agent_id: 1,
            until_tick: Some(obs.tick + 90),
        }]);
        assert_eq!(
            crew_line(&obs, &ep, &watch, PACE).unwrap(),
            "Kepler: in treatment for 3 s, no deliveries or radio"
        );
        assert_eq!(label(&obs, &watch), "In treatment");
    }

    #[test]
    fn a_mission_without_exposure_has_no_gauge() {
        let (mut ep, mut obs) = pair();
        ep.exposure = None;
        for one in &mut obs.controlled_scientists {
            one.exposure = None;
            one.corruption_phase = None;
        }
        let mut watch = Watch::default();
        watch.read("a", &obs);
        assert!(watch.crew.is_empty());
        assert_eq!(share(&obs.controlled_scientists[0], &ep), None);
        assert_eq!(own_line(&obs, &ep, &watch, PACE), None);
        assert_eq!(crew_line(&obs, &ep, &watch, PACE), None);
    }
}
