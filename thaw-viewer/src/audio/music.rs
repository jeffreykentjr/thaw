//! The desktop game's score. One table, `SCORE`, says which piece belongs to
//! which moment. `Director` decides what plays from what the player has
//! already seen: it plays a piece once, rests, then plays the next one.
//!
//! The mood comes only from the seat's own observation, the open screen and
//! the end card. Nothing here reads the simulator, so the music can never
//! announce an animal out of view or a corrupted teammate.

use bevy::prelude::*;

use super::{AudioMix, AudioState, Output};
use crate::playback::Playback;
use crate::replay::{Frame, Replay, ReplayRes};
use crate::seat::SeatRes;
use crate::seat::model::{SeatFrame, SeatFrames};
use crate::ui::screens::Screen;

/// A moment that has its own music.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Mood {
    Menu,
    Calm,
    Pressure,
    /// A stalker, or the leviathan, in sight. The larger animal wins.
    Stalker,
    Leviathan,
    Story,
    Win,
    Loss,
}

pub struct Piece {
    pub mood: Mood,
    pub title: &'static str,
    pub author: &'static str,
    /// Playing level against the other pieces, in dB.
    pub level: f32,
    pub bytes: &'static [u8],
}

macro_rules! score {
    ($($mood:ident $file:literal $title:literal $author:literal $level:literal;)*) => {
        pub const SCORE: &[Piece] = &[$(Piece {
            mood: Mood::$mood,
            title: $title,
            author: $author,
            level: $level,
            bytes: include_bytes!(concat!("../../assets/music/", $file, ".ogg")),
        }),*];
    };
}

include!("score.rs");

/// Who recorded the effects, by what their licenses ask.
const RECORDINGS_BY_4: &str = "Ice Breaking by Angel_Perez_Grandi (freesound.org/s/49190), dropping a backpack with variations by jerry.berumen (freesound.org/s/771046), solid steel hammering LOOP 130903_00 (freesound.org/s/207758) and indutrial hydraulic pump LOOP 160531_0886 (freesound.org/s/346815) by klankbeeld";
const RECORDINGS_BY_3: &str = "Frozen Lake Ice and Water Sounds Shotgun Ice Cracking by Andrew5DMII (freesound.org/s/146419), Construction Hammer by Czarcazas (freesound.org/s/330796)";
const RECORDINGS_FREE: &str = "alexmol, blaukreuz, CapsLok, Crinkem, darthbaul, DBlover, Diramus, guitar_paul1, guyburns, iccleste, idomusics, Kodack, kyles, Mendenhall02, Mihacappy, mshahen, NOAA PMEL Acoustics Program, Nox_Sound, PasekaM, Ryding, sevenbsb, SignatureSoundsOrg, VaderNinja, Zabuhailo, National Park Service, Kenney, artisticdude";

/// The credits screen: a heading and its lines, for the music and then for
/// everything else that sounds. Homebrew and AppImage players never see the
/// download's Credits folder, so this holds all the licenses ask for.
pub fn credits() -> Vec<(String, String)> {
    let mut authors: Vec<(&str, Vec<&str>)> = vec![];
    for piece in SCORE {
        match authors.iter_mut().find(|(a, _)| *a == piece.author) {
            Some((_, titles)) => titles.push(piece.title),
            None => authors.push((piece.author, vec![piece.title])),
        }
    }
    let mut out: Vec<(String, String)> = authors
        .into_iter()
        .map(|(author, titles)| {
            let site = match author {
                "Scott Buckley" => "www.scottbuckley.com.au",
                _ => "chriszabriskie.com",
            };
            (
                format!("Music by {author}, {site}, edited, CC BY 4.0"),
                titles.join(", "),
            )
        })
        .collect();
    out.push((
        "Recordings, edited, CC BY 4.0".into(),
        RECORDINGS_BY_4.into(),
    ));
    out.push((
        "Recordings, edited, CC BY 3.0".into(),
        RECORDINGS_BY_3.into(),
    ));
    out.push((
        "Recordings, public domain and CC0".into(),
        RECORDINGS_FREE.into(),
    ));
    out.push((
        "Licenses".into(),
        "creativecommons.org/licenses/by/4.0, creativecommons.org/licenses/by/3.0".into(),
    ));
    out
}

