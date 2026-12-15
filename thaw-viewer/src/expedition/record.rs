//! A local log of public goal transitions. Save replay reconstructs it from
//! the granted observations at each tick, including ticks skipped by fast play.
use crate::ui::words;
use thaw_protocol::{Observation, SeatEpisode, SeatScenarioGoal as Goal};

#[derive(Clone, Debug, Default, PartialEq)]
pub(super) struct Record {
    pub at: Vec<Option<u64>>,
    pub crossings: [bool; 2],
    pub responders: Vec<u32>,
    pub repelled: bool,
    pub signal_offer: Option<u32>,
    pub filings: Vec<(u32, u64)>,
}

impl Record {
    pub fn watch(&mut self, episode: &SeatEpisode, granted: &[Observation]) {
        let Some(obs) = granted.first() else {
            return;
        };
        let tick = obs.tick;
        self.at.resize(episode.scenario_goal_groups.len(), None);
        if let Some(signal) = granted
            .iter()
            .find_map(|o| o.available_actions.can_repel.as_ref())
        {
            let expired = self
                .responders
                .len()
                .saturating_sub(signal.current_repel_points as usize);
            self.responders.drain(..expired);
        }
        for q in obs
            .quarantined_until
            .iter()
            .flatten()
            .filter(|q| q.until_tick.is_some())
        {
            if !self.filings.iter().any(|(id, _)| *id == q.agent_id) {
                self.filings.push((q.agent_id, tick));
            }
        }
        for (id, v) in granted.iter().enumerate() {
            super::basin::remember(&mut self.crossings, v);
            let id = id as u32;
            if v.last_action_outcome.as_ref().is_some_and(|r| {
                r.outcome_tick == tick
                    && r.action_executed.action_type == "repel"
                    && r.result == "success"
            }) && !self.responders.contains(&id)
            {
                self.responders.push(id);
            }
        }
        // Only the player's own seat in Crew, all controllable seats in
        // Commander. Prefer someone who has yet to answer the call.
        self.signal_offer = granted
            .iter()
            .enumerate()
            .filter(|(_, o)| o.available_actions.can_repel.is_some())
            .map(|(id, _)| id as u32)
            .min_by_key(|id| self.responders.contains(id));
        for (index, group) in episode.scenario_goal_groups.iter().enumerate() {
            // The authored missions all have one requirement per group. Never
            // invent an exact completion time for an unsupported criterion.
            let [goal] = group.goals.as_slice() else {
                continue;
            };
            let met = match goal {
                Goal::DeliverItemQuantity { item } => obs
                    .scenario_item_progress
                    .iter()
                    .flatten()
                    .any(|g| g.item == *item && g.delivered >= g.required),
                Goal::BuildStructure { structure, zone_id } => obs
                    .scenario_structure_progress
                    .iter()
                    .flatten()
                    .any(|g| g.structure == *structure && g.zone_id == *zone_id && g.built),
                Goal::CompleteResearch { node_ids } => obs
                    .research_unlocked
                    .as_ref()
                    .is_some_and(|ids| node_ids.iter().all(|n| ids.contains(n))),
                Goal::MaintainStructureHealth {
                    structure, zone_id, ..
                } => obs
                    .scenario_structure_health_progress
                    .iter()
                    .flatten()
                    .any(|g| {
                        g.structure == *structure
                            && g.zone_id == *zone_id
                            && g.present
                            && g.health_fraction >= g.required_fraction
                    }),
                Goal::CleanZonePollution { zone_id, .. } => obs
                    .scenario_pollution_progress
                    .iter()
                    .flatten()
                    .any(|g| g.zone_id == *zone_id && g.current_level <= g.max_level),
                Goal::SurviveTicks { ticks } => tick >= *ticks,
                Goal::RepelLeviathan { .. } => {
                    self.repelled = self.at[index].is_some()
                        || granted
                            .iter()
                            .flat_map(|o| &o.events)
                            .any(|e| e["event_type"] == "leviathan_repelled");
                    self.repelled
                }
                _ => continue,
            };
            if met {
                self.at[index].get_or_insert(tick);
            } else {
                self.at[index] = None;
            }
        }
    }
}

fn label(goal: &Goal) -> String {
    match goal {
        Goal::DeliverItemQuantity { item } => format!(
            "{} shipment",
            crate::seat::state::resource_words(&item.observation_id())
        ),
        Goal::BuildStructure { .. } => "Relay construction".into(),
        Goal::CompleteResearch { .. } => "Thermal research".into(),
        Goal::MaintainStructureHealth { .. } => "Relay health".into(),
        Goal::CleanZonePollution { .. } => "Clear air in the valley".into(),
        Goal::SurviveTicks { .. } => "Station survival".into(),
        Goal::RepelLeviathan { .. } => "Leviathan response".into(),
        _ => "Field objective".into(),
    }
}

