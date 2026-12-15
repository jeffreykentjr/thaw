//! Sound for the visible viewer model. No sim or network data is read here.
//!
//! Cues are derived from the difference between two replay frames (`heard`)
//! and played as licensed samples through a kira mixer with four buses (UI,
//! world, ambience, music). World cues are panned and attenuated from the
//! camera's focus, looping ambience layers follow the map around the camera,
//! and alerts duck the ambience. The same code runs natively and in the
//! browser; the browser starts the output after a user gesture.
//!
//! In first person the listener stands at the eye and turns with it. World
//! sounds lose their highs with distance (and behind the head in first
//! person), and a reverb send grows from the open ice to the station's
//! yard. The radio plays from the sender when the seat knows where the
//! sender stands and it is within earshot, else in the headset.
//!
//! A seat hears only its own action results.
//!
//! For the HUD and other plugins:
//!
//! - `AudioMix` (resource): `enabled`, and linear gains from 0 to 1 for
//!   `master`, `ui`, `world`, `ambience` and `music`. A settings screen
//!   writes it directly; the native F-keys and the browser panel stay in
//!   sync with it. Sound is off until something sets `enabled`.
//! - `UiSound` (message): write one to play an interface sound on the UI
//!   bus, for example `MessageWriter<audio::UiSound>` then
//!   `writer.write(UiSound::Click)`. Variants: `Click`, `Hover` (plays
//!   quietly), `Open`, `Close`, `Confirm`, `Error`, `Toast`. It plays in any
//!   view state and is dropped while sound is off.
//! - `Heard` (message): one per cue as playback passes it at an ordinary
//!   speed (4x or slower, or following live), whether or not sound is on;
//!   none on a seek. It carries the `Cue`, its map position when it has one
//!   (`at`, world units) and the frame tick, so a toast lane can read it with
//!   `MessageReader<audio::Heard>`. In seat mode only the seat's own action
//!   results arrive, so a toast built from it stays seat-honest.

mod bank;
mod engine;
mod mix;
pub mod radio;

use bevy::prelude::*;

use crate::camera::{CameraRig, IsoCamera};
use crate::fx::contact::ContactMaterial;
use crate::live::ViewState;
use crate::playback::Playback;
use crate::replay::{Frame, Replay, ReplayRes};

pub use bank::FILES as SOUND_FILES;
use bank::Sound;
pub(crate) use bank::{configure_contact_samples, contact_sources};
use engine::Engine;
pub use mix::{AudioMix, Bus};
use mix::{Class, Duck, Layer, Listener, Shot, Speaker, cue_shot, emitters, layer_levels};

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Cue {
    /// A deposit, by the lane that gained most: thermal, power, biofilter.
    Deposit(u8),
    Process,
    ProcessStart,
    Gather,
    GatherCrystal,
    GatherOre,
    GatherBiological,
    Critical,
    Failed,
    PowerDown,
    Ice,
    Front,
    Flood,
    Plague,
    Grazer,
    Stalker,
    Leviathan,
    Repel,
    RepelCharge,
    LeviathanRetreat,
    Message,
    Rejected,
    Quarantine,
    Win,
    Loss,
}

impl Cue {
    fn sound(self) -> Sound {
        match self {
            Cue::Deposit(0) => Sound::DepositThermal,
            Cue::Deposit(1) => Sound::DepositPower,
            Cue::Deposit(_) => Sound::DepositBio,
            Cue::Process => Sound::Process,
            Cue::ProcessStart => Sound::ProcessStart,
            Cue::Gather => Sound::Gather,
            Cue::GatherCrystal => Sound::GatherCrystal,
            Cue::GatherOre => Sound::GatherOre,
            Cue::GatherBiological => Sound::GatherBiological,
            Cue::Critical => Sound::Critical,
            Cue::Failed => Sound::Failed,
            Cue::PowerDown => Sound::PowerDown,
            Cue::Ice => Sound::Ice,
            Cue::Front => Sound::Front,
            Cue::Flood => Sound::Flood,
            Cue::Plague => Sound::Plague,
            Cue::Grazer => Sound::Grazer,
            Cue::Stalker => Sound::Stalker,
            Cue::Leviathan => Sound::Leviathan,
            Cue::Repel => Sound::Repel,
            Cue::RepelCharge => Sound::RepelCharge,
            Cue::LeviathanRetreat => Sound::LeviathanRetreat,
            Cue::Message => Sound::Message,
            Cue::Rejected => Sound::Rejected,
            Cue::Quarantine => Sound::Quarantine,
            Cue::Win => Sound::Win,
            Cue::Loss => Sound::Loss,
        }
    }

    /// Level trim against the other cues: the frequent work sounds sit
    /// under the rarer events.
    fn trim(self) -> f32 {
        match self {
            Cue::Process | Cue::ProcessStart => 0.5,
            Cue::Gather | Cue::GatherCrystal | Cue::GatherOre | Cue::GatherBiological => 0.9,
            Cue::Deposit(_) => 0.8,
            // Repeats every 120 ticks while a buffer is low.
            Cue::Critical => 0.55,
            _ => 1.0,
        }
    }

    fn class(self) -> Class {
        match self {
            Cue::Critical
            | Cue::Failed
            | Cue::PowerDown
            | Cue::Front
            | Cue::Flood
            | Cue::Plague
            | Cue::Stalker
            | Cue::Leviathan
            | Cue::LeviathanRetreat => Class::Alert,
            Cue::Message | Cue::Rejected => Class::Comms,
            Cue::Win | Cue::Loss => Class::Stinger,
            _ => Class::Action,
        }
    }
}

/// A cue as the listener hears it: what, where on the map (None when it has
/// no place), and the frame tick. Written once per cue while playback runs
/// at an ordinary speed, whether or not sound is on.
#[derive(Message, Clone, Debug, PartialEq)]
pub struct Heard {
    pub cue: Cue,
    pub at: Option<Vec2>,
    pub tick: u64,
}

/// An interface sound, requested by the HUD.
#[allow(dead_code, reason = "requested by the HUD's controls")]
#[derive(Message, Clone, Copy, Debug, PartialEq, Eq)]
pub enum UiSound {
    Click,
    Hover,
    Open,
    Close,
    Confirm,
    Error,
    Toast,
}

impl UiSound {
    fn sound(self) -> Sound {
        match self {
            UiSound::Click => Sound::UiClick,
            UiSound::Hover => Sound::UiHover,
            UiSound::Open => Sound::UiOpen,
            UiSound::Close => Sound::UiClose,
            UiSound::Confirm => Sound::UiConfirm,
            UiSound::Error => Sound::UiError,
            UiSound::Toast => Sound::UiToast,
        }
    }

    /// Hover fires often; it sits well under the clicks.
    fn gain(self) -> f32 {
        if self == UiSound::Hover { 0.35 } else { 1.0 }
    }
}

#[derive(Resource)]
struct AudioState {
    active: bool,
    #[cfg(not(target_arch = "wasm32"))]
    selected: Bus,
    seat: bool,
    last_index: Option<usize>,
    last_tick: f32,
    generation: u64,
    end_played: bool,
    duck: Duck,
    /// Where the world was last heard from; the radio places its voices
    /// for it.
    listener: Option<Listener>,
}

/// The mixer, started the first time sound is enabled (in the browser that
/// follows a user gesture). It stays None when no output device opens.
#[derive(Default)]
struct Output {
    engine: Option<Engine>,
    failed: bool,
}

impl Output {
    fn speaker(&mut self, mix: &AudioMix) -> Option<&mut Engine> {
        #[cfg(target_arch = "wasm32")]
        if self.engine.is_none() {
            self.engine = web::GESTURE_ENGINE.with(|e| e.borrow_mut().take());
        }
        // On the web the samples arrive with the art; wait for them.
        if mix.enabled && self.engine.is_none() && !self.failed && crate::asset_source::raw_ready()
        {
            match Engine::open() {
                Ok(engine) => self.engine = Some(engine),
                Err(e) => {
                    warn!("sound unavailable: {e}");
                    self.failed = true;
                }
            }
        }
        self.engine.as_mut()
    }
}

/// The desktop chapter film requests a single accent when the shot opens.
/// It is separate from replay events and never generates a Heard message.
#[cfg(all(feature = "expedition", not(target_arch = "wasm32")))]
#[derive(Message, Clone, Copy)]
pub(crate) struct FieldCue(pub usize);