impl Mood {
    /// Seconds of quiet after a piece ends, shortest and longest. None: the
    /// piece plays once and nothing follows it.
    fn rest(self) -> Option<(f32, f32)> {
        match self {
            Mood::Menu => Some((10., 20.)),
            Mood::Calm => Some((45., 110.)),
            Mood::Pressure => Some((15., 35.)),
            Mood::Stalker | Mood::Leviathan => Some((10., 25.)),
            Mood::Story => Some((3., 6.)),
            // One note, the wind, then the slower fall.
            Mood::Loss => Some((5., 9.)),
            Mood::Win => None,
        }
    }

    /// Seconds before its first piece, and that piece's fade in.
    fn entry(self) -> (f32, f32) {
        match self {
            Mood::Menu => (0.5, 1.5),
            Mood::Calm => (8., 3.),
            Mood::Pressure => (1.5, 3.),
            Mood::Stalker | Mood::Leviathan => (0.6, 1.2),
            Mood::Story => (0.4, 2.),
            Mood::Win | Mood::Loss => (0.8, 0.3),
        }
    }

    /// Seconds the last piece takes to leave when this mood begins.
    fn clear(self) -> f32 {
        match self {
            Mood::Stalker | Mood::Leviathan | Mood::Win | Mood::Loss => 1.5,
            Mood::Menu | Mood::Story => 2.5,
            Mood::Pressure => 4.,
            Mood::Calm => 7.,
        }
    }

    /// Seconds this mood must be wanted before it replaces `from`, so a
    /// reserve or an animal at the edge of view does not flip the score.
    fn patience(self, from: Mood) -> f32 {
        match (from, self) {
            (Mood::Stalker | Mood::Leviathan, Mood::Calm | Mood::Pressure) => 12.,
            (Mood::Leviathan, Mood::Stalker) => 12.,
            (Mood::Pressure, Mood::Calm) => 15.,
            (Mood::Calm, Mood::Pressure) => 3.,
            _ => 0.,
        }
    }
}

/// How many pieces a lost station gets: the note, then the slow fall.
const LOSSES: usize = 2;

/// What the director wants done this frame.
#[derive(Clone, Copy, Debug, PartialEq)]
pub enum Ask {
    Play { piece: usize, fade: f32 },
    Clear { fade: f32 },
}

/// Chooses pieces. Pure: time, the wanted mood and whether a piece is still
/// sounding go in, and at most one request comes out.
#[derive(Default)]
pub struct Director {
    mood: Option<Mood>,
    sounding: Option<usize>,
    /// Seconds until the next piece; None once a mood has nothing more.
    rest: Option<f32>,
    waited: f32,
    /// Pieces each mood has played, so they come round in turn.
    turns: [usize; 8],
    rests: u32,
}

impl Director {
    pub fn step(&mut self, dt: f32, want: Option<Mood>, sounding: bool) -> Option<Ask> {
        if self.sounding.is_some() && !sounding {
            self.sounding = None;
            self.rest = self.mood.and_then(Mood::rest).map(|(low, high)| {
                self.rests += 1;
                // Golden-ratio steps: uneven gaps that never cluster.
                low + (high - low) * (self.rests as f32 * 0.618_034).fract()
            });
            // An ending is heard once through.
            if self.mood == Some(Mood::Loss)
                && self.turns[Mood::Loss as usize].is_multiple_of(LOSSES)
            {
                self.rest = None;
            }
        }
        if want != self.mood {
            self.waited += dt;
            let patience = match (self.mood, want) {
                (Some(from), Some(to)) => to.patience(from),
                _ => 0.,
            };
            if self.waited < patience {
                return self.next(dt);
            }
            self.waited = 0.;
            self.mood = want;
            self.rest = want.map(|m| m.entry().0);
            if self.sounding.take().is_some() {
                let fade = want.map_or(2.5, Mood::clear);
                // The next piece enters as the last one is leaving.
                self.rest = self.rest.map(|r| r.max(fade * 0.5));
                return Some(Ask::Clear { fade });
            }
            return None;
        }
        self.waited = 0.;
        self.next(dt)
    }

