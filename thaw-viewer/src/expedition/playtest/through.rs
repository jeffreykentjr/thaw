//! One player goes through all fourteen missions with the real menus, films,
//! saves and replays. `.github/workflows/campaign.yml` runs it by hand.

use super::*;
use crate::expedition::{self as ex, Cinema, Expedition, Screen, SeatLink};
use crate::seat::SeatRes;
use bevy::prelude::{App, ButtonInput, KeyCode, MouseButton, Real, Time, World};
use std::fs;
use std::time::Duration;

fn host(w: &World) -> &Host {
    w.non_send::<Option<Host>>().as_ref().unwrap()
}

fn run_frame(w: &mut World, dt: Duration) {
    w.resource_mut::<Time<Real>>().advance_by(dt);
    w.run_system_cached(ex::run).unwrap();
    let x = w.resource::<Expedition>();
    assert!(x.error.is_none(), "{:?}", x.error);
    for event in w.resource::<SeatLink>().queue.drain() {
        if let LinkEvent::Message(msg) = event {
            if let Server::Error(err) = &*msg {
                eprintln!("host declined {}", err.text);
            }
            w.resource_mut::<SeatRes>().apply(*msg);
        }
    }
}

fn key(w: &mut World, k: KeyCode) {
    w.resource_mut::<ButtonInput<KeyCode>>().press(k);
    ex::cinema::press_film_key(w);
    ex::menu::press_menu_key(w);
    w.run_system_cached(crate::ui::screens::screen_keys)
        .unwrap();
    w.resource_mut::<ButtonInput<KeyCode>>().reset_all();
    run_frame(w, Duration::ZERO);
}

/// Where this run keeps its profile and saves. It must be empty and private.
fn private_profile() -> std::path::PathBuf {
    let home = std::env::var("XDG_DATA_HOME").expect("set XDG_DATA_HOME to an empty folder");
    let profile = campaign::profile().unwrap();
    assert!(profile.starts_with(home) && !profile.exists() && !ex::save::exists());
    profile
}

fn load(w: &World) -> Campaign {
    let c = Campaign::load();
    let x = &w.resource::<Expedition>().settings;
    assert_eq!(c.mission().id, x.mission().id);
    assert_eq!(
        serde_json::to_value(&c).unwrap(),
        serde_json::to_value(x).unwrap()
    );
    c
}

fn issue(w: &mut World, g: &Gesture) -> Result<(), String> {
    let mut seat = w.resource_mut::<SeatRes>();
    let hello = seat.hello.as_ref().ok_or("No desk")?;
    let turn = seat.open_turn().ok_or("No turn")?;
    Offer {
        tools: &turn.tools,
        arm: &hello.arm,
        obs: seat.latest.as_ref().map(|v| &v.obs),
    }
    .gesture(g, &hello.episode)
    .map_err(|e| e.words())?;
    let id = turn.turn_id;
    let call = g.call();
    let msg = seat
        .answer(id, &call.tool, call.arguments, g.source(false))
        .unwrap();
    w.resource::<SeatLink>().send(&msg);
    Ok(())
}

