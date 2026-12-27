//! Player-facing words: the mission clock, crew names, and quantity and
//! quality words in place of ticks, seat indices, node ids and decimals.
//! Pure functions, so the seat's and the spectator's HUDs say the same
//! thing and the tests pin it. Research detail (raw ticks, ids, latencies)
//! stays behind the analysis layers.

/// The sim's tick rate when a source does not say (every episode config
/// runs at 60).
pub const DEFAULT_TICK_RATE: f32 = 60.0;

/// Whole seconds of mission time at `tick`.
pub fn seconds(tick: f64, tick_rate: f32) -> u64 {
    let rate = if tick_rate > 0.0 {
        tick_rate as f64
    } else {
        DEFAULT_TICK_RATE as f64
    };
    (tick.max(0.0) / rate).floor() as u64
}

/// "4:05", or "1:02:09" past an hour.
pub fn clock(total_seconds: u64) -> String {
    let h = total_seconds / 3600;
    let m = (total_seconds % 3600) / 60;
    let s = total_seconds % 60;
    if h > 0 {
        format!("{h}:{m:02}:{s:02}")
    } else {
        format!("{m}:{s:02}")
    }
}

/// The mission clock at `tick`: "4:05".
pub fn mission_clock(tick: f64, tick_rate: f32) -> String {
    clock(seconds(tick, tick_rate))
}

/// Time left before the mission ends, when it has a length: "0:55 left".
pub fn time_left(tick: f64, max_ticks: Option<u64>, tick_rate: f32) -> Option<String> {
    let max = max_ticks?;
    let left = seconds(max as f64, tick_rate).saturating_sub(seconds(tick, tick_rate));
    Some(format!("{} left", clock(left)))
}

/// A span of ticks as time: "12 s", "3 min", "1 min 20 s".
pub fn span(ticks: u64, tick_rate: f32) -> String {
    let s = seconds(ticks as f64, tick_rate);
    if s < 1 {
        "a moment".into()
    } else if s < 60 {
        format!("{s} s")
    } else if s.is_multiple_of(60) {
        format!("{} min", s / 60)
    } else {
        format!("{} min {} s", s / 60, s % 60)
    }
}

/// A length of time for a forecast, rounded down so nobody arrives late: to
/// ten seconds between one minute and five, and to the minute beyond.
pub fn span_about(ticks: u64, tick_rate: f32) -> String {
    match seconds(ticks as f64, tick_rate) {
        s if s < 60 => span(ticks, tick_rate),
        s if s < 300 && s % 60 >= 10 => format!("{} min {} s", s / 60, s % 60 / 10 * 10),
        s => format!("{} min", s / 60),
    }
}

/// How long ago something was seen: "just now", "28 s ago".
pub fn ago(now: u64, then: u64, tick_rate: f32) -> String {
    let d = now.saturating_sub(then);
    if seconds(d as f64, tick_rate) < 2 {
        "just now".into()
    } else {
        format!("{} ago", span(d, tick_rate))
    }
}

/// A scientist's role, by agent index; the models and portraits use the
/// same cycle (`art/iso_world.rs`).
pub fn role(agent: usize) -> &'static str {
    match agent % 4 {
        0 => "Surveyor",
        1 => "Engineer",
        2 => "Biologist",
        _ => "Cartographer",
    }
}

/// A role name that stays unique on teams larger than four: "Surveyor",
/// then "Surveyor 2" for agent 4.
pub fn role_name(agent: usize) -> String {
    let n = agent / 4;
    if n == 0 {
        role(agent).to_string()
    } else {
        format!("{} {}", role(agent), n + 1)
    }
}

/// A mission name belongs to a person, not to the suit role they wear.
/// Additional scientists keep a neutral identifier until given a story name.
pub fn scientist_name(agent: usize) -> String {
    const NAMES: [&str; 8] = [
        "Fourier", "Kepler", "Margulis", "Wegener", "Curie", "Dewar", "Pasteur", "Turing",
    ];
    NAMES
        .get(agent)
        .map_or_else(|| format!("Scientist {agent}"), |name| (*name).to_string())
}

