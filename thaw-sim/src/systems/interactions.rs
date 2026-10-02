//! Episode-authored, one-use player controls.

use bevy_ecs::prelude::*;

use crate::config::InteractionEffect;
use crate::ecs::components::*;
use crate::ecs::resources::{EpisodeConfigRes, EventLog, InteractionState, SimClock};
use crate::systems::simulation::distance;
use thaw_protocol::{ActionSummary, InteractionOffer};

pub fn route_is_open(
    route_id: u32,
    ordinary_open: bool,
    config: &crate::config::EpisodeConfig,
    state: Option<&InteractionState>,
) -> bool {
    ordinary_open
        && config
            .map
            .routes
            .iter()
            .find(|route| route.route_id == route_id)
            .is_none_or(|route| {
                !route.interaction_gate
                    || state.is_some_and(|state| state.released_route_gates.contains(&route_id))
            })
}

/// Build a seat-filtered list of controls that the scientist can currently
/// see. A visible control can still be unavailable because it is out of
/// range, used, unaffordable or targets a full resource node.
#[allow(clippy::too_many_arguments, clippy::type_complexity)]
pub fn offers_for_scientist(
    position: &thaw_protocol::Position2D,
    location: &AgentLocation,
    perception_range: f32,
    power_factor: f32,
    quarantined_blocks_work: bool,
    inventory: &Inventory,
    config: &crate::config::EpisodeConfig,
    state: Option<&InteractionState>,
    tech_state: Option<&crate::tech_tree::TechState>,
    nodes: &[(u32, String, f32, f32)],
) -> Vec<InteractionOffer> {
    let registry = crate::content_registry::builtin()
        .expect("validated content registry available while exporting offers");
    config
        .map
        .interactions
        .iter()
        .filter(|control| distance(position, &control.position) <= perception_range * power_factor)
        .map(|control| {
            let missing_research: Vec<_> = control
                .required_research
                .iter()
                .filter(|required| {
                    !tech_state.is_some_and(|state| state.unlocked.contains(*required))
                })
                .collect();
            let reason = if quarantined_blocks_work {
                Some("quarantined".to_string())
            } else if state.is_some_and(|state| state.used_controls.contains(&control.id)) {
                Some("already used".to_string())
            } else if !missing_research.is_empty() {
                Some(format!(
                    "requires research: {}",
                    missing_research
                        .iter()
                        .map(|id| id.as_str())
                        .collect::<Vec<_>>()
                        .join(", ")
                ))
            } else if let Some(item_id) = &control.cost_item {
                let item = registry.item_type_for_id(item_id);
                (!item.is_some_and(|item| {
                    inventory
                        .slots
                        .iter()
                        .flatten()
                        .any(|slot| slot.item_type == item && slot.quantity > 0)
                }))
                .then(|| format!("requires {item_id}"))
            } else {
                None
            };
            let reason = reason.or_else(|| match &control.effect {
                InteractionEffect::ReleaseRouteGate { route_id }
                    if state.is_some_and(|state| state.released_route_gates.contains(route_id)) =>
                {
                    Some("route gate is already open".to_string())
                }
                InteractionEffect::DepositResource {
                    resource_type,
                    amount,
                } => {
                    let matching: Vec<_> = nodes
                        .iter()
                        .filter(|(zone, kind, _, _)| {
                            *zone == control.zone_id && kind == resource_type
                        })
                        .collect();
                    if matching.len() != 1 {
                        Some("resource target is unavailable".to_string())
                    } else if matching[0].2 + amount > matching[0].3 {
                        Some("resource node is full".to_string())
                    } else {
                        None
                    }
                }
                _ => None,
            });
            let reason = reason.or_else(|| {
                if location.in_zone().map(|zone| zone.0) != Some(control.zone_id) {
                    Some("must be on the ground in this zone".to_string())
                } else if distance(position, &control.position) > control.interaction_range {
                    Some("out of interaction range".to_string())
                } else {
                    None
                }
            });
            InteractionOffer {
                interaction_id: control.id,
                name: control.name.clone(),
                description: control.description.clone(),
                zone_id: control.zone_id,
                position: control.position,
                interaction_range: control.interaction_range,
                cost_item: control.cost_item.clone(),
                available: reason.is_none(),
                unavailable_reason: reason,
            }
        })
        .collect()
}

