//! Voice only from actual delivered seat messages. Queue at most three clips;
//! captions remain in the seat log even when muted or no phrase matches.
//! A clip plays from the sender when the seat's own view places the sender
//! within earshot, otherwise head-locked in the headset (`mix::radio_shot`).
use super::{
    AudioMix, AudioState, Bus, Output,
    bank::Sound,
    mix::{Speaker, radio_shot},
};
use crate::playback::Playback;
use crate::replay::{Replay, ReplayRes};
use bevy::prelude::*;
use serde::Deserialize;
use std::collections::{HashSet, VecDeque};
use std::sync::OnceLock;
use thaw_protocol::seat::SeatRadioMessage;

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

#[derive(Resource, Default)]
pub struct RadioState {
    session: String,
    seen: HashSet<String>,
    queue: VecDeque<(Sound, u32)>,
}

/// Where the seat knows `sender` stands at `tick`: its own frame places a
/// teammate only while in view in a zone, so nothing else is read.
fn sender_at(replay: &Replay, tick: f32, sender: u32) -> Option<Vec2> {
    let agent = replay.try_frame(tick)?.agents.get(sender as usize)?;
    agent.x.zip(agent.y).map(|(x, y)| Vec2::new(x, y))
}

pub(super) fn update(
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
        return;
    }
    for message in &view.obs.radio {
        let key = serde_json::to_string(message).expect("radio message");
        if !state.seen.contains(&key)
            && let Some(sound) = matched(message)
        {
            if state.queue.len() == 3 {
                state.queue.pop_front();
            }
            state.queue.push_back((sound, message.sender));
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
            radio_shot(
                audio.listener.as_ref(),
                replay
                    .as_deref()
                    .zip(playback.as_deref())
                    .and_then(|(r, p)| sender_at(r, p.tick, sender)),
            ),
        )
    {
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