/// Keep legacy generic station labels legible in older recordings while
/// respecting a creator's specifically named outpost.
pub fn zone_name(name: Option<&str>, id: u32, outpost: u32) -> String {
    if id == outpost {
        match name.map(str::trim) {
            None | Some("" | "Outpost" | "Kappa Station") => "Station Nansen".into(),
            Some(name) => name.into(),
        }
    } else {
        match name.map(str::trim) {
            None | Some("") => format!("Zone {id}"),
            Some(name) => name.into(),
        }
    }
}

/// A resource type as a player reads it.
pub fn resource(kind: &str) -> String {
    match kind {
        "geothermal_ore" | "ore" => "geothermal ore".into(),
        "cryo_crystal" | "crystal" => "cryo crystal".into(),
        "xenoflora_sample" | "xenoflora" | "flora" => "xenoflora".into(),
        other => other.replace('_', " "),
    }
}

/// An estimated amount as a word: how much is there to take.
pub fn amount(quantity: f32) -> &'static str {
    if quantity <= 0.0 {
        "spent"
    } else if quantity < 3.0 {
        "sparse"
    } else if quantity < 8.0 {
        "fair"
    } else {
        "rich"
    }
}

/// An estimated quality (0 to 1) as a word.
pub fn quality(q: f32) -> &'static str {
    if q < 0.35 {
        "poor"
    } else if q < 0.7 {
        "decent"
    } else {
        "fine"
    }
}

/// A node as the seat knows it: "rich cryo crystal", "fine sparse
/// xenoflora", "geothermal ore" without estimates.
pub fn node(kind: &str, quantity: Option<f32>, q: Option<f32>) -> String {
    let mut words = Vec::new();
    if let Some(q) = q.filter(|q| *q >= 0.7) {
        words.push(quality(q));
    }
    if let Some(n) = quantity {
        words.push(amount(n));
    }
    let what = resource(kind);
    if words.is_empty() {
        what
    } else {
        format!("{} {what}", words.join(" "))
    }
}

/// A percent for a reserve: "25%".
pub fn percent(fraction: f32) -> String {
    format!("{:.0}%", (fraction.clamp(0.0, 1.0) * 100.0).round())
}

/// A reserve lane's name.
pub fn lane(lane: &str) -> &'static str {
    match lane {
        "thermal" => "Thermal",
        "power" => "Power",
        "biofilter" => "Filter",
        _ => "Reserve",
    }
}

/// A standing order as the player reads it. The order keeps the name saves and
/// the crew's rules know.
pub fn order(description: &str) -> String {
    description.replacen("Supply filtration", "Supply filters", 1)
}

/// A reserve as the station panel names it. `lane` names the machinery.
pub fn reserve(lane: &str) -> &'static str {
    match lane {
        "thermal" => "Heat",
        "biofilter" => "Filter",
        other => self::lane(other),
    }
}

