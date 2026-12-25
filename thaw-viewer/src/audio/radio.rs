//! Sound only from actual delivered seat messages: the recorded line when there
//! is one, otherwise a short tone that is the same for every message. Queue at
//! most three; captions remain in the seat log either way.
//! A clip plays from the sender when the seat's own view places the sender
//! within earshot, otherwise head-locked in the headset (`mix::radio_shot`).
use super::{
    AudioMix, AudioState, Bus, Output,
    bank::Sound,
    mix::{Shot, Speaker, radio_shot},
};
use crate::playback::Playback;
use crate::replay::{Replay, ReplayRes};
use bevy::prelude::*;
use serde::Deserialize;
use std::collections::{HashSet, VecDeque};
use std::sync::OnceLock;
use thaw_protocol::seat::SeatRadioMessage;

/// Seconds between a report and its first word. The work that prompts a line
/// lands on the same tick, and would cover that word.
const KEY_UP: f32 = 0.35;

/// Seconds between two wordless tones. Someone who has turned repeats a report
/// every few ticks; the captions keep up with that, the ear should not have to.
const TONE_GAP: f64 = 8.0;

#[derive(Deserialize)]
pub struct Phrase {
    #[cfg(test)]
    id: String,
    #[serde(default)]
    pub companion: bool,
    pub sender: u32,
    pub text: String,
}

pub fn phrases() -> &'static [Phrase] {
    static PHRASES: OnceLock<Vec<Phrase>> = OnceLock::new();
    PHRASES.get_or_init(|| {
        serde_json::from_str(include_str!("../../../tools/viewer/radio/phrases.json"))
            .expect("radio phrase bank")
    })
}

fn matched(message: &SeatRadioMessage) -> Option<Sound> {
    let text = message.payload.get("Note")?.get("text")?.as_str()?;
    phrases()
        .iter()
        .position(|p| p.sender == message.sender && p.text == text)
        .map(|i| Sound::RADIO[i])
}

/// What an arriving message sounds like, and whose voice it is. Without a
/// recorded line it is one tone that depends on nothing in the message, so it
/// says no more than that something came in.
fn arrival(message: &SeatRadioMessage) -> (Sound, Option<u32>) {
    match matched(message) {
        Some(line) => (line, Some(message.sender)),
        None => (Sound::Message, None),
    }
}

#[derive(Resource, Default)]
pub struct RadioState {
    session: String,
    seen: HashSet<String>,
    queue: VecDeque<(Sound, Option<u32>)>,
    /// When the last wordless tone was let in.
    toned: Option<f64>,
}

impl RadioState {
    /// Messages close together share one tone; the oldest of a backlog goes.
    fn push(&mut self, next: (Sound, Option<u32>), now: f64) {
        if next.1.is_none() {
            if self.toned.is_some_and(|last| now - last < TONE_GAP) {
                return;
            }
            self.toned = Some(now);
        }
        if self.queue.len() == 3 {
            self.queue.pop_front();
        }
        self.queue.push_back(next);
    }
}

/// Where the seat knows `sender` stands at `tick`: its own frame places a
/// teammate only while in view in a zone, so nothing else is read.
fn sender_at(replay: &Replay, tick: f32, sender: u32) -> Option<Vec2> {
    let agent = replay.try_frame(tick)?.agents.get(sender as usize)?;
    agent.x.zip(agent.y).map(|(x, y)| Vec2::new(x, y))
}

