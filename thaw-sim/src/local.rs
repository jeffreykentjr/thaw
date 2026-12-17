//! In-process play with one action batch per tick and no network handshake.
//! Each observation is the same scientist view that the CLI sends on the wire.

use bevy_app::{App, FixedUpdate, Startup};
use bevy_ecs::prelude::Resource;
use bevy_ecs::schedule::SingleThreadedExecutor;
use thaw_protocol::{Action, EpisodeInfo, Observation};

use crate::content_registry::{ContentRegistry, bundled_registry, with_registry};
use crate::ecs::resources::SimClock;
use crate::engine::{add_sim_systems, insert_sim_resources};
use crate::net::protocol::scientist_registration_response_from_config;
use crate::scoring::{EpisodeOutcome, EpisodeScore};

#[derive(Resource, Default)]
pub(crate) struct LocalIo {
    pub actions: std::vec::IntoIter<(u32, Action)>,
    pub observations: Vec<(u32, Observation)>,
}

pub struct LocalGame {
    app: App,
    registry: &'static ContentRegistry,
    metadata: EpisodeInfo,
    observations: Vec<Observation>,
}

impl LocalGame {
    /// Load a bundled mission and run tick one without actions. The optional
    /// registry is the exact text of either bundled content registry.
    pub fn new(config_toml: &str, registry_toml: Option<&str>) -> Result<Self, String> {
        let registry = bundled_registry(registry_toml)?;
        let mut game = with_registry(registry, || -> Result<Self, String> {
            let raw = toml::from_str(config_toml).map_err(|err| err.to_string())?;
            let mut config = crate::config::loader::resolve_episode_config(raw)?;
            if registry_toml.is_some() {
                registry.apply_building_durations(&mut config);
            }
            let metadata = scientist_registration_response_from_config(&config).episode;
            let mut app = App::new();
            insert_sim_resources(&mut app, config, false, false);
            app.init_resource::<LocalIo>();
            add_sim_systems(&mut app);
            // The viewer can enable Bevy's multithreaded executor by feature
            // unification. Keep all registry reads on this game's thread.
            app.edit_schedule(Startup, |schedule| {
                schedule.set_executor(SingleThreadedExecutor::new());
            });
            app.edit_schedule(FixedUpdate, |schedule| {
                schedule.set_executor(SingleThreadedExecutor::new());
            });
            app.world_mut().run_schedule(Startup);
            Ok(Self {
                app,
                registry,
                metadata,
                observations: Vec::new(),
            })
        })?;
        game.step(Vec::new())?;
        Ok(game)
    }

    /// Run exactly one tick. Omitted seats continue their current work.
    /// The simulator processes actions in submission order. Gameplay refusals
    /// appear in the next observation, just as they do over the network.
    pub fn step(&mut self, actions: Vec<(u32, Action)>) -> Result<(), String> {
        if self.outcome().is_some() {
            return Err("the episode has already ended".into());
        }
        let count = self.metadata.agent_count;
        if let Some((id, _)) = actions.iter().find(|(id, _)| *id >= count) {
            return Err(format!("unknown scientist {id}"));
        }
        let world = self.app.world_mut();
        world.resource_mut::<LocalIo>().actions = actions.into_iter();
        with_registry(self.registry, || world.run_schedule(FixedUpdate));
        let mut io = world.resource_mut::<LocalIo>();
        io.observations.sort_unstable_by_key(|(id, _)| *id);
        if io.observations.len() != count as usize
            || io
                .observations
                .iter()
                .enumerate()
                .any(|(i, (id, _))| i != *id as usize)
        {
            return Err("missing or duplicate scientist observation".into());
        }
        self.observations.clear();
        self.observations
            .extend(io.observations.drain(..).map(|(_, obs)| obs));
        Ok(())
    }

    /// Indexed by scientist ID. Give each controller only its own observation.
    pub fn observations(&self) -> &[Observation] {
        &self.observations
    }

    pub fn metadata(&self) -> &EpisodeInfo {
        &self.metadata
    }