fn play_shift(w: &mut World, seed: u64) -> Vec<Value> {
    let config = host(w).config.clone();
    let (kind, pace) = (config.kind(), config.pace());
    let roles = if config.crew() {
        config.supply_roles()
    } else {
        &[]
    };
    let mut mind = Mind::new();
    let style = Style::EXPERT;
    let mut noise = Noise(seed);
    if kind == "research_fieldwork" {
        mind.leaning = Some(if noise.unit() < 0.5 {
            "pump"
        } else {
            "culture_bench"
        });
    }
    let mut ready = None;
    let mut orders = vec![];
    let mut resume = false;
    let mut missed = 0;
    loop {
        let h = host(w);
        let seat = w.resource::<SeatRes>();
        let x = w.resource::<Expedition>();
        if seat.end.is_some() {
            break;
        }
        let seen = Seen {
            obs: &seat.latest.as_ref().unwrap().obs,
            ep: &seat.hello.as_ref().unwrap().episode,
            record: &h.record,
            kind,
            roles,
            closures: &h.closures,
            surges: &x.surges,
            shore_snow: if kind == "far_shore" {
                basin::cut_off(
                    &h.game.observations()[h.selected as usize],
                    h.game.metadata(),
                    &h.closures,
                )
            } else {
                None
            },
            seeds: &x.patches.iter().map(|(&z, p)| (z, p.keep)).collect(),
            landing: h.landing,
            walks: &h.record.walks,
            pace,
        };
        let tick = seen.obs.tick;
        assert_eq!(tick, h.game.tick());
        assert!(tick <= x.duration);
        if !resume
            && matches!(
                kind,
                "send_home" | "conflicting_reports" | "night_shift" | "cut_road"
            )
            && tick >= x.duration / 2
        {
            let before = serde_json::to_value(seen.obs).unwrap();
            key(w, KeyCode::Escape);
            assert_eq!(*w.resource::<Screen>(), Screen::Paused);
            ex::menu::press_save(w);
            run_frame(w, Duration::ZERO);
            assert_eq!(*w.resource::<Screen>(), Screen::Title);
            assert!(ex::save::exists());
            let save = campaign::profile().unwrap().with_file_name("shift.json");
            fs::copy(&save, save.with_file_name("mid-shift.json")).unwrap();
            run_frame(w, Duration::ZERO);
            key(w, KeyCode::KeyL);
            assert_eq!(*w.resource::<Screen>(), Screen::Play);
            assert_eq!(host(w).game.tick(), tick);
            let after = serde_json::to_value(&w.resource::<SeatRes>().latest.as_ref().unwrap().obs)
                .unwrap();
            let changed: Vec<_> = before
                .as_object()
                .unwrap()
                .keys()
                .filter(|k| before[*k] != after[*k])
                .collect();
            eprintln!(
                "Paused, saved, resumed on tick {tick}. Observation fields changed: {changed:?}"
            );
            assert!(changed.is_empty());
            resume = true;
            continue;
        }
        mind.learn(&seen);
        let step = mind.plan(&seen, &style);
        if let Some(step) = step {
            let due = *ready.get_or_insert_with(|| {
                tick + (noise.between(style.react) * pace).round().max(1.) as u64
            });
            if tick >= due && !mind.holds(&seen, &step) {
                ready = None;
                let _ = noise.unit();
                let call = step.gesture.call();
                if issue(w, &step.gesture).is_ok() {
                    orders.push(json!([tick, call.tool, call.arguments]));
                    mind.commit(&step, tick);
                } else {
                    missed += 1;
                }
            }
        } else {
            ready = None;
        }
        run_frame(w, Duration::from_secs_f64(1. / pace + 0.000_000_001));
        assert_eq!(host(w).game.tick(), tick + 1);
    }
    eprintln!(
        "  {} commands, {} unavailable gestures",
        orders.len(),
        missed
    );
    orders
}

/// Pass `THAW_CAMPAIGN=calm` for a new player on Calm who takes the survey
/// chart. The default is Standard and the route chart. `XDG_DATA_HOME` must
/// name an empty folder, so a real profile is never touched.
#[test]
#[ignore = "plays the whole campaign"]
fn a_campaign_plays_through_with_saves_and_replays() {
    let profile = private_profile();
    let fresh = std::env::var("THAW_CAMPAIGN").is_ok_and(|v| v == "calm");
    assert!(!profile.exists() && !ex::save::exists());
    let mut app = App::new();
    let link = ex::install(&mut app);
    app.insert_resource(link)
        .insert_resource(SeatRes(SeatState::new(false)))
        .init_resource::<ButtonInput<KeyCode>>()
        .init_resource::<ButtonInput<MouseButton>>()
        .init_resource::<Time<Real>>()
        .init_resource::<crate::seat::controls::SeatDesk>()
        .init_resource::<crate::camera::CameraRig>()
        .init_resource::<crate::ui::screens::ResumePlaying>()
        .init_resource::<crate::audio::Seeds>();
    let w = app.world_mut();
    run_frame(w, Duration::ZERO);
    assert!(host(w).config.completed.is_empty());
    assert!(host(w).config.best.is_empty());
    assert_eq!(host(w).config.kind(), "first_supply");
    let level = if fresh {
        Difficulty::Calm
    } else {
        key(w, KeyCode::KeyP);
        Difficulty::Standard
    };
    assert_eq!(load(w).level(), level);
    assert_eq!(campaign::CHAPTERS.len(), 14);
    let survey = fresh;
    let chart = if survey {
        ex::story::Chart::Survey
    } else {
        ex::story::Chart::Route
    };
    let mut done = Vec::<String>::new();
    let mut bests = BTreeMap::new();
    for (idx, chapter) in campaign::CHAPTERS.iter().enumerate() {
        let id = chapter.id;
        assert_eq!(load(w).mission().id, id);
        assert_eq!(*w.resource::<Screen>(), Screen::Title);
        key(w, KeyCode::Enter);
        let h = host(w);
        assert!(h.playing && !h.journal.watching());
        assert_eq!(h.config.level(), level);
        assert_eq!(h.config.mission().id, id);
        assert_eq!(h.config.completed, done);
        let seed = 101;
        let draw = h.report_shift;
        eprintln!(
            "{} {} {level:?}, crew={}, expert seed={seed}",
            idx + 1,
            chapter.title,
            h.config.crew()
        );
        let orders = play_shift(w, seed);
        let end = w.resource::<SeatRes>().end.clone().unwrap();
        let h = host(w);
        let tick = h.game.tick();
        let completion = h.winning_time();
        let score = serde_json::to_value(h.game.outcome().unwrap()).unwrap();
        eprintln!(
            "  {} on tick {tick}, best {completion:?}, draw {draw:?}",
            end.outcome
        );
        let record = json!({"mission":id,"controller_seed":seed,"commands":orders,"report_shift":draw,"end":end,"score":score});
        fs::write(
            profile.with_file_name(format!("{}-{id}.json", idx + 1)),
            serde_json::to_string_pretty(&record).unwrap(),
        )
        .unwrap();
        assert_eq!(end.outcome, "win", "{:?}", end.score);
        assert!(!ex::save::exists());
        done.push(id.to_owned());
        let c = load(w);
        assert_eq!(c.completed, done);
        assert_eq!(c.best().map(|b| b.ticks), completion);
        if let Some(t) = completion {
            bests.insert(id, t);
        }
        assert_eq!(c.best.len(), bests.len());
        assert!(c.scene(id).is_some() && w.resource::<Cinema>().active());
        for _ in 0..2 {
            key(w, KeyCode::Enter);
        }
        if id == "far_shore" {
            key(
                w,
                if survey {
                    KeyCode::Digit2
                } else {
                    KeyCode::Digit1
                },
            );
            assert_eq!(load(w).chart(), Some(chart));
            for _ in 0..2 {
                key(w, KeyCode::Enter);
            }
        }
        key(w, KeyCode::Enter);
        assert!(!w.resource::<Cinema>().active());
        let before = fs::read(&profile).unwrap();
        key(w, KeyCode::KeyW);
        assert!(host(w).journal.watching());
        for _ in 0..=tick {
            if w.resource::<SeatRes>().end.is_some() {
                break;
            }
            run_frame(w, Duration::from_millis(250));
        }
        let replay = w.resource::<SeatRes>().end.as_ref().unwrap();
        assert_eq!(replay.outcome, end.outcome);
        assert_eq!(host(w).game.tick(), tick);
        assert_eq!(
            serde_json::to_value(host(w).game.outcome().unwrap()).unwrap(),
            score
        );
        assert_eq!(replay.score, end.score);
        assert_eq!(fs::read(&profile).unwrap(), before);
        assert!(!w.resource::<Cinema>().active());
        key(w, KeyCode::KeyN);
        assert_eq!(*w.resource::<Screen>(), Screen::Title);
        let next = load(w);
        assert_eq!(next.completed, done);
        assert!(!w.resource::<Expedition>().watching);
        eprintln!(
            "  Report, field log and replay checked. Next briefing: {}",
            next.mission().title
        );
    }
    let mut c = load(w);
    assert_eq!(
        c.kind(),
        if survey {
            "station_receipts"
        } else {
            "flood_recovery"
        }
    );
    assert_eq!(
        c.mission().id,
        campaign::CHALLENGES[usize::from(survey)][0].id
    );
    assert_eq!(c.chapter, 13);
    assert_eq!(c.night, 1);
    for (id, t) in &bests {
        assert!(c.select(id));
        assert_eq!(c.best().unwrap().ticks, *t);
    }
    eprintln!(
        "{} wins, {} saved times, all 14 replays matched. {chart:?} chart leads to {}",
        done.len(),
        bests.len(),
        load(w).mission().id
    );
}