#[allow(clippy::too_many_arguments)]
pub(super) fn update(
    time: Res<Time>,
    mix: Res<AudioMix>,
    audio: Res<AudioState>,
    replay: Option<Res<ReplayRes>>,
    playback: Option<Res<Playback>>,
    seat: Option<Res<crate::seat::SeatRes>>,
    mut state: ResMut<RadioState>,
    mut output: NonSendMut<Output>,
) {
    let Some(seat) = seat else {
        return;
    };
    let (Some(hello), Some(view)) = (seat.hello.as_ref(), seat.latest.as_ref()) else {
        return;
    };
    let keys: HashSet<_> = view
        .obs
        .radio
        .iter()
        .map(|m| serde_json::to_string(m).expect("radio message"))
        .collect();
    if state.session != hello.session_id {
        state.session.clone_from(&hello.session_id);
        state.seen = keys;
        state.queue.clear();
        state.toned = None;
        return;
    }
    for message in &view.obs.radio {
        let key = serde_json::to_string(message).expect("radio message");
        if !state.seen.contains(&key) {
            state.push(arrival(message), time.elapsed_secs_f64());
        }
    }
    state.seen = keys;
    if !mix.enabled || mix.radio == 0.0 {
        state.queue.clear();
        return;
    }
    if let Some((sound, sender)) = state.queue.front().copied()
        && let Some(engine) = output.speaker(&mix)
        && engine.play(
            sound,
            Bus::Radio,
            match sender {
                Some(sender) => Shot {
                    delay: KEY_UP,
                    ..radio_shot(
                        audio.listener.as_ref(),
                        replay
                            .as_deref()
                            .zip(playback.as_deref())
                            .and_then(|(r, p)| sender_at(r, p.tick, sender)),
                    )
                },
                None => Shot::flat(1.0),
            },
        )
    {
        #[cfg(all(feature = "expedition", not(target_arch = "wasm32")))]
        super::device::note("radio", sound.path());
        state.queue.pop_front();
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn every_recording_matches_its_caption_and_role() {
        assert_eq!(phrases().len(), Sound::RADIO.len());
        let mut seen = HashSet::new();
        for (phrase, sound) in phrases().iter().zip(Sound::RADIO) {
            assert!(seen.insert((phrase.sender, &phrase.text)));
            assert_eq!(
                sound.path(),
                format!("assets/audio/radio_{}.ogg", phrase.id)
            );
        }
    }

    #[test]
    fn sender_and_received_text_must_match_and_changed_payloads_are_not_repaired() {
        let mut message = SeatRadioMessage {
            sender: 0,
            tick: 20,
            received_tick: 35,
            payload: serde_json::json!({"Note":{"text":"Returning with samples."}}),
        };
        assert_eq!(matched(&message), Some(Sound::RadioFourierReturning));
        message.sender = 1;
        assert!(matched(&message).is_none());
        message.sender = 0;
        message.payload = serde_json::json!({"Note":{"text":"Returning with corruption."}});
        assert!(matched(&message).is_none());
        message.payload = serde_json::json!({"Intent":{"text":"Returning with samples."}});
        assert!(matched(&message).is_none());
    }

    #[test]
    fn every_message_without_a_recorded_line_sounds_the_same() {
        let tone = (Sound::Message, None);
        let mut state = RadioState::default();
        for (sender, payload) in [
            (
                3,
                serde_json::json!({"Note":{"text":"Fourier, take the thermal run."}}),
            ),
            (
                1,
                serde_json::json!({"Note":{"text":"Nansen is out of power."}}),
            ),
            (
                2,
                serde_json::json!({"Alert":{"kind":"leviathan","zone":4}}),
            ),
            (0, serde_json::json!("unreadable")),
        ] {
            let message = SeatRadioMessage {
                sender,
                tick: 20,
                received_tick: 35,
                payload,
            };
            assert_eq!(arrival(&message), tone);
            state.push(arrival(&message), 1.0);
        }
        assert_eq!(state.queue, [tone], "a burst is one tone");
        state.queue.clear();
        state.push((Sound::RadioFourierReturning, Some(0)), 1.5);
        state.push(tone, 1.0 + TONE_GAP / 2.0);
        assert_eq!(state.queue.len(), 1, "a line always sounds, a tone waits");
        state.push(tone, 1.0 + TONE_GAP);
        assert_eq!(state.queue.len(), 2);
    }

    #[test]
    fn a_sender_is_placed_only_where_the_seat_frame_puts_it() {
        use crate::replay::{AgentFrame, Frame};
        let mut replay = Replay::default();
        let seen = AgentFrame {
            x: Some(40.0),
            y: Some(-10.0),
            ..Default::default()
        };
        replay.frames.push(Frame {
            tick: 10,
            agents: vec![AgentFrame::default(), seen],
            ..Default::default()
        });
        assert_eq!(sender_at(&replay, 10.0, 1), Some(Vec2::new(40.0, -10.0)));
        assert_eq!(sender_at(&replay, 10.0, 0), None, "out of view: no point");
        assert_eq!(sender_at(&replay, 10.0, 5), None, "no such scientist");
    }
}