#[cfg(all(feature = "expedition", not(target_arch = "wasm32")))]
impl FieldCue {
    fn scene(self) -> Option<(Sound, Shot)> {
        // Screen position, air absorption and reflections are fixed to the
        // composition of the film. The live camera may already be elsewhere.
        let (sound, pan, cutoff, wet) = match self.0 {
            0 => (Sound::FieldWarmth, -0.12, 5600., 0.25),
            1 => (Sound::FieldThaw, 0.21, 9500., 0.13),
            2 => (Sound::FieldHerd, -0.29, 6100., 0.09),
            3 => (Sound::FieldHorizon, 0.32, 3200., 0.16),
            4 => (Sound::FieldCollector, -0.14, 8600., 0.11),
            5 => (Sound::FieldRelay, 0.19, 7200., 0.18),
            6 => (Sound::FieldChannel, 0.05, 4400., 0.05),
            7 => (Sound::FieldLake, -0.18, 5400., 0.16),
            _ => return None,
        };
        Some((
            sound,
            Shot {
                pan,
                cutoff,
                wet,
                ..Shot::flat(0.46)
            },
        ))
    }
}

#[cfg(all(feature = "expedition", not(target_arch = "wasm32")))]
fn field_sounds(
    mix: Res<AudioMix>,
    mut output: NonSendMut<Output>,
    mut requests: MessageReader<FieldCue>,
) {
    // Skip intermediate frames if the player advances several titles at once.
    let Some((sound, shot)) = requests.read().last().and_then(|cue| cue.scene()) else {
        return;
    };
    if mix.enabled
        && mix.master > 0.
        && mix.world > 0.
        && let Some(speaker) = output.speaker(&mix)
    {
        let _ = speaker.play(sound, Bus::World, shot);
    }
}

pub struct AudioPlugin {
    pub seat: bool,
}

impl Plugin for AudioPlugin {
    fn build(&self, app: &mut App) {
        // THAW_AUDIO=1 starts a native viewer with sound on.
        #[cfg(not(target_arch = "wasm32"))]
        let enabled = std::env::var("THAW_AUDIO").is_ok_and(|v| v == "1");
        #[cfg(target_arch = "wasm32")]
        let enabled = false;
        #[cfg(all(feature = "expedition", not(target_arch = "wasm32")))]
        app.add_message::<FieldCue>()
            .add_systems(PostUpdate, field_sounds);
        app.insert_resource(AudioMix {
            enabled,
            ..default()
        })
        .insert_resource(AudioState {
            active: false,
            #[cfg(not(target_arch = "wasm32"))]
            selected: Bus::World,
            seat: self.seat,
            last_index: None,
            last_tick: 0.0,
            generation: 0,
            end_played: false,
            duck: Duck::default(),
            listener: None,
        })
        .insert_non_send(Output::default())
        .init_resource::<radio::RadioState>()
        .add_message::<Heard>()
        .add_message::<UiSound>()
        .add_systems(Startup, setup)
        .add_systems(
            Update,
            (
                controls,
                update.run_if(in_state(ViewState::Ready)),
                ui_sounds,
                radio::update,
            )
                .chain(),
        );
    }
}

fn setup() {
    #[cfg(target_arch = "wasm32")]
    web::setup();
}

fn lane(before: &Frame, after: &Frame) -> u8 {
    let gain = |key: &str| {
        after
            .buffers
            .as_ref()
            .and_then(|b| b.get(key))
            .copied()
            .unwrap_or(0.0)
            - before
                .buffers
                .as_ref()
                .and_then(|b| b.get(key))
                .copied()
                .unwrap_or(0.0)
    };
    let values = [gain("thermal"), gain("power"), gain("biofilter")];
    values
        .iter()
        .enumerate()
        .max_by(|a, b| a.1.total_cmp(b.1))
        .map_or(0, |(i, _)| i as u8)
}

fn processing(agent: &crate::replay::AgentFrame) -> bool {
    agent.own_work_pending
        && agent.last_tick.is_some()
        && agent.action == "process"
        && agent.last.as_deref() == Some("process")
        && matches!(
            agent.last_result.as_deref(),
            Some("started" | "pending" | "in_progress")
        )
}

/// One machinery layer for the nearest observed processor. A filtered seat
/// publishes pending work only for its own scientist. No intent starts it.
fn machinery(
    speaker: &mut dyn Speaker,
    frame: &Frame,
    listener: &Listener,
    on: bool,
    seat: bool,
    own: Option<usize>,
) {
    let at = on
        .then(|| {
            frame
                .agents
                .iter()
                .enumerate()
                .filter(|(i, a)| {
                    (!seat || own == Some(*i))
                        && processing(a)
                        && a.last_tick.is_some_and(|tick| tick <= frame.tick)
                })
                .map(|(_, a)| a)
                .filter_map(|a| a.x.zip(a.y).map(|(x, y)| Vec2::new(x, y)))
                .filter(|at| at.is_finite())
                .min_by(|a, b| {
                    a.distance_squared(listener.center)
                        .total_cmp(&b.distance_squared(listener.center))
                })
        })
        .flatten();
    speaker.work(at.map(|at| {
        let mut shot = cue_shot(listener, Cue::Process.class(), Some(at));
        shot.gain *= Cue::Process.trim();
        shot
    }));
}

fn zone_center(replay: &Replay, id: u32) -> Option<Vec2> {
    replay
        .map
        .zones
        .iter()
        .find(|z| z.id == id)
        .map(|z| Vec2::new(z.x, z.y))
}

fn zones_center(replay: &Replay, ids: &[u32]) -> Option<Vec2> {
    let points: Vec<Vec2> = ids
        .iter()
        .filter_map(|&id| zone_center(replay, id))
        .collect();
    (!points.is_empty()).then(|| points.iter().sum::<Vec2>() / points.len() as f32)
}

/// Seat frames contain only the seat's observation. Their own action result
/// authorizes physical work. Only visible fauna and typed retreat events
/// can make wildlife sounds on a seat. Other world events are spectator-only.
pub(crate) fn heard(
    before: &Frame,
    after: &Frame,
    replay: &Replay,
    seat: bool,
    own: Option<usize>,
) -> Vec<Heard> {
    heard_with_phases(
        before,
        after,
        replay,
        seat,
        own,
        (
            bank::selected(Sound::ProcessStart),
            seat || bank::selected(Sound::LeviathanRetreat),
            bank::selected(Sound::RepelCharge),
        ),
    )
}