/// Apply each tick's interaction requests in scientist-ID order. All
/// preconditions are checked again here, then the cost and effect commit as
/// one operation.
#[allow(clippy::too_many_arguments, clippy::type_complexity)]
pub fn apply_interactions(
    clock: Res<SimClock>,
    config: Res<EpisodeConfigRes>,
    mut state: ResMut<InteractionState>,
    tech_state: Option<Res<crate::tech_tree::TechState>>,
    mut event_log: ResMut<EventLog>,
    power_status: Res<crate::ecs::resources::PowerStatus>,
    mut agents: Query<
        (
            Entity,
            &AgentId,
            &Position,
            &AgentLocation,
            &PerceptionRange,
            &mut Inventory,
            &mut ActionBuffer,
            &mut ActionOutcome,
        ),
        With<AgentId>,
    >,
    mut nodes: Query<
        (&CurrentZone, &ResourceNodeType, &mut ResourceQuantity),
        With<ResourceNodeId>,
    >,
    routes: Query<&RouteId, With<RouteId>>,
) {
    let mut pending: Vec<(u32, Entity, u32)> = agents
        .iter()
        .filter_map(|(entity, id, _, _, _, _, action, _)| match action.0 {
            Action::Interact { interaction_id } => Some((id.0, entity, interaction_id)),
            _ => None,
        })
        .collect();
    pending.sort_by_key(|(agent_id, _, _)| *agent_id);

    let registry = crate::content_registry::builtin()
        .expect("validated content registry available while applying interactions");
    for (agent_id, entity, interaction_id) in pending {
        let Ok((_, _, position, location, perception, mut inventory, mut action, mut outcome)) =
            agents.get_mut(entity)
        else {
            continue;
        };
        let submitted = ActionSummary {
            action_type: "interact".to_string(),
            target: Some(u64::from(interaction_id)),
        };
        let control = config
            .0
            .map
            .interactions
            .iter()
            .find(|control| control.id == interaction_id);
        let mut item_slot = None;
        let failure = if let Some(control) = control {
            if state.used_controls.contains(&interaction_id) {
                Some("control has already been used")
            } else if control.required_research.iter().any(|required| {
                !tech_state
                    .as_deref()
                    .is_some_and(|state| state.unlocked.contains(required))
            }) {
                Some("required research has not been completed")
            } else if location.in_zone().map(|zone| zone.0) != Some(control.zone_id) {
                Some("control requires the scientist to be on the ground in its zone")
            } else if distance(&position.0, &control.position) > control.interaction_range {
                Some("control is outside interaction range")
            } else if distance(&position.0, &control.position)
                > perception.0 * power_status.perception_factor
            {
                Some("control is not visible")
            } else {
                if let Some(item_id) = &control.cost_item {
                    let item = registry.item_type_for_id(item_id);
                    item_slot = item.and_then(|item| {
                        inventory.slots.iter().position(|slot| {
                            slot.as_ref()
                                .is_some_and(|slot| slot.item_type == item && slot.quantity > 0)
                        })
                    });
                    if item_slot.is_none() {
                        Some("required cost item is missing")
                    } else {
                        validate_effect(control, &state, &routes, &nodes)
                    }
                } else {
                    validate_effect(control, &state, &routes, &nodes)
                }
            }
        } else {
            Some("unknown interaction id")
        };

        if let Some(reason) = failure {
            *action = ActionBuffer(Action::Noop);
            *outcome = ActionOutcome {
                action_submitted: submitted,
                action_executed: ActionSummary {
                    action_type: "noop".to_string(),
                    target: None,
                },
                result: ActionResult::FailedPrecondition,
                detail: Some(reason.to_string()),
                outcome_tick: clock.tick,
            };
            continue;
        }

        let control = control.expect("validated control exists");
        let effect_detail = match &control.effect {
            InteractionEffect::ReleaseRouteGate { route_id } => {
                state.released_route_gates.insert(*route_id);
                Ok(format!("route {route_id} gate released"))
            }
            InteractionEffect::DepositResource {
                resource_type,
                amount,
            } => {
                let target = nodes.iter_mut().find(|(zone, kind, quantity)| {
                    zone.0.0 == control.zone_id
                        && registry.resource_id(&kind.0) == Some(resource_type.as_str())
                        && quantity.current + amount <= quantity.max
                });
                if let Some((_, _, mut quantity)) = target {
                    quantity.current += amount;
                    Ok(format!(
                        "added {amount} {resource_type} to the resource node"
                    ))
                } else {
                    Err("resource target is unavailable or full")
                }
            }
            InteractionEffect::LuaTrigger => Ok("Lua rule trigger recorded".to_string()),
        };
        let effect_detail = match effect_detail {
            Ok(detail) => detail,
            Err(reason) => {
                *action = ActionBuffer(Action::Noop);
                *outcome = ActionOutcome {
                    action_submitted: submitted,
                    action_executed: ActionSummary {
                        action_type: "noop".to_string(),
                        target: None,
                    },
                    result: ActionResult::FailedPrecondition,
                    detail: Some(reason.to_string()),
                    outcome_tick: clock.tick,
                };
                continue;
            }
        };
        if let Some(slot) = item_slot
            && let Some(item) = inventory.slots[slot].as_mut()
        {
            item.quantity -= 1;
            if item.quantity == 0 {
                inventory.slots[slot] = None;
            }
        }
        state.used_controls.insert(interaction_id);
        *action = ActionBuffer(Action::Noop);
        *outcome = ActionOutcome {
            action_submitted: submitted.clone(),
            action_executed: submitted,
            result: ActionResult::Success,
            detail: Some(effect_detail.clone()),
            outcome_tick: clock.tick,
        };
        event_log.events.push(crate::ecs::resources::SimEvent {
            event_type: "interaction_used".to_string(),
            zone: Some(control.zone_id),
            detail: format!(
                "scientist {agent_id} used {}: {effect_detail}",
                control.name
            ),
            data: Some(serde_json::json!({
                "scientist": agent_id,
                "interaction_id": interaction_id,
                "effect": effect_detail,
            })),
        });
    }
}