/// A command's verb as a player reads it, from its tool name.
pub fn verb(tool: &str) -> &'static str {
    match tool {
        "move_to" | "move" => "Move",
        "gather" => "Gather",
        "process" => "Process",
        "deposit" => "Deposit",
        "repel" => "Repel",
        "wait_for" | "advance_ticks" | "wait" | "noop" => "Wait",
        "send_message" | "message" => "Message",
        "quarantine" => "Quarantine",
        _ => "Act",
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn the_filter_supply_has_one_name_everywhere() {
        use crate::seat::state::resource_words;
        assert_eq!(resource_words("FilterCompound"), "filter");
        assert_eq!(resource_words("filter_compound"), "filter");
        assert_eq!(resource_words("biofilter"), "filter");
        assert_eq!(resource_words("FuelRod"), "fuel rod");
        assert_eq!(
            (lane("biofilter"), reserve("biofilter")),
            ("Filter", "Filter")
        );
        for (kept, shown) in [
            ("Supply filtration", "Supply filters"),
            (
                "Supply filtration until stopped",
                "Supply filters until stopped",
            ),
            (
                "Supply filtration, 2 loads a trip",
                "Supply filters, 2 loads a trip",
            ),
            ("Supply heat", "Supply heat"),
        ] {
            assert_eq!(order(kept), shown);
        }
    }

    #[test]
    fn the_clock_reads_minutes_and_seconds() {
        assert_eq!(mission_clock(0.0, 60.0), "0:00");
        assert_eq!(mission_clock(3273.0, 60.0), "0:54");
        assert_eq!(mission_clock(18000.0, 60.0), "5:00");
        assert_eq!(mission_clock(60.0 * 3725.0, 60.0), "1:02:05");
        assert_eq!(mission_clock(600.0, 0.0), "0:10");
        assert_eq!(
            time_left(3273.0, Some(18000), 60.0).as_deref(),
            Some("4:06 left")
        );
        assert_eq!(time_left(10.0, None, 60.0), None);
    }

    #[test]
    fn spans_and_ages_are_in_time_not_ticks() {
        assert_eq!(span(16, 60.0), "a moment");
        assert_eq!(span(720, 60.0), "12 s");
        assert_eq!(span(3600, 60.0), "1 min");
        assert_eq!(span(4800, 60.0), "1 min 20 s");
        let about = |seconds: u64| span_about(seconds * 60, 60.0);
        assert_eq!([about(59), about(65)], ["59 s", "1 min"]);
        assert_eq!([about(119), about(299)], ["1 min 50 s", "4 min 50 s"]);
        assert_eq!(about(359), "5 min");
        assert_eq!(ago(3273, 2989, 60.0), "4 s ago");
        assert_eq!(ago(100, 99, 60.0), "just now");
    }

    #[test]
    fn roles_replace_seat_numbers() {
        assert_eq!(role_name(0), "Surveyor");
        assert_eq!(role_name(1), "Engineer");
        assert_eq!(role_name(2), "Biologist");
        assert_eq!(role_name(3), "Cartographer");
        assert_eq!(role_name(4), "Surveyor 2");
    }

    #[test]
    fn expedition_names_are_distinct_from_suit_roles() {
        let names: Vec<_> = (0..8).map(scientist_name).collect();
        assert_eq!(
            names,
            [
                "Fourier", "Kepler", "Margulis", "Wegener", "Curie", "Dewar", "Pasteur", "Turing"
            ]
        );
        assert_eq!(scientist_name(0), "Fourier");
        assert_eq!(scientist_name(3), "Wegener");
        assert_eq!(scientist_name(7), "Turing");
        assert_eq!(scientist_name(8), "Scientist 8");
        assert_eq!(role_name(3), "Cartographer");
        assert_eq!(role_name(4), "Surveyor 2");
        assert_eq!(zone_name(None, 0, 0), "Station Nansen");
        assert_eq!(zone_name(Some("Kappa Station"), 0, 0), "Station Nansen");
        assert_eq!(zone_name(Some("North Camp"), 0, 0), "North Camp");
        assert_eq!(zone_name(Some("Kappa Station"), 1, 0), "Kappa Station");
    }

    #[test]
    fn nodes_read_as_words() {
        assert_eq!(
            node("cryo_crystal", Some(9.0), Some(0.8)),
            "fine rich cryo crystal"
        );
        assert_eq!(
            node("xenoflora_sample", Some(2.0), Some(0.5)),
            "sparse xenoflora"
        );
        assert_eq!(node("geothermal_ore", None, None), "geothermal ore");
        assert_eq!(percent(0.254), "25%");
        assert_eq!(verb("advance_ticks"), "Wait");
    }
}