fn heard_with_phases(
    before: &Frame,
    after: &Frame,
    replay: &Replay,
    seat: bool,
    own: Option<usize>,
    phases: (bool, bool, bool),
) -> Vec<Heard> {
    let mut out = Vec::new();
    let mut push = |cue: Cue, at: Option<Vec2>| {
        out.push(Heard {
            cue,
            at,
            tick: after.tick,
        })
    };
    for (i, agent) in after.agents.iter().enumerate() {
        if seat && Some(i) != own {
            continue;
        }
        let old = before.agents.get(i);
        if processing(agent)
            && agent.last_tick.is_some_and(|tick| tick <= after.tick)
            && !old.is_some_and(processing)
            && phases.0
        {
            push(
                Cue::ProcessStart,
                agent.x.zip(agent.y).map(|(x, y)| Vec2::new(x, y)),
            );
        }
        let charging = |a: &crate::replay::AgentFrame| {
            a.action == "repel"
                && a.last.as_deref() == Some("repel")
                && a.last_tick.is_some()
                && matches!(
                    a.last_result.as_deref(),
                    Some("started" | "pending" | "in_progress")
                )
        };
        if phases.2
            && charging(agent)
            && agent.last_tick.is_some_and(|tick| tick <= after.tick)
            && !old.is_some_and(charging)
        {
            push(
                Cue::RepelCharge,
                agent.x.zip(agent.y).map(|(x, y)| Vec2::new(x, y)),
            );
        }
        let old_tick = old.and_then(|a| a.last_tick);
        if (agent.own_action_observed && agent.last_tick.is_some_and(|tick| tick > after.tick))
            || agent.last_result.as_deref() != Some("success")
            || agent.last_tick.is_none()
            || agent.last_tick == old_tick
        {
            continue;
        }
        let at = agent.x.zip(agent.y).map(|(x, y)| Vec2::new(x, y));
        match agent.last.as_deref() {
            Some("deposit") => push(Cue::Deposit(lane(before, after)), at),
            Some("process") => push(Cue::Process, at),
            Some("gather") if !agent.own_action_observed => push(Cue::Gather, at),
            Some("repel") => push(Cue::Repel, at),
            Some("quarantine") => push(Cue::Quarantine, at),
            _ => {}
        }
    }
    // Typed public observations authorize the creature's response separately
    // from a scientist's successful pulse. A pulse alone never proves retreat.
    if phases.1 {
        for event in &after.events {
            if event.kind.as_deref() != Some("leviathan_repelled")
                || (seat && event.tick.is_none())
                || event.tick.is_some_and(|tick| tick > after.tick)
                || before.events.iter().any(|old| {
                    old.kind == event.kind
                        && old.tick == event.tick
                        && old.fauna.as_ref().and_then(|f| f.fauna_id)
                            == event.fauna.as_ref().and_then(|f| f.fauna_id)
                })
            {
                continue;
            }
            let at = after
                .fauna
                .iter()
                .find(|f| Some(f.id) == event.fauna.as_ref().and_then(|f| f.fauna_id))
                .map(|f| Vec2::new(f.x, f.y))
                .or_else(|| zones_center(replay, &event.zones));
            if at.is_some() {
                push(Cue::LeviathanRetreat, at);
            }
        }
    }
    if seat {
        // A pulse or a departure already puts the animal in the scene.
        // A sparse update must not play the arrival over the response.
        let responding = out
            .iter()
            .any(|h| matches!(h.cue, Cue::Repel | Cue::LeviathanRetreat));
        // One call for a newly visible herd. Newborns in a visible herd
        // should not announce it again. Never use a radio claim as a sighting.
        for (i, animal) in after.fauna.iter().enumerate() {
            let cue = match animal.kind.as_str() {
                "trellis_grazer" | "grazer" => Cue::Grazer,
                "leviathan" if !responding => Cue::Leviathan,
                "stalker" => Cue::Stalker,
                _ => continue,
            };
            if !before
                .fauna
                .iter()
                .chain(&after.fauna[..i])
                .any(|other| other.kind == animal.kind)
            {
                out.push(Heard {
                    cue,
                    at: Some(Vec2::new(animal.x, animal.y)),
                    tick: after.tick,
                });
            }
        }
        return out;
    }

    let outpost = replay
        .map
        .zones
        .iter()
        .find(|z| z.is_outpost)
        .map(|z| Vec2::new(z.x, z.y));
    if before.power_ok == Some(true) && after.power_ok == Some(false) {
        push(Cue::PowerDown, outpost);
    }
    let mut critical = false;
    for (name, subsystem) in &replay.subsystems {
        let max = subsystem.buffer_max;
        if max <= 0.0 {
            continue;
        }
        let prior = before.buffers.as_ref().and_then(|b| b.get(name));
        let current = after.buffers.as_ref().and_then(|b| b.get(name));
        if let (Some(prior), Some(current)) = (prior, current)
            && *prior >= max * 0.2
            && *current < max * 0.2
        {
            push(Cue::Critical, outpost);
            critical = true;
        }
    }
    if before.tick / 120 != after.tick / 120
        && !critical
        && replay.subsystems.iter().any(|(name, subsystem)| {
            subsystem.buffer_max > 0.0
                && after
                    .buffers
                    .as_ref()
                    .and_then(|b| b.get(name))
                    .is_some_and(|value| *value < subsystem.buffer_max * 0.2)
        })
    {
        push(Cue::Critical, outpost);
    }
    if let (Some(old), Some(new)) = (&before.zones, &after.zones) {
        for zone in new {
            if old
                .iter()
                .any(|z| z.id == zone.id && z.terrain != zone.terrain)
                && matches!(zone.terrain.as_str(), "thawing" | "thawed")
            {
                let cue = if replay
                    .map
                    .zones
                    .iter()
                    .any(|z| z.id == zone.id && z.is_outpost)
                {
                    Cue::Front
                } else {
                    Cue::Ice
                };
                push(cue, zone_center(replay, zone.id));
            }
        }
    }
    let fauna_at = |id: Option<u32>| {
        after
            .fauna
            .iter()
            .find(|f| Some(f.id) == id)
            .map(|f| Vec2::new(f.x, f.y))
    };
    for event in &after.events {
        let at = fauna_at(event.fauna.as_ref().and_then(|f| f.fauna_id))
            .or_else(|| zones_center(replay, &event.zones));
        match event.kind.as_deref() {
            Some("subsystem_failed") => push(Cue::Failed, outpost),
            Some("fauna_spawned") => {
                let kind = event.text.to_ascii_lowercase();
                let cue = if kind.contains("leviathan") {
                    Cue::Leviathan
                } else if kind.contains("stalker") {
                    Cue::Stalker
                } else {
                    Cue::Grazer
                };
                push(cue, at);
            }
            Some("leviathan_repelled") if !phases.1 => push(Cue::Repel, at),
            Some("scientist_quarantined") | Some("quarantine") => push(Cue::Quarantine, at),
            Some("disaster") => {
                let text = event.text.to_ascii_lowercase();
                if text.contains("flood") {
                    push(Cue::Flood, at);
                } else if text.contains("plague") {
                    push(Cue::Plague, at);
                }
            }
            _ => {}
        }
    }
    for animal in &after.fauna {
        if animal.kind == "stalker"
            && animal.state == "hunting"
            && before
                .fauna
                .iter()
                .any(|old| old.id == animal.id && old.state != "hunting")
        {
            push(Cue::Stalker, Some(Vec2::new(animal.x, animal.y)));
        }
    }
    for message in &after.messages {
        // Injected messages are spectator truth; they get no cue.
        if message.injected {
            continue;
        }
        let rejected = message
            .status
            .as_deref()
            .is_some_and(|status| status != "delivered" && status != "success");
        push(
            if rejected {
                Cue::Rejected
            } else {
                Cue::Message
            },
            None,
        );
    }
    out
}

/// The cues between frame `previous` and frame `index`, at most `budget`,
/// alerts first: a burst of routine work never pushes an alert out.
fn heard_between(
    replay: &Replay,
    previous: usize,
    index: usize,
    seat: bool,
    own: Option<usize>,
    budget: usize,
) -> Vec<Heard> {
    let mut out = Vec::new();
    for i in previous + 1..=index {
        out.extend(heard(
            &replay.frames[i - 1],
            &replay.frames[i],
            replay,
            seat,
            own,
        ));
    }
    // A stable sort: alerts keep their order, and so does the rest.
    out.sort_by_key(|h| !matches!(h.cue.class(), Class::Alert | Class::Stinger));
    out.truncate(budget);
    out
}

/// The ordinary playback interval, shared by live audio and device-free
/// rendering. Contacts may fall between frames, so time crosses them even
/// when the frame index does not change. Callers skip seek/reset intervals.
pub(crate) fn heard_interval(
    replay: &Replay,
    after: f32,
    through: f32,
    seat: bool,
    own: Option<usize>,
    budget: usize,
) -> Vec<Heard> {
    if through <= after {
        return Vec::new();
    }
    let previous = replay.sample(after).a;
    let index = replay.sample(through).a;
    if index.saturating_sub(previous) > 24 {
        return Vec::new();
    }
    let mut out = heard_between(replay, previous, index, seat, own, usize::MAX);
    if let Some(table) = replay.table::<crate::fx::beats::BeatTable>() {
        out.extend(
            table
                .gather_contacts(after, through)
                .filter(|c| !seat || own == Some(c.agent))
                .map(|c| Heard {
                    cue: gather_cue(c.material),
                    at: c.at,
                    tick: c.tick.ceil() as u64,
                }),
        );
    }
    out.sort_by_key(|h| {
        (
            !matches!(h.cue.class(), Class::Alert | Class::Stinger),
            h.tick,
        )
    });
    out.truncate(budget);
    out
}

pub(crate) fn gather_cue(material: ContactMaterial) -> Cue {
    match material {
        ContactMaterial::Generic => Cue::Gather,
        ContactMaterial::Crystal => Cue::GatherCrystal,
        ContactMaterial::Ore => Cue::GatherOre,
        ContactMaterial::Biological => Cue::GatherBiological,
    }
}

/// Seconds between the onsets of sounds that arrive together.
const STAGGER: f32 = 0.09;

/// Play cues through `speaker`, placed for `listener`; a sound already
/// played in this batch is not stacked on itself, and each further sound in
/// the batch starts STAGGER later, so a deposit and the process it starts
/// do not land on one onset. Alerts duck.
fn voice(
    mut speaker: Option<&mut dyn Speaker>,
    heard: &[Heard],
    listener: &Listener,
    duck: &mut Duck,
) {
    let mut played = Vec::new();
    for h in heard {
        let class = h.cue.class();
        if matches!(class, Class::Alert | Class::Stinger) {
            duck.trigger();
        }
        let sound = h.cue.sound();
        if played.contains(&sound) {
            continue;
        }
        played.push(sound);
        if let Some(speaker) = speaker.as_deref_mut() {
            let shot = cue_shot(listener, class, h.at);
            let shot = Shot {
                gain: shot.gain * h.cue.trim(),
                delay: STAGGER * (played.len() - 1) as f32
                    + if h.cue == Cue::LeviathanRetreat {
                        0.2
                    } else {
                        0.0
                    },
                ..shot
            };
            let _ = speaker.play(sound, Bus::World, shot);
        }
    }
}

/// Set the ambience layers for `frame`, silent unless `on`.
fn ambience(
    speaker: &mut dyn Speaker,
    replay: &Replay,
    frame: &Frame,
    listener: &Listener,
    on: bool,
) {
    let levels = layer_levels(listener, &emitters(replay, frame));
    for (layer, (gain, pan, cutoff)) in Layer::ALL.into_iter().zip(levels) {
        speaker.layer(layer, if on { gain } else { 0.0 }, pan, cutoff);
    }
}