#[test]
#[ignore = "reads and writes a private profile"]
fn challenge_boards_keep_the_campaign_position() {
    private_profile();
    let mut app = App::new();
    let link = ex::install(&mut app);
    app.insert_resource(link)
        .insert_resource(SeatRes(SeatState::new(false)))
        .init_resource::<ButtonInput<KeyCode>>()
        .init_resource::<ButtonInput<MouseButton>>()
        .init_resource::<Time<Real>>()
        .init_resource::<crate::seat::controls::SeatDesk>()
        .init_resource::<crate::camera::CameraRig>()
        .init_resource::<crate::ui::screens::ResumePlaying>()
        .init_resource::<crate::audio::Seeds>();
    let w = app.world_mut();
    run_frame(w, Duration::ZERO);
    use KeyCode::*;
    assert_eq!(host(w).config.kind(), "first_supply");
    for (pressed, expected) in [
        (ArrowLeft, "send_home"),
        (KeyX, "flood_recovery_714"),
        (KeyS, "flood_recovery_733"),
        (Digit2, "station_receipts_693"),
        (KeyS, "station_receipts_681"),
        (Digit3, "long_watch_412"),
        (KeyS, "long_watch_412"),
        (ArrowRight, "blight_527"),
        (KeyS, "blight_527"),
        (ArrowRight, "aftershock_919"),
        (ArrowRight, "cold_chain_806"),
        (ArrowRight, "seed_reserve_913"),
        (ArrowRight, "flood_recovery_714"),
        (ArrowLeft, "seed_reserve_913"),
        // The seed is still the one chosen above.
        (Digit2, "station_receipts_681"),
        (KeyS, "station_receipts_654"),
        (KeyS, "station_receipts_693"),
        (KeyX, "send_home"),
    ] {
        key(w, pressed);
        let c = Campaign::load();
        assert_eq!(c.mission().id, expected);
        assert_eq!(host(w).config.mission().id, expected);
        assert_eq!(c.chapter, 13);
        assert!(c.completed.is_empty());
        eprintln!("{pressed:?} selected {expected}, campaign position retained");
    }
}