    fn next(&mut self, dt: f32) -> Option<Ask> {
        let mood = self.mood?;
        if self.sounding.is_some() {
            return None;
        }
        let rest = self.rest.as_mut()?;
        *rest -= dt;
        if *rest > 0. {
            return None;
        }
        self.rest = None;
        let own: Vec<usize> = (0..SCORE.len())
            .filter(|&i| SCORE[i].mood == mood)
            .collect();
        let turn = &mut self.turns[mood as usize];
        let piece = *own.get(*turn % own.len().max(1))?;
        *turn += 1;
        self.sounding = Some(piece);
        Some(Ask::Play {
            piece,
            fade: mood.entry().1,
        })
    }

    /// Whether the win or loss piece has finished.
    fn done(&self) -> bool {
        matches!(self.mood, Some(Mood::Win | Mood::Loss))
            && self.sounding.is_none()
            && self.rest.is_none()
    }
}

/// A field scene is on screen. The film player sets it.
#[derive(Resource, Default)]
pub(crate) struct StoryOpen(pub bool);

/// The piece now playing, for the credits line and the recorder's log.
#[derive(Resource, Default, PartialEq, Debug)]
pub struct NowPlaying(pub Option<usize>);

/// A reserve this low is pressing; it stops pressing above `EASED`.
const LOW: f32 = 0.2;
const EASED: f32 = 0.3;

/// The mood of a running shift, from the seat's observation alone.
fn shift_mood(replay: &Replay, frame: &Frame, seen: Option<&SeatFrame>, pressed: bool) -> Mood {
    let sighted = |kind| {
        seen.is_some_and(|s| {
            s.visible_fauna
                .iter()
                .any(|f| f.fauna_type.as_deref() == Some(kind))
        })
    };
    if sighted("leviathan") {
        return Mood::Leviathan;
    }
    // Work beside a stalker already met keeps the shift's own music, until it
    // strikes: a trip past it every few loads would restart the piece each time.
    let met = |id| super::encounter(replay, frame.tick, id) == super::Meeting::Again;
    if sighted("stalker")
        && !frame
            .fauna
            .iter()
            .filter(|f| f.kind == "stalker")
            .all(|f| met(f.id))
    {
        return Mood::Stalker;
    }
    let limit = if pressed { EASED } else { LOW };
    let low = replay.subsystems.iter().any(|(name, s)| {
        s.buffer_max > 0.
            && frame
                .buffers
                .as_ref()
                .and_then(|b| b.get(name))
                .is_some_and(|v| *v < s.buffer_max * limit)
    });
    if low || frame.power_ok == Some(false) {
        Mood::Pressure
    } else {
        Mood::Calm
    }
}

pub(super) struct MusicPlugin;

impl Plugin for MusicPlugin {
    fn build(&self, app: &mut App) {
        app.init_non_send::<Conductor>()
            .init_resource::<StoryOpen>()
            .init_resource::<NowPlaying>();
    }
}

#[derive(Default)]
pub(super) struct Conductor {
    director: Director,
    generation: u64,
    ended: bool,
}