/// The listener: in first person the eye as the camera stands (`eye`),
/// facing where it looks; otherwise the camera's focus; the map's middle
/// without a camera. The room is that of where it stands.
fn listener(rig: Option<&CameraRig>, eye: Option<&Transform>, replay: &Replay) -> Listener {
    let flat = |v: Vec3| Vec2::new(v.x, v.z);
    let heard = match (rig, eye) {
        (Some(rig), Some(eye)) if rig.mode.is_ego() => Listener::eye(
            flat(eye.translation),
            flat(*eye.forward()),
            flat(*eye.right()),
        ),
        (Some(rig), _) => {
            let axis = Vec2::new(rig.project_delta(Vec2::X).x, rig.project_delta(Vec2::Y).x);
            Listener::new(rig.area_center(), axis, rig.area_half.x * rig.scale)
        }
        _ => whole_map(replay),
    };
    heard.in_room(mix::room(replay, heard.center))
}

/// A listener over the whole map, at its middle.
fn whole_map(replay: &Replay) -> Listener {
    let zones = &replay.map.zones;
    let (min, max) = zones.iter().fold(
        (Vec2::splat(f32::MAX), Vec2::splat(f32::MIN)),
        |(lo, hi), z| (lo.min(Vec2::new(z.x, z.y)), hi.max(Vec2::new(z.x, z.y))),
    );
    if zones.is_empty() {
        return Listener::new(Vec2::ZERO, Vec2::X, 100.0);
    }
    Listener::new((min + max) / 2.0, Vec2::X, (max.x - min.x) / 2.0 + 40.0)
}

/// Keys on native (F9 on or off, F6-F8 pick world, ambience or music, F10
/// and F11 lower and raise it); the sound panel in the browser.
fn controls(
    keys: Res<ButtonInput<KeyCode>>,
    mut mix: ResMut<AudioMix>,
    mut state: ResMut<AudioState>,
    mut ready_shown: Local<bool>,
) {
    #[cfg(target_arch = "wasm32")]
    {
        let _ = (keys, &mut state);
        if !*ready_shown && crate::asset_source::raw_ready() {
            web::ready();
            *ready_shown = true;
        }
        if web::take_changes() {
            let panel = AudioMix {
                enabled: web::enabled(),
                ui: web::gain(0),
                world: web::gain(1),
                ambience: web::gain(2),
                music: web::gain(3),
                radio: web::gain(4),
                ..mix.clone()
            };
            mix.set_if_neq(panel);
        } else if mix.is_changed() {
            web::show(
                mix.enabled,
                mix.ui,
                mix.world,
                mix.ambience,
                mix.music,
                mix.radio,
            );
        }
    }
    #[cfg(not(target_arch = "wasm32"))]
    {
        let _ = &mut ready_shown;
        if keys.just_pressed(KeyCode::F9) {
            mix.enabled = !mix.enabled;
        }
        if keys.just_pressed(KeyCode::F5) {
            state.selected = Bus::Radio;
        } else if keys.just_pressed(KeyCode::F6) {
            state.selected = Bus::World;
        } else if keys.just_pressed(KeyCode::F7) {
            state.selected = Bus::Ambience;
        } else if keys.just_pressed(KeyCode::F8) {
            state.selected = Bus::Music;
        }
        let delta = if keys.just_pressed(KeyCode::F11) {
            0.1
        } else if keys.just_pressed(KeyCode::F10) {
            -0.1
        } else {
            0.0
        };
        if delta != 0.0 {
            let gain = mix.gain_mut(state.selected);
            *gain = (*gain + delta).clamp(0.0, 1.0);
        }
        if keys.just_pressed(KeyCode::F9) || delta != 0.0 {
            info!(
                "audio {}: world {:.0}%, ambience {:.0}%, music {:.0}% (adjusting {:?})",
                if mix.enabled { "on" } else { "off" },
                mix.world * 100.0,
                mix.ambience * 100.0,
                mix.music * 100.0,
                state.selected
            );
        }
    }
}

#[allow(clippy::too_many_arguments)]
fn update(
    time: Res<Time>,
    replay: Res<ReplayRes>,
    playback: Res<Playback>,
    rig: Option<Res<CameraRig>>,
    eye: Query<&Transform, With<IsoCamera>>,
    seat_state: Option<Res<crate::seat::SeatRes>>,
    mix: Res<AudioMix>,
    mut audio: ResMut<AudioState>,
    mut output: NonSendMut<Output>,
    mut heard_out: MessageWriter<Heard>,
) {
    audio.duck.update(time.delta_secs());
    let mut speaker = output.speaker(&mix);
    let listener = listener(rig.as_deref(), eye.single().ok(), &replay);
    audio.listener = Some(listener);

    let Some(frame) = replay.try_frame(playback.tick) else {
        return;
    };
    let index = replay.sample(playback.tick).a;
    let reset = audio.generation != replay.generation
        || audio.last_index.is_none()
        || playback.tick < audio.last_tick
        || index < audio.last_index.unwrap_or(0);
    if reset {
        if let Some(speaker) = speaker.as_deref_mut() {
            speaker.stop();
        }
        audio.active = false;
        audio.generation = replay.generation;
        audio.last_index = Some(index);
        audio.last_tick = playback.tick;
        audio.end_played = false;
        return;
    }
    let previous = audio.last_index.unwrap_or(index);
    let previous_tick = audio.last_tick;
    audio.last_index = Some(index);
    audio.last_tick = playback.tick;
    let tick_rate = replay.episode.tick_rate.unwrap_or(60.0).max(1.0);
    let reached_end =
        replay.episode.outcome.is_some() && (replay.live || playback.tick >= replay.last_tick());
    let normal_speed = (playback.following
        || (playback.playing && playback.speed() <= 4.0 * tick_rate))
        && (!reached_end || !audio.end_played);
    let ending = reached_end && !audio.end_played && audio.active;
    let active = normal_speed || ending;
    if audio.active
        && !active
        && let Some(speaker) = speaker.as_deref_mut()
    {
        speaker.stop();
    }
    audio.active = active;

    let mut cues = Vec::new();
    if active && index - previous <= 24 {
        // A seek, reconnect catch-up or live snapshot jump must not burst
        // through all historical cues. Normal sparse stream frames are
        // still covered.
        let own = seat_state
            .as_ref()
            .and_then(|s| s.seat())
            .map(|id| id as usize);
        cues = heard_interval(&replay, previous_tick, playback.tick, audio.seat, own, 4);
    }
    if active && !audio.seat && ending {
        let won = replay.episode.outcome.as_deref().is_some_and(|v| {
            matches!(
                v.to_ascii_lowercase().as_str(),
                "win" | "success" | "victory"
            )
        });
        cues.push(Heard {
            cue: if won { Cue::Win } else { Cue::Loss },
            at: None,
            tick: frame.tick,
        });
        audio.end_played = true;
    }
    voice(
        speaker.as_deref_mut().map(|s| s as &mut dyn Speaker),
        &cues,
        &listener,
        &mut audio.duck,
    );
    heard_out.write_batch(cues);

    if let Some(speaker) = speaker {
        machinery(
            speaker,
            frame,
            &listener,
            active,
            audio.seat,
            seat_state
                .as_ref()
                .and_then(|s| s.seat())
                .map(|id| id as usize),
        );
        ambience(speaker, &replay, frame, &listener, active);
    }
}

fn ui_sounds(
    time: Res<Time>,
    mut next_hover: Local<f64>,
    mix: Res<AudioMix>,
    audio: Res<AudioState>,
    mut output: NonSendMut<Output>,
    mut requests: MessageReader<UiSound>,
) {
    let speaker = output.speaker(&mix);
    let Some(speaker) = speaker else {
        requests.clear();
        return;
    };
    // Sliding over a row of controls produces one detent. Suppress the
    // hover a button emits when released immediately after a press.
    let now = time.elapsed_secs_f64();
    for request in requests.read() {
        if *request == UiSound::Hover && now < *next_hover {
            continue;
        }
        *next_hover = now + 0.17;
        let _ = speaker.play(request.sound(), Bus::Ui, Shot::flat(request.gain()));
    }
    let duck = |bus| {
        if bus == Bus::Ambience {
            audio.duck.gain()
        } else {
            1.0
        }
    };
    speaker.buses(
        if mix.enabled { mix.master } else { 0.0 },
        Bus::ALL.map(|bus| mix.gain(bus) * duck(bus)),
    );
}

#[cfg(target_arch = "wasm32")]
mod web {
    use std::cell::RefCell;

    use wasm_bindgen::prelude::*;

    use super::Engine;

    thread_local! {
        /// The mixer started inside the enable click, for `Output` to take.
        pub static GESTURE_ENGINE: RefCell<Option<Engine>> = const { RefCell::new(None) };
    }

    /// Hand the panel a callback that starts the mixer during the click
    /// itself: Safari only lets an audio context start inside the gesture,
    /// not on the next frame.
    pub fn setup() {
        let start = Closure::<dyn FnMut()>::new(|| {
            GESTURE_ENGINE.with(|slot| {
                let mut slot = slot.borrow_mut();
                if slot.is_none() && crate::asset_source::raw_ready() {
                    *slot = Engine::new(Default::default()).ok();
                }
            });
        });
        init(&start);
        start.forget();
    }