fn validate_effect(
    control: &crate::config::InteractionConfig,
    state: &InteractionState,
    routes: &Query<&RouteId, With<RouteId>>,
    nodes: &Query<(&CurrentZone, &ResourceNodeType, &mut ResourceQuantity), With<ResourceNodeId>>,
) -> Option<&'static str> {
    match &control.effect {
        InteractionEffect::ReleaseRouteGate { route_id } => {
            if state.released_route_gates.contains(route_id) {
                Some("route gate is already open")
            } else if !routes.iter().any(|route| route.0 == *route_id) {
                Some("route gate target no longer exists")
            } else {
                None
            }
        }
        InteractionEffect::DepositResource {
            resource_type,
            amount,
        } => {
            let registry = crate::content_registry::builtin()
                .expect("validated content registry available while checking targets");
            let mut target = nodes.iter().filter(|(zone, kind, _)| {
                zone.0.0 == control.zone_id
                    && registry.resource_id(&kind.0) == Some(resource_type.as_str())
            });
            match (target.next(), target.next()) {
                (None, _) => Some("resource target no longer exists"),
                (Some(_), Some(_)) => Some("resource target is ambiguous"),
                (Some((_, _, quantity)), None) if quantity.current + amount > quantity.max => {
                    Some("resource node is full")
                }
                _ => None,
            }
        }
        InteractionEffect::LuaTrigger => None,
    }
}