#[allow(clippy::too_many_arguments)]
pub(super) fn conduct(
    time: Res<Time<Real>>,
    mix: Res<AudioMix>,
    screen: Option<Res<Screen>>,
    story: Res<StoryOpen>,
    seat: Option<Res<SeatRes>>,
    frames: Option<Res<SeatFrames>>,
    replay: Option<Res<ReplayRes>>,
    playback: Option<Res<Playback>>,
    mut audio: ResMut<AudioState>,
    mut conductor: NonSendMut<Conductor>,
    mut output: NonSendMut<Output>,
    mut now: ResMut<NowPlaying>,
) {
    let (Some(screen), Some(seat)) = (screen, seat) else {
        return;
    };
    let Some(engine) = output.speaker(&mix) else {
        return;
    };
    let conductor = &mut *conductor;
    if conductor.generation != audio.generation {
        conductor.generation = audio.generation;
        conductor.ended = false;
    }
    let end = seat.0.end.as_ref();
    if end.is_some() && conductor.director.done() {
        conductor.ended = true;
    }
    let playing = *screen != Screen::Title && *screen != Screen::Debrief;
    let want = if let Some(end) = end.filter(|_| playing && !conductor.ended) {
        Some(if super::won(&end.outcome) {
            Mood::Win
        } else {
            Mood::Loss
        })
    } else if story.0 {
        Some(Mood::Story)
    } else if *screen == Screen::Title {
        Some(Mood::Menu)
    } else if end.is_some() {
        None
    } else if let (Some(replay), Some(playback)) = (&replay, &playback)
        && let Some(frame) = replay.try_frame(playback.tick)
    {
        let seen = frames.as_ref().and_then(|f| f.at(playback.tick));
        let pressed = conductor.director.mood == Some(Mood::Pressure);
        // Settings and credits opened from the title keep the title's music.
        if matches!(*screen, Screen::Settings | Screen::Credits)
            && conductor.director.mood == Some(Mood::Menu)
        {
            Some(Mood::Menu)
        } else {
            Some(shift_mood(replay, frame, seen, pressed))
        }
    } else {
        Some(Mood::Menu)
    };
    let held = matches!(*screen, Screen::Paused | Screen::Settings | Screen::Credits)
        && !matches!(want, Some(Mood::Menu | Mood::Story));
    engine.music_place(held);
    audio.quiet = held || story.0;
    // A pause holds the quiet between pieces too.
    let dt = if held {
        0.
    } else {
        time.delta_secs().min(0.25)
    };
    match conductor.director.step(dt, want, engine.music_sounding()) {
        Some(Ask::Play { piece, fade }) => {
            engine.music_play(&SCORE[piece], fade);
            super::device::note("music", (SCORE[piece].mood, SCORE[piece].title));
            now.0 = Some(piece);
        }
        Some(Ask::Clear { fade }) => {
            engine.music_clear(fade);
            super::device::note("music out", want);
            now.0 = None;
        }
        None if !engine.music_sounding() => {
            now.set_if_neq(NowPlaying(None));
        }
        None => {}
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::replay::SubsystemInfo;

    /// Run the director for `seconds`, with each piece lasting `length`.
    fn run(d: &mut Director, want: Mood, seconds: f32, length: f32) -> Vec<(f32, Ask)> {
        let (mut out, mut left) = (vec![], if d.sounding.is_some() { length } else { 0. });
        for i in 0..(seconds * 10.) as usize {
            left -= 0.1;
            if let Some(ask) = d.step(0.1, Some(want), left > 0.) {
                left = if matches!(ask, Ask::Play { .. }) {
                    length
                } else {
                    0.
                };
                out.push((i as f32 / 10., ask));
            }
        }
        out
    }

    #[test]
    fn the_credits_screen_holds_what_the_licenses_ask_for() {
        let shown: String = (credits().iter())
            .map(|(heading, body)| format!("{heading}\n{body}\n"))
            .collect();
        for piece in SCORE {
            assert!(shown.contains(piece.title), "{}", piece.title);
            assert!(shown.contains(piece.author), "{}", piece.author);
        }
        let book = concat!(
            env!("CARGO_MANIFEST_DIR"),
            "/../tools/viewer/world_sounds.json"
        );
        let book: serde_json::Value =
            serde_json::from_str(&std::fs::read_to_string(book).unwrap()).unwrap();
        let mut owed = 0;
        for (id, source) in book["sources"].as_object().unwrap() {
            let field = |name: &str| source[name].as_str().unwrap();
            let Some(version) = field("license").strip_prefix("CC BY ") else {
                continue;
            };
            owed += 1;
            let page = format!("freesound.org/s/{}", id.strip_prefix("fs").unwrap());
            let license = format!("creativecommons.org/licenses/by/{version}");
            let title = field("title").trim_end_matches(".wav");
            for want in [title, field("author"), &page, &license] {
                assert!(shown.contains(want), "{id} needs {want}");
            }
        }
        assert_eq!(owed, 6);
    }

    #[test]
    fn every_moment_has_music() {
        for mood in [
            Mood::Menu,
            Mood::Calm,
            Mood::Pressure,
            Mood::Stalker,
            Mood::Leviathan,
            Mood::Story,
            Mood::Win,
            Mood::Loss,
        ] {
            assert!(SCORE.iter().any(|p| p.mood == mood), "{mood:?}");
        }
    }

    #[test]
    fn a_loss_is_two_pieces_and_then_the_wind() {
        assert_eq!(
            SCORE.iter().filter(|p| p.mood == Mood::Loss).count(),
            LOSSES
        );
        let mut d = Director::default();
        let asks = run(&mut d, Mood::Loss, 300., 20.);
        assert_eq!(asks.len(), LOSSES);
        assert!(d.done());
    }

    #[test]
    fn a_piece_plays_once_then_rests_then_the_next_plays() {
        let mut d = Director::default();
        let asks = run(&mut d, Mood::Calm, 900., 120.);
        let plays: Vec<_> = asks
            .iter()
            .filter_map(|(t, a)| match a {
                Ask::Play { piece, .. } => Some((*t, *piece)),
                Ask::Clear { .. } => None,
            })
            .collect();
        assert!(plays.len() >= 4, "{plays:?}");
        for w in plays.windows(2) {
            assert_ne!(w[0].1, w[1].1, "the same piece twice running");
            let quiet = w[1].0 - w[0].0 - 120.;
            assert!((44.0..112.0).contains(&quiet), "{quiet} s of quiet");
        }
    }

    #[test]
    fn a_sighting_interrupts_and_a_glimpse_lost_does_not() {
        let mut d = Director::default();
        run(&mut d, Mood::Calm, 30., 120.);
        let asks = run(&mut d, Mood::Stalker, 4., 120.);
        assert_eq!(asks[0].1, Ask::Clear { fade: 1.5 });
        assert!(matches!(asks[1].1, Ask::Play { .. }) && asks[1].0 < 2.);
        assert!(run(&mut d, Mood::Calm, 10., 120.).is_empty());
        assert!(run(&mut d, Mood::Stalker, 5., 120.).is_empty());
        assert_eq!(
            run(&mut d, Mood::Calm, 14., 120.)[0].1,
            Ask::Clear { fade: 7. }
        );
    }

    #[test]
    fn the_ending_plays_once() {
        let mut d = Director::default();
        assert_eq!(run(&mut d, Mood::Win, 300., 40.).len(), 1);
        assert!(d.done());
    }

    fn station(power: f32) -> (Replay, Frame) {
        let mut replay = Replay::default();
        replay
            .subsystems
            .insert("power".into(), SubsystemInfo { buffer_max: 100. });
        let frame = Frame {
            buffers: Some([("power".to_string(), power)].into()),
            power_ok: Some(true),
            ..default()
        };
        (replay, frame)
    }

    #[test]
    fn the_shift_follows_the_observed_reserves_and_sightings() {
        let mood = |power, seen: Option<&SeatFrame>, pressed| {
            let (r, f) = station(power);
            shift_mood(&r, &f, seen, pressed)
        };
        assert_eq!(mood(60., None, false), Mood::Calm);
        assert_eq!(mood(15., None, false), Mood::Pressure);
        assert_eq!(mood(25., None, false), Mood::Calm);
        assert_eq!(mood(25., None, true), Mood::Pressure);
        let mut seen = SeatFrame::default();
        seen.visible_fauna
            .push(serde_json::from_str(r#"{"fauna_type":"stalker"}"#).unwrap());
        let (mut r, mut f) = station(60.);
        let stalker = crate::replay::FaunaFrame {
            id: 7,
            kind: "stalker".into(),
            ..default()
        };
        f.fauna.push(stalker);
        f.tick = 500;
        assert_eq!(shift_mood(&r, &f, Some(&seen), false), Mood::Stalker);
        // Back in view a trip later, it leaves the music alone.
        r.frames.push(f.clone());
        f.tick = 700;
        r.frames.push(f.clone());
        assert_eq!(shift_mood(&r, &f, Some(&seen), false), Mood::Calm);
        // Long after, it is a new meeting.
        r.frames.pop();
        f.tick = 1500;
        r.frames.push(f.clone());
        assert_eq!(shift_mood(&r, &f, Some(&seen), false), Mood::Stalker);
    }

    /// Only a sighting in the seat's own view changes the mood. Animals and
    /// corruption in the wider frame leave it alone.
    #[test]
    fn the_music_ignores_what_the_seat_has_not_seen() {
        let (r, mut f) = station(60.);
        f.fauna.push(crate::replay::FaunaFrame {
            kind: "leviathan".into(),
            ..default()
        });
        f.agents.push(crate::replay::AgentFrame {
            corruption: Some("sabotage".into()),
            ..default()
        });
        let seen = SeatFrame::default();
        assert_eq!(shift_mood(&r, &f, Some(&seen), false), Mood::Calm);
    }
}