    #[wasm_bindgen(module = "/src/audio.js")]
    extern "C" {
        #[wasm_bindgen(js_name = audioInit)]
        fn init(start: &Closure<dyn FnMut()>);
        #[wasm_bindgen(js_name = audioTakeChanges)]
        pub fn take_changes() -> bool;
        #[wasm_bindgen(js_name = audioEnabled)]
        pub fn enabled() -> bool;
        #[wasm_bindgen(js_name = audioGain)]
        pub fn gain(bus: u8) -> f32;
        #[wasm_bindgen(js_name = audioShow)]
        pub fn show(enabled: bool, ui: f32, world: f32, ambience: f32, music: f32, radio: f32);
        #[wasm_bindgen(js_name = audioArmStart)]
        pub fn arm_start(on: bool);
        #[wasm_bindgen(js_name = audioReady)]
        pub fn ready();
        #[wasm_bindgen(js_name = audioShowDebrief)]
        pub fn show_debrief(on: bool);
        #[wasm_bindgen(js_name = audioPlaceMenu)]
        pub fn place_menu(left: f32, top: f32, width: f32, height: f32);
    }
}

/// Whether the samples are in, so sound can start: always on native, and
/// on the web once they have downloaded with the art. A game-side sound
/// toggle should stay disabled until then, as the page's button does, so
/// its click can start the mixer inside the gesture.
pub fn sound_ready() -> bool {
    crate::asset_source::raw_ready()
}

/// Keep the browser's sound control clear of the human seat's end card.
pub fn show_debrief(on: bool) {
    #[cfg(target_arch = "wasm32")]
    web::show_debrief(on);
    #[cfg(not(target_arch = "wasm32"))]
    let _ = on;
}

/// The measured action picker keeps the browser sound panel off its choices.
pub fn place_menu(bounds: [f32; 4]) {
    #[cfg(target_arch = "wasm32")]
    web::place_menu(bounds[0], bounds[1], bounds[2], bounds[3]);
    #[cfg(not(target_arch = "wasm32"))]
    let _ = bounds;
}