    pub fn tick(&self) -> u64 {
        self.app.world().resource::<SimClock>().tick
    }

    pub fn outcome(&self) -> Option<&EpisodeScore> {
        self.app
            .world()
            .get_resource::<EpisodeOutcome>()
            .map(|result| &result.score)
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    const SUPPLY: &str = include_str!("../../episodes/play/first_supply.toml");
    const RECONNECT: &str = include_str!("../../episodes/play/reconnect_expedition.toml");
    const MATERIALS: &str = include_str!("../content/registry_custom_materials.toml");
    const ICE_GATE: &str = include_str!("../../episodes/operate_ice_gate_dev.toml");

    #[test]
    fn local_batches_are_atomic_and_omitted_scientists_keep_moving() {
        let mut game = LocalGame::new(SUPPLY, None).unwrap();
        assert_eq!(game.tick(), 1);
        assert_eq!(game.observations().len(), 4);
        let target = game.metadata().zones[1].position;
        let movement = Action::Move { target };
        assert!(
            game.step(vec![(0, movement.clone()), (4, Action::Noop)])
                .is_err()
        );
        assert_eq!(game.tick(), 1);
        game.step(vec![(2, movement)]).unwrap();
        let position =
            |g: &LocalGame, id: usize| g.observations()[id].self_state.as_ref().unwrap().position.x;
        let x = position(&game, 2);
        game.step(vec![]).unwrap();
        assert_ne!(position(&game, 2), x);
        assert_eq!(position(&game, 0), game.metadata().outpost.position.x);
        assert!(game.observations().iter().all(|obs| obs.tick == 3));
    }

    #[test]
    fn interleaved_games_keep_their_own_recipes() {
        let mut standard = LocalGame::new(SUPPLY, None).unwrap();
        let mut custom = LocalGame::new(RECONNECT, Some(MATERIALS)).unwrap();
        let relay_item = |g: &LocalGame| {
            g.observations()[0]
                .available_actions
                .can_build
                .as_ref()
                .unwrap()
                .buildable
                .iter()
                .find(|b| b.structure_type == "CommRelay")
                .unwrap()
                .material_item
                .clone()
        };
        for _ in 0..2 {
            assert_eq!(relay_item(&standard), "building_material");
            assert_eq!(relay_item(&custom), "ceramic");
            custom.step(vec![]).unwrap();
            standard.step(vec![]).unwrap();
        }
        assert!(LocalGame::new(RECONNECT, None).is_err());
    }

    #[test]
    fn ice_gate_control_opens_its_route_in_local_play() {
        let mut game = LocalGame::new(ICE_GATE, None).unwrap();
        let offers = &game.observations()[0].available_actions.can_interact;
        assert_eq!(offers.len(), 1);
        assert!(!game.observations()[0].visible_routes[0].traversable);
        let interaction_id = offers[0].interaction_id;
        game.step(vec![(0, Action::Interact { interaction_id })])
            .unwrap();
        assert!(game.observations()[0].visible_routes[0].traversable);

        // The removed Lua trigger is now an unknown control effect.
        let stale = ICE_GATE.replace(
            "type = \"release_route_gate\"\nroute_id = 0",
            "type = \"lua_trigger\"",
        );
        assert_ne!(stale, ICE_GATE);
        assert!(LocalGame::new(&stale, None).is_err());
    }

    #[test]
    fn terminal_score_is_final_and_restart_is_fresh() {
        let config = SUPPLY.replace("max_ticks = 2400", "max_ticks = 2");
        let mut game = LocalGame::new(&config, None).unwrap();
        assert!(game.outcome().is_none());
        game.step(vec![]).unwrap();
        assert_eq!(game.outcome().unwrap().survival_ticks, 2);
        assert!(game.step(vec![]).is_err());
        assert_eq!(game.tick(), 2);
        let again = LocalGame::new(&config, None).unwrap();
        assert_eq!(again.tick(), 1);
        assert!(again.outcome().is_none());
    }
}