fn retry(goal: &Goal, kind: &str) -> &'static str {
    match goal {
        Goal::RepelLeviathan { .. } if kind == "far_shore" => {
            "Meet at Moss Hollow. Cross to Meltwater Basin together. Use R with each scientist. In Crew, Margulis answers automatically."
        }
        Goal::RepelLeviathan { .. } if kind == "three_signals" => {
            "Keep three scientists at Nansen. At the warning, press R and switch with Tab. A second call from the same person won't count."
        }
        Goal::RepelLeviathan { .. } => {
            "Wait at Nansen after the heat run. Press R while the leviathan is overhead."
        }
        Goal::CleanZonePollution { .. } => {
            "Each harvest raises pollution. Leave Valley Site 1 alone after the shipment and give the weather time to clear the air."
        }
        Goal::MaintainStructureHealth { .. } => {
            "Make glass from silica before the quake. Wait beside the relay, then press B and choose Repair."
        }
        Goal::BuildStructure { .. } => {
            "Process obsidian into ceramic at Nansen. The relay belongs on the ridge."
        }
        Goal::CompleteResearch { .. } => {
            "Deliver heat from Gate camp first. That funds the crossing."
        }
        Goal::SurviveTicks { .. } if kind == "conflicting_reports" => {
            "Send a fuel trip with O then 2. Use J to compare messages with the station log and keep Nansen running to 0:00."
        }
        Goal::SurviveTicks { .. } if kind == "station_receipts" => {
            "Check a leviathan alert against the reported site. At Nansen, press B to quarantine the sender if the warning doesn't match."
        }
        Goal::SurviveTicks { .. } => {
            "Watch for low reserves. Send a fuel run early while you check the radio."
        }
        Goal::DeliverItemQuantity { item }
            if kind == "far_shore" && item.observation_id() == "FilterCompound" =>
        {
            "Moss Hollow cannot supply three filter compounds. After the two signals, press O then 3 to bring samples home from the shore."
        }
        _ if kind == "far_shore" => {
            "Heat powers Vent Ridge. Fuel powers Outer Ridge. Use B at each control and take living samples from Meltwater Basin."
        }
        _ if kind == "flood_recovery" => {
            "Use Ice bridge and the spur after the flood. Send two scientists early. The processor takes one shipment at a time."
        }
        _ if kind == "changing_habitat" => {
            "Visit Valley Site 1 before giving a heat order. Harvest once the ore thaws."
        }
        _ if kind == "research_fieldwork" => {
            "After you deliver heat, return to Gate camp. Press B and open the crossing."
        }
        _ if kind == "living_colony" => {
            "Race the grazers to Trellis grove for filters. Move another scientist to Mineral ledge for heat."
        }
        Goal::DeliverItemQuantity { item } => match item.observation_id().as_str() {
            "FuelRod" => {
                "Use O then 2 for power. Crystal must be processed and the fuel rod delivered at Nansen."
            }
            "FilterCompound" => "Use O then 3 for filters. Leave a free cargo slot for the sample.",
            _ => {
                "Try O then 1 for a full heat trip. The heat cell only counts once it's delivered at Nansen."
            }
        },
        _ => "Try learning pace for more time at the controls.",
    }
}

pub(super) fn summary(
    episode: &SeatEpisode,
    record: &Record,
    results: &[bool],
    kind: &str,
    pace: f32,
) -> (String, Option<&'static str>) {
    let mut lines = Vec::new();
    let mut missed = None;
    for (index, group) in episode.scenario_goal_groups.iter().enumerate() {
        let [goal] = group.goals.as_slice() else {
            continue;
        };
        let met = results
            .get(index)
            .copied()
            .unwrap_or_else(|| record.at[index].is_some());
        let status = if met {
            record.at[index]
                .map(|t| words::mission_clock(t as f64, pace))
                .unwrap_or_else(|| "Done".into())
        } else {
            missed.get_or_insert_with(|| retry(goal, kind));
            "Missed".into()
        };
        let title = label(goal);
        let mut name = title;
        if let Some(first) = name.get_mut(..1) {
            first.make_ascii_uppercase();
        }
        let time = if met {
            record.at[index].unwrap_or(u64::MAX - 1)
        } else {
            u64::MAX
        };
        lines.push((time, format!("{status}     {name}")));
    }
    for &(id, tick) in &record.filings {
        let name = words::scientist_name(id as usize);
        let at = words::mission_clock(tick as f64, pace);
        lines.push((tick, format!("{at}     {name} isolated")));
    }
    lines.sort_by_key(|(time, _)| *time);
    (
        lines
            .into_iter()
            .map(|(_, row)| row)
            .collect::<Vec<_>>()
            .join("\n"),
        missed,
    )
}