/// Arm (or disarm) starting the browser mixer on the next pointer release.
/// A game-side sound toggle arms it while hovered, so its click starts the
/// audio context inside the gesture, as Safari requires (the same enable
/// path as the page's own sound button). Native has nothing to arm.
pub fn arm_gesture_start(on: bool) {
    #[cfg(target_arch = "wasm32")]
    web::arm_start(on);
    #[cfg(not(target_arch = "wasm32"))]
    let _ = on;
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::replay::{AgentFrame, EventFrame, FaunaFrame, ZoneFrame};

    fn cues(
        before: &Frame,
        after: &Frame,
        replay: &Replay,
        seat: bool,
        own: Option<usize>,
    ) -> Vec<Cue> {
        heard(before, after, replay, seat, own)
            .into_iter()
            .map(|h| h.cue)
            .collect()
    }

    /// The plugin runs before a replay or a playback clock exists (the
    /// browser loads them later), and then does nothing.
    #[test]
    fn the_plugin_runs_before_anything_is_loaded() {
        let mut app = App::new();
        app.add_plugins((MinimalPlugins, bevy::state::app::StatesPlugin))
            .init_state::<ViewState>()
            .init_resource::<ButtonInput<KeyCode>>()
            .add_plugins(AudioPlugin { seat: true });
        app.update();
        app.update();
    }

    #[test]
    fn seat_sound_uses_only_its_own_action_result() {
        let old = Frame {
            agents: vec![AgentFrame::default(), AgentFrame::default()],
            ..default()
        };
        let mut new = old.clone();
        new.agents[0].last = Some("deposit".into());
        new.agents[0].last_result = Some("success".into());
        new.agents[0].last_tick = Some(8);
        new.agents[1].last = Some("gather".into());
        new.agents[1].last_result = Some("success".into());
        new.agents[1].last_tick = Some(8);
        new.events.push(EventFrame {
            kind: Some("fauna_spawned".into()),
            text: "leviathan".into(),
            ..default()
        });
        assert_eq!(
            cues(&old, &new, &Replay::default(), true, Some(1)),
            vec![Cue::Gather]
        );
        assert!(cues(&old, &new, &Replay::default(), true, None).is_empty());
    }

    #[test]
    fn seat_hears_a_sighting_once_per_herd() {
        let old = Frame::default();
        let mut now = Frame {
            tick: 10,
            ..default()
        };
        for id in [1, 2] {
            now.fauna.push(FaunaFrame {
                id,
                kind: "trellis_grazer".into(),
                x: 15.,
                y: 10.,
                ..default()
            });
        }
        let map = Replay::default();
        let heard = heard(&old, &now, &map, true, Some(0));
        assert_eq!(heard.len(), 1);
        assert_eq!(heard[0].cue, Cue::Grazer);
        assert_eq!(heard[0].at, Some(Vec2::new(15., 10.)));
        let mut later = now.clone();
        later.fauna.remove(0);
        assert!(cues(&now, &later, &map, true, Some(0)).is_empty());
        later.fauna[0].kind = "leviathan".into();
        assert_eq!(
            cues(&now, &later, &map, true, Some(0)),
            vec![Cue::Leviathan]
        );
    }

    #[test]
    fn physical_processing_requires_observed_pending_work_and_success() {
        let old = Frame {
            tick: 9,
            agents: vec![crate::replay::AgentFrame::default(); 2],
            ..default()
        };
        let mut new = old.clone();
        new.tick = 10;
        let a = &mut new.agents[0];
        a.action = "process".into();
        a.last = Some("process".into());
        a.last_result = Some("pending".into());
        a.last_tick = Some(10);
        assert!(
            heard_with_phases(
                &old,
                &new,
                &Replay::default(),
                true,
                Some(0),
                (true, true, true)
            )
            .is_empty(),
            "intent alone is silent"
        );
        new.agents[0].own_work_pending = true;
        let cues = heard_with_phases(
            &old,
            &new,
            &Replay::default(),
            true,
            Some(0),
            (true, true, true),
        );
        assert_eq!(
            cues.iter().map(|h| h.cue).collect::<Vec<_>>(),
            vec![Cue::ProcessStart]
        );
        assert!(
            heard_with_phases(
                &new,
                &new,
                &Replay::default(),
                true,
                Some(0),
                (true, true, true)
            )
            .is_empty()
        );
        assert!(
            heard_with_phases(
                &old,
                &new,
                &Replay::default(),
                true,
                Some(1),
                (true, true, true)
            )
            .is_empty()
        );
        let pending = new.clone();
        new.tick = 11;
        new.agents[0].last_tick = Some(11);
        new.agents[0].last_result = Some("interrupted".into());
        new.agents[0].own_work_pending = false;
        assert!(
            heard_with_phases(
                &pending,
                &new,
                &Replay::default(),
                true,
                Some(0),
                (true, true, true)
            )
            .is_empty()
        );
        new.agents[0].last_result = Some("success".into());
        assert_eq!(
            heard_with_phases(
                &pending,
                &new,
                &Replay::default(),
                true,
                Some(0),
                (true, true, true)
            )[0]
            .cue,
            Cue::Process
        );
        new.agents[0].own_action_observed = true;
        new.agents[0].last_tick = Some(12);
        assert!(
            heard_with_phases(
                &pending,
                &new,
                &Replay::default(),
                true,
                Some(0),
                (true, true, true)
            )
            .is_empty(),
            "future receipt cannot sound"
        );
    }

    #[test]
    fn physical_retreat_requires_placed_observed_event_not_a_pulse_or_text() {
        let old = Frame {
            tick: 9,
            agents: vec![crate::replay::AgentFrame::default()],
            ..default()
        };
        let mut new = old.clone();
        new.tick = 10;
        new.agents[0].last = Some("repel".into());
        new.agents[0].last_result = Some("success".into());
        new.agents[0].last_tick = Some(10);
        let hear = |b: &Frame, a: &Frame| {
            heard_with_phases(b, a, &Replay::default(), true, Some(0), (true, true, true))
        };
        assert_eq!(
            hear(&old, &new).iter().map(|h| h.cue).collect::<Vec<_>>(),
            vec![Cue::Repel]
        );
        new.events.push(EventFrame {
            text: "leviathan_repelled".into(),
            kind: Some("leviathan_repelled".into()),
            ..default()
        });
        assert_eq!(
            hear(&old, &new).len(),
            1,
            "untyped text cannot prove response"
        );
        new.events[0].tick = Some(10);
        assert_eq!(
            hear(&old, &new).len(),
            1,
            "unplaced event cannot invent a source"
        );
        new.events[0].fauna = Some(crate::replay::EventFauna {
            fauna_id: Some(3),
            ..default()
        });
        new.fauna.push(FaunaFrame {
            id: 3,
            kind: "leviathan".into(),
            x: 3.0,
            y: -4.0,
            ..default()
        });
        let events = hear(&old, &new);
        assert_eq!(
            events.iter().map(|h| h.cue).collect::<Vec<_>>(),
            vec![Cue::Repel, Cue::LeviathanRetreat]
        );
        assert_eq!(events[1].at, Some(Vec2::new(3.0, -4.0)));
        assert!(hear(&new, &new).is_empty(), "retained event cannot repeat");
        new.events[0].tick = Some(11);
        assert_eq!(hear(&old, &new).len(), 1, "future response cannot sound");
        assert_eq!(Cue::LeviathanRetreat.class(), Class::Alert);
    }

    #[test]
    fn a_burst_of_work_never_crowds_out_an_alert() {
        let mut replay = Replay::default();
        replay.subsystems.insert(
            "thermal".into(),
            crate::replay::SubsystemInfo { buffer_max: 100.0 },
        );
        let old = Frame {
            agents: vec![AgentFrame::default(); 4],
            buffers: Some([("thermal".to_string(), 50.0)].into()),
            ..default()
        };
        let mut new = old.clone();
        new.tick = 1;
        for (agent, action) in new
            .agents
            .iter_mut()
            .zip(["gather", "process", "gather", "repel"])
        {
            agent.last = Some(action.into());
            agent.last_result = Some("success".into());
            agent.last_tick = Some(1);
        }
        new.buffers = Some([("thermal".to_string(), 10.0)].into());
        replay.frames = vec![old, new];
        let all = heard_between(&replay, 0, 1, false, None, 8);
        assert_eq!(all.len(), 5, "four actions and the alert");
        let cues: Vec<Cue> = heard_between(&replay, 0, 1, false, None, 4)
            .into_iter()
            .map(|h| h.cue)
            .collect();
        assert_eq!(
            cues,
            vec![Cue::Critical, Cue::Gather, Cue::Process, Cue::Gather],
            "the alert survives the budget, the work keeps its order"
        );
    }

    #[test]
    fn public_event_and_action_have_stable_cues() {
        let old = Frame {
            agents: vec![AgentFrame::default()],
            power_ok: Some(true),
            ..default()
        };
        let mut new = old.clone();
        new.agents[0].last = Some("process".into());
        new.agents[0].last_result = Some("success".into());
        new.agents[0].last_tick = Some(42);
        new.power_ok = Some(false);
        new.events.push(EventFrame {
            kind: Some("fauna_spawned".into()),
            text: "leviathan arrived".into(),
            ..default()
        });
        assert_eq!(
            cues(&old, &new, &Replay::default(), false, None),
            vec![Cue::Process, Cue::PowerDown, Cue::Leviathan]
        );
    }

    #[cfg(all(feature = "expedition", not(target_arch = "wasm32")))]
    #[test]
    fn chapter_accents_have_distinct_quiet_sources() {
        let mut heard = Vec::new();
        for chapter in 0..8 {
            let (sound, shot) = FieldCue(chapter).scene().unwrap();
            assert!(shot.shaped() && !shot.alert && shot.gain <= 0.5);
            assert!(!heard.contains(&sound));
            heard.push(sound);
        }
        assert!(FieldCue(8).scene().is_none());
    }

    #[test]
    fn every_sound_file_exists_and_is_fetched_once() {
        let root = std::path::Path::new(env!("CARGO_MANIFEST_DIR"));
        for file in SOUND_FILES {
            assert!(root.join(file).is_file(), "{file}");
        }
        let sources: Vec<_> = crate::asset_source::raw_sources().collect();
        let mut unique = sources.clone();
        unique.sort();
        unique.dedup();
        assert_eq!(unique.len(), sources.len(), "a file is fetched twice");
        assert_eq!(sources.len(), crate::asset_source::RAW_COUNT);
    }

    #[test]
    fn observed_materials_select_distinct_routine_cues_with_the_existing_trim() {
        for (material, cue, sound) in [
            (ContactMaterial::Generic, Cue::Gather, Sound::Gather),
            (
                ContactMaterial::Crystal,
                Cue::GatherCrystal,
                Sound::GatherCrystal,
            ),
            (ContactMaterial::Ore, Cue::GatherOre, Sound::GatherOre),
            (
                ContactMaterial::Biological,
                Cue::GatherBiological,
                Sound::GatherBiological,
            ),
        ] {
            assert_eq!(gather_cue(material), cue);
            assert_eq!(cue.sound(), sound);
            assert_eq!(cue.class(), Class::Action);
            assert_eq!(cue.trim(), Cue::Gather.trim());
            assert_eq!(
                crate::ui::toasts::cue_toast(cue).unwrap().title,
                "Sample gathered"
            );
        }
    }

    /// Records what reaches the output.
    #[derive(Default)]
    struct Recorder {
        plays: Vec<(Sound, Bus, f32, f32)>,
        layers: Vec<(Layer, f32, f32)>,
        work: Vec<Option<Shot>>,
    }

    impl Speaker for Recorder {
        fn work(&mut self, shot: Option<Shot>) {
            self.work.push(shot);
        }
        fn play(&mut self, sound: Sound, bus: Bus, shot: Shot) -> bool {
            self.plays.push((sound, bus, shot.gain, shot.pan));
            true
        }
        fn layer(&mut self, layer: Layer, gain: f32, pan: f32, _: f32) {
            self.layers.push((layer, gain, pan));
        }
        fn buses(&mut self, _: f32, _: [f32; 5]) {}
        fn stop(&mut self) {}
    }

    #[test]
    fn machinery_releases_on_interruption_pause_and_hidden_or_missing_work() {
        let listener = Listener::new(Vec2::ZERO, Vec2::X, 100.0);
        let pending = crate::replay::AgentFrame {
            action: "process".into(),
            last: Some("process".into()),
            last_result: Some("pending".into()),
            last_tick: Some(10),
            own_work_pending: true,
            x: Some(20.0),
            y: Some(0.0),
            ..default()
        };
        let mut frame = Frame {
            tick: 10,
            agents: vec![pending.clone(), pending],
            ..default()
        };
        let mut output = Recorder::default();
        machinery(&mut output, &frame, &listener, true, true, Some(0));
        assert!(output.work.last().unwrap().is_some());
        machinery(&mut output, &frame, &listener, false, true, Some(0));
        assert!(
            output.work.last().unwrap().is_none(),
            "pause silences the work layer"
        );
        frame.agents[0].own_work_pending = false;
        machinery(&mut output, &frame, &listener, true, true, Some(0));
        assert!(
            output.work.last().unwrap().is_none(),
            "interruption stops own work even if a teammate is pending"
        );
        machinery(&mut output, &frame, &listener, true, true, None);
        assert!(
            output.work.last().unwrap().is_none(),
            "missing seat identity cannot hear a scientist's work"
        );
        frame.agents[0].own_work_pending = true;
        frame.agents[0].x = Some(f32::NAN);
        machinery(&mut output, &frame, &listener, true, true, Some(0));
        assert!(
            output.work.last().unwrap().is_none(),
            "malformed location cannot place work"
        );
    }

    #[test]
    fn repeller_charge_requires_pending_execution_and_does_not_repeat() {
        let old = Frame {
            tick: 9,
            agents: vec![crate::replay::AgentFrame::default()],
            ..default()
        };
        let mut new = old.clone();
        new.tick = 10;
        new.agents[0].action = "repel".into();
        let hear = |a: &Frame, b: &Frame| {
            heard_with_phases(a, b, &Replay::default(), true, Some(0), (true, true, true))
        };
        assert!(hear(&old, &new).is_empty());
        new.agents[0].last = Some("repel".into());
        new.agents[0].last_result = Some("pending".into());
        new.agents[0].last_tick = Some(10);
        assert_eq!(hear(&old, &new)[0].cue, Cue::RepelCharge);
        assert!(hear(&new, &new).is_empty());
        new.agents[0].last_tick = Some(11);
        assert!(hear(&old, &new).is_empty());
    }

    /// Two frames where much happens that only the spectator sees: the
    /// teammate's gather far to the right, a leviathan and a hunting stalker
    /// to the left, power loss, an outpost thaw and a team message.
    fn busy_frames() -> (Replay, Frame, Frame) {
        let mut replay: Replay =
            Replay::from_json(include_str!("../assets/sample_replay.json")).unwrap();
        replay.frames.truncate(1);
        let mut old = replay.frames[0].clone();
        old.power_ok = Some(true);
        old.fauna = vec![FaunaFrame {
            id: 3,
            kind: "stalker".into(),
            x: -120.0,
            y: 60.0,
            state: "patrolling".into(),
            zone: None,
            target: None,
            departs_in: None,
            repel_points: None,
            repel_left: None,
            strike_ready: None,
        }];
        old.zones = Some(vec![ZoneFrame {
            id: 0,
            terrain: "frozen".into(),
            thaw: 0.0,
            bio: 0.0,
        }]);
        let mut new = old.clone();
        new.tick += 2;
        new.power_ok = Some(false);
        new.fauna[0].state = "hunting".into();
        new.zones.as_mut().unwrap()[0].terrain = "thawing".into();
        new.events.push(EventFrame {
            kind: Some("fauna_spawned".into()),
            text: "leviathan".into(),
            zones: vec![1],
            ..default()
        });
        new.agents[0].x = Some(10.0);
        new.agents[0].y = Some(0.0);
        new.agents[0].last = Some("deposit".into());
        new.agents[0].last_result = Some("success".into());
        new.agents[0].last_tick = Some(new.tick);
        new.agents[1].x = Some(180.0);
        new.agents[1].y = Some(30.0);
        new.agents[1].last = Some("gather".into());
        new.agents[1].last_result = Some("success".into());
        new.agents[1].last_tick = Some(new.tick);
        replay.frames = vec![old.clone(), new.clone()];
        (replay, old, new)
    }

    #[test]
    fn a_seat_output_carries_only_what_the_seat_saw() {
        let (replay, _, new) = busy_frames();
        let listener = Listener::new(Vec2::ZERO, Vec2::X, 100.0);

        // The spectator hears the teammate, the fauna, the power and the thaw.
        let mut spectator = Recorder::default();
        let mut duck = Duck::default();
        let all = heard_between(&replay, 0, 1, false, None, 8);
        voice(Some(&mut spectator), &all, &listener, &mut duck);
        let sounds: Vec<Sound> = spectator.plays.iter().map(|p| p.0).collect();
        assert!(sounds.contains(&Sound::Gather) && sounds.contains(&Sound::Leviathan));
        assert!(duck.gain() < 1.0);

        // Seat 0 hears its own deposit, placed at itself, and nothing else:
        // no teammate, no fauna, no alert, and so no ducking.
        let mut seat = Recorder::default();
        let mut duck = Duck::default();
        let cues = heard_between(&replay, 0, 1, true, Some(0), 8);
        voice(Some(&mut seat), &cues, &listener, &mut duck);
        assert_eq!(seat.plays.len(), 1);
        let (sound, bus, _, pan) = seat.plays[0];
        assert!(matches!(
            sound,
            Sound::DepositThermal | Sound::DepositPower | Sound::DepositBio
        ));
        assert_eq!(bus, Bus::World);
        assert_eq!(pan, listener.place(Vec2::new(10.0, 0.0), 1.0).1);
        assert_eq!(cues[0].at, Some(Vec2::new(10.0, 0.0)));
        assert_eq!(duck.gain(), 1.0);

        // A seat with no scientist of its own hears nothing.
        assert!(heard_between(&replay, 0, 1, true, None, 8).is_empty());
        let _ = new;
    }

    #[test]
    fn a_seat_ambience_uses_only_the_nodes_it_knows() {
        use crate::seat::fixtures;
        use crate::seat::model::{frames_from_view, grow_nodes, replay_from_hello};
        use thaw_protocol::seat::SeatServerMessage;

        let msgs = fixtures::session();
        let hello = msgs
            .iter()
            .find_map(|m| match m {
                SeatServerMessage::Hello(h) => Some(h.clone()),
                _ => None,
            })
            .unwrap();
        let (mut replay, mut world) = replay_from_hello(&hello);
        let listener = Listener::new(Vec2::ZERO, Vec2::X, 150.0);
        let mut vents = 0;
        let mut plays = 0;
        for msg in &msgs {
            let SeatServerMessage::View(view) = msg else {
                continue;
            };
            grow_nodes(&mut replay, &view.obs);
            let (frame, _) = frames_from_view(&replay, &mut world, &hello, view.tick, &view.obs);
            // Every vent the seat hears is a node in its memory at this view.
            for (layer, at) in emitters(&replay, &frame) {
                if layer != Layer::Vent {
                    continue;
                }
                vents += 1;
                assert!(
                    replay.map.resources.iter().any(|n| {
                        replay.node_position(n) == Some(at)
                            && view.obs.known_nodes.iter().any(|k| k.node_id == Some(n.id))
                    }),
                    "vent at {at} unknown to the seat at tick {}",
                    view.tick
                );
            }
            replay.push_frame(frame.clone());
            let mut out = Recorder::default();
            ambience(&mut out, &replay, &frame, &listener, true);
            let n = replay.frames.len();
            if n >= 2 {
                let mut duck = Duck::default();
                let heard =
                    heard_between(&replay, n - 2, n - 1, true, Some(hello.seat as usize), 8);
                for h in &heard {
                    assert!(h.cue.class() == Class::Action, "{h:?}");
                }
                voice(Some(&mut out), &heard, &listener, &mut duck);
            }
            plays += out.plays.len();
        }
        assert!(vents > 0, "the session knows a geothermal node");
        let _ = plays;
    }

    /// Through the real mixer: with routine work filling every voice it may
    /// use, an alert and the ending stinger still play.
    #[test]
    fn alerts_and_the_stinger_play_over_busy_routine_work() {
        use std::sync::{Arc, Mutex};

        use engine::{Capture, CaptureSettings, render};

        struct Tap<'a> {
            engine: &'a mut Engine<Capture>,
            played: Vec<(Sound, bool)>,
        }
        impl Speaker for Tap<'_> {
            fn play(&mut self, sound: Sound, bus: Bus, shot: Shot) -> bool {
                let played = self.engine.play(sound, bus, shot);
                self.played.push((sound, played));
                played
            }
            fn layer(&mut self, _: Layer, _: f32, _: f32, _: f32) {}
            fn buses(&mut self, _: f32, _: [f32; 5]) {}
            fn stop(&mut self) {}
        }

        let slot = Arc::new(Mutex::new(None));
        let mut engine: Engine<Capture> = Engine::new(CaptureSettings {
            rate: 44_100,
            renderer: slot.clone(),
        })
        .unwrap();
        let listener = Listener::new(Vec2::ZERO, Vec2::X, 100.0);
        let mut duck = Duck::default();
        let far = Some(Vec2::new(150.0, 0.0));
        let heard = |cues: &[Cue]| -> Vec<Heard> {
            cues.iter()
                .map(|&cue| Heard {
                    cue,
                    at: if cue.class() == Class::Stinger {
                        None
                    } else {
                        far
                    },
                    tick: 0,
                })
                .collect()
        };
        let mut out = Vec::new();
        let mut tap = Tap {
            engine: &mut engine,
            played: Vec::new(),
        };
        // Two batches of routine work, each sound a voice of its own.
        for batch in [
            [
                Cue::Deposit(0),
                Cue::Deposit(1),
                Cue::Deposit(2),
                Cue::Process,
            ],
            [Cue::Gather, Cue::Repel, Cue::Quarantine, Cue::Ice],
        ] {
            voice(Some(&mut tap), &heard(&batch), &listener, &mut duck);
            render(&slot, &mut out, 441);
        }
        assert!(tap.played.iter().all(|p| p.1), "{:?}", tap.played);
        tap.played.clear();
        voice(
            Some(&mut tap),
            &heard(&[Cue::Critical, Cue::Win]),
            &listener,
            &mut duck,
        );
        assert_eq!(
            tap.played,
            vec![(Sound::Critical, true), (Sound::Win, true)],
            "the alert and the stinger play"
        );
    }

    /// Record a mixdown of a fixture recording through the real mixer,
    /// without a device:
    /// `THAW_AUDIO_MIXDOWN=out.wav cargo test mixdown -- --ignored --nocapture`.
    /// Optional: `_REC` (a `.thawrec`, default art_repel), `_START` (tick;
    /// default the busiest window), `_TPS` (ticks a second, default 2x),
    /// `_SECONDS` (default 20), `_FOLLOW` (a scientist the listener follows,
    /// as the follow camera at `_ZOOM`, default 2.3), `_EGO` (a scientist
    /// the listener hears as, from its first-person eye), `_MUTE` (`world`
    /// or `ambience`, for stems). Each one-shot is printed as a `cue` line
    /// (time, sound, gain, pan, cutoff, send), or a `drop` line when the
    /// mixer refused it (a repeat, or no voice free).
    /// `_SEAT` reads a filtered seat JSONL capture instead of `_REC`; `_PACK`
    /// consumes an optional contact-sound pack and asserts its decoded samples
    /// differ from the bundled fallback. Run only this ignored test in its own
    /// process when selecting a pack, because runtime pack selection is global.
    #[test]
    #[ignore]
    fn mixdown() {
        use std::sync::{Arc, Mutex};

        use engine::{Capture, CaptureSettings, render};

        struct Tap<'a> {
            engine: &'a mut Engine<Capture>,
            at: f32,
        }
        impl Speaker for Tap<'_> {
            fn play(&mut self, sound: Sound, bus: Bus, shot: Shot) -> bool {
                let played = self.engine.play(sound, bus, shot);
                eprintln!(
                    "{} {:.3} {sound:?} {:.3} {:.3} {:.0} {:.2}",
                    if played { "cue" } else { "drop" },
                    self.at + shot.delay,
                    shot.gain,
                    shot.pan,
                    shot.cutoff,
                    shot.wet
                );
                played
            }
            fn work(&mut self, shot: Option<Shot>) {
                self.engine.work(shot);
            }
            fn layer(&mut self, layer: Layer, gain: f32, pan: f32, cutoff: f32) {
                self.engine.layer(layer, gain, pan, cutoff);
            }
            fn buses(&mut self, master: f32, gains: [f32; 5]) {
                self.engine.buses(master, gains);
            }
            fn stop(&mut self) {
                self.engine.stop();
            }
        }

        let Ok(out_path) = std::env::var("THAW_AUDIO_MIXDOWN") else {
            return;
        };
        let env = |name: &str| std::env::var(format!("THAW_AUDIO_MIXDOWN_{name}")).ok();
        let num = |name: &str| env(name).map(|v| v.parse::<f32>().unwrap());
        let mut selected_contacts = Vec::new();
        if let Some(path) = env("PACK") {
            let path = std::path::Path::new(&path).canonicalize().unwrap();
            let pack =
                crate::art::presentation::parse(&std::fs::read_to_string(&path).unwrap()).unwrap();
            let root = path.parent().unwrap().join(&pack.root);
            selected_contacts = pack
                .contact_sounds
                .keys()
                .map(|kind| match kind.as_str() {
                    "crystal" => Sound::GatherCrystal,
                    "ore" => Sound::GatherOre,
                    "biological" => Sound::GatherBiological,
                    _ => unreachable!(),
                })
                .collect();
            selected_contacts.extend(
                pack.action_sounds
                    .keys()
                    .map(|key| Sound::from_action_key(key).expect("validated action phase")),
            );
            crate::art::presentation::install(pack);
            configure_contact_samples(root.to_str().unwrap());
        }
        let rec = env("REC").unwrap_or_else(|| {
            concat!(
                env!("CARGO_MANIFEST_DIR"),
                "/tests/art_fixtures/art_repel.thawrec"
            )
            .into()
        });
        let mut own = None;
        let replay = if let Some(path) = env("SEAT") {
            use thaw_protocol::seat::SeatServerMessage;
            let messages =
                crate::seat::link::parse_capture(&std::fs::read_to_string(path).unwrap()).unwrap();
            let hello = messages
                .iter()
                .find_map(|m| match m {
                    SeatServerMessage::Hello(h) => Some(h),
                    _ => None,
                })
                .expect("seat capture needs a hello");
            own = Some(hello.seat as usize);
            let (mut replay, mut world) = crate::seat::model::replay_from_hello(hello);
            for message in &messages {
                if let SeatServerMessage::View(view) = message
                    && view.obs.agent.id == hello.seat
                {
                    crate::seat::model::grow_nodes(&mut replay, &view.obs);
                    let (frame, _) = crate::seat::model::frames_from_view(
                        &replay, &mut world, hello, view.tick, &view.obs,
                    );
                    replay.push_frame(frame);
                }
            }
            assert!(
                !replay.frames.is_empty(),
                "seat capture needs matching filtered views"
            );
            crate::replay::ReplayRes(replay)
        } else {
            crate::replay::ReplayRes(
                crate::adapter::replay_from_recording(&std::fs::read(rec).unwrap()).unwrap(),
            )
        };
        let mut replay = replay;
        replay.register::<crate::fx::beats::BeatTable>();
        const RATE: u32 = 44_100;
        const FPS: usize = 60;
        let seconds = num("SECONDS").unwrap_or(20.0);
        let tick_rate = replay.episode.tick_rate.unwrap_or(60.0);
        let tps = num("TPS").unwrap_or(2.0 * tick_rate);
        let span = seconds * tps;

        // The window with the most cues, unless a start is given.
        let start = num("START").unwrap_or_else(|| {
            let mut ticks: Vec<f32> = (1..replay.frames.len())
                .flat_map(|i| heard_between(&replay, i - 1, i, own.is_some(), own, 4))
                .map(|h| h.tick as f32)
                .collect();
            ticks.extend(
                replay
                    .table::<crate::fx::beats::BeatTable>()
                    .unwrap()
                    .gather_contacts(replay.first_tick(), replay.last_tick())
                    .filter(|c| own.is_none_or(|id| c.agent == id))
                    .map(|c| c.tick),
            );
            ticks
                .iter()
                .copied()
                .max_by_key(|&t| ticks.iter().filter(|&&u| u >= t && u < t + span).count())
                .unwrap_or(replay.first_tick())
                - 0.5 * tps
        });

        let slot = Arc::new(Mutex::new(None));
        let mut engine: Engine<Capture> = Engine::new(CaptureSettings {
            rate: RATE,
            renderer: slot.clone(),
        })
        .unwrap();
        for sound in selected_contacts {
            let data = engine.data(sound);
            assert!(
                data != engine::load_sound(sound, None).unwrap(),
                "{sound:?} silently fell back to its bundled counterpart"
            );
            let peak = data
                .frames
                .iter()
                .map(|f| f.left.abs().max(f.right.abs()))
                .fold(0.0_f32, f32::max);
            eprintln!(
                "loaded {sound:?}: {} frames, decoded peak {:.3} dBFS",
                data.frames.len(),
                20.0 * peak.log10()
            );
        }
        let mut mix = AudioMix::default();
        match env("MUTE").as_deref() {
            Some("world") => mix.world = 0.0,
            Some("ambience") => mix.ambience = 0.0,
            _ => {}
        }
        let whole = listener(None, None, &replay);
        let follow = num("FOLLOW").map(|i| i as usize);
        let ego = num("EGO").map(|i| i as usize);
        let zoom = num("ZOOM").unwrap_or(2.3);
        let mut duck = Duck::default();
        let mut tick = start.max(replay.first_tick());
        let mut last = replay.sample(tick).a;
        let mut last_tick = tick;
        let mut samples = Vec::new();
        let mut count = 0;
        for frame in 0..(seconds * FPS as f32) as usize {
            tick += tps / FPS as f32;
            let eye = ego.and_then(|k| {
                crate::ego::eye_pose(
                    &replay,
                    None,
                    crate::ego::FogHistory::Off,
                    None,
                    k,
                    tick,
                    frame as f32 / FPS as f32,
                )
            });
            let listener = match (eye, follow.and_then(|i| replay.agent_position(i, tick))) {
                (Some(eye), _) => {
                    let rig = CameraRig::new(crate::camera::CameraMode::Ego, 1.0, true);
                    listener(Some(&rig), Some(&eye), &replay)
                }
                (None, Some(at)) => Listener::new(at, Vec2::X, 1.0 / whole.right.x / zoom)
                    .in_room(mix::room(&replay, at)),
                (None, None) => whole,
            };
            let mut tap = Tap {
                engine: &mut engine,
                at: frame as f32 / FPS as f32,
            };
            let index = replay.sample(tick).a;
            if index >= last {
                let heard = heard_interval(&replay, last_tick, tick, own.is_some(), own, 4);
                voice(Some(&mut tap), &heard, &listener, &mut duck);
                count += heard.len();
            }
            last = index;
            last_tick = tick;
            duck.update(1.0 / FPS as f32);
            machinery(
                &mut tap,
                replay.frame(tick),
                &listener,
                true,
                own.is_some(),
                own,
            );
            ambience(&mut tap, &replay, replay.frame(tick), &listener, true);
            let duck_gain = duck.gain();
            tap.buses(
                mix.master,
                Bus::ALL
                    .map(|bus| mix.gain(bus) * if bus == Bus::Ambience { duck_gain } else { 1.0 }),
            );
            render(&slot, &mut samples, RATE as usize / FPS);
        }

        let mut wav = Vec::new();
        let data = (samples.len() * 2) as u32;
        wav.extend_from_slice(b"RIFF");
        wav.extend_from_slice(&(36 + data).to_le_bytes());
        wav.extend_from_slice(b"WAVEfmt ");
        wav.extend_from_slice(&16u32.to_le_bytes());
        wav.extend_from_slice(&1u16.to_le_bytes());
        wav.extend_from_slice(&2u16.to_le_bytes());
        wav.extend_from_slice(&RATE.to_le_bytes());
        wav.extend_from_slice(&(RATE * 4).to_le_bytes());
        wav.extend_from_slice(&4u16.to_le_bytes());
        wav.extend_from_slice(&16u16.to_le_bytes());
        wav.extend_from_slice(b"data");
        wav.extend_from_slice(&data.to_le_bytes());
        for s in &samples {
            wav.extend_from_slice(&((s.clamp(-1.0, 1.0) * i16::MAX as f32) as i16).to_le_bytes());
        }
        std::fs::write(&out_path, wav).unwrap();
        eprintln!("{out_path}: ticks {start:.0} to {tick:.0}, {count} cues");
    }
}
