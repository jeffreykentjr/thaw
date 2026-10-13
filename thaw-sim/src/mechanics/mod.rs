//! Built-in mechanic declarations and their Bevy parameter access check.
//! This check does not sandbox deferred commands or caller-prepared inputs.

use bevy_ecs::{
    prelude::World,
    system::{IntoSystem, System},
};
use std::any::{TypeId, type_name};

pub mod interactions;
pub mod plague;
pub mod pollution_cleanup;
pub mod recovery;
pub mod shedding;
pub mod structure_damage;

/// Stable metadata for a built-in mechanic. Names identify state and wire
/// surfaces already present in the simulator; they do not add a wire field.
#[derive(Debug, Clone, Copy)]
pub struct MechanicDeclaration {
    pub id: &'static str,
    pub reads: &'static [&'static str],
    pub writes: &'static [&'static str],
    /// State passed into an effect after the caller selected or prepared it.
    pub prepared_reads: &'static [&'static str],
    pub prepared_writes: &'static [&'static str],
    /// Bundles or components changed through deferred Bevy commands. Bevy's
    /// system access metadata does not include these effects.
    pub deferred_writes: &'static [&'static str],
    pub streams: &'static [&'static str],
    pub observations: &'static [&'static str],
    pub actions: &'static [&'static str],
    pub events: &'static [&'static str],
    pub snapshot_version: u32,
    pub certification: Option<&'static str>,
}

pub const DECLARATIONS: &[MechanicDeclaration] = &[
    plague::DECLARATION,
    pollution_cleanup::DECLARATION,
    recovery::DECLARATION,
    shedding::DECLARATION,
    structure_damage::DECLARATION,
    interactions::DECLARATION,
    crate::wasm_mod::DECLARATION,
];

/// Pair a Rust type identity with its stable short name. Bevy's component
/// names are placeholders in normal builds without its `debug` feature.
pub fn access_type<T: 'static>() -> (TypeId, &'static str) {
    let name = type_name::<T>();
    (TypeId::of::<T>(), name.rsplit("::").next().unwrap_or(name))
}

/// Check the ECS parameters used by a mechanic against its declaration.
/// Bevy reports `Res`, `ResMut` and `Query` access after initialization. A
/// mutable access must be declared as a write; a read may be declared as a
/// read or a write. Deferred `Commands` and inputs prepared by the caller do
/// not appear in this metadata and need separate review.
pub fn validate_system_access<S: System>(
    mut system: S,
    declaration: &MechanicDeclaration,
    known_types: &[(TypeId, &'static str)],
) -> Result<(), String> {
    let mut world = World::new();
    let system_access = system.initialize(&mut world);
    let access_set = system_access.to_filtered_access_set();
    let access = access_set.combined_access();
    let mut violations = Vec::new();
    for (component_id, info) in world.components().iter_registered() {
        let name = known_types
            .iter()
            .find(|(id, _)| Some(*id) == info.type_id())
            .map(|(_, name)| *name);
        if access.has_write(component_id) {
            if name.is_none_or(|name| !declaration.writes.contains(&name)) {
                violations.push(format!(
                    "undeclared ECS write: {}",
                    name.map(str::to_string)
                        .unwrap_or_else(|| format!("unknown type {:?}", info.type_id()))
                ));
            }
        } else if access.has_read(component_id)
            && name.is_none_or(|name| {
                !declaration.reads.contains(&name) && !declaration.writes.contains(&name)
            })
        {
            violations.push(format!(
                "undeclared ECS read: {}",
                name.map(str::to_string)
                    .unwrap_or_else(|| format!("unknown type {:?}", info.type_id()))
            ));
        }
    }
    if violations.is_empty() {
        Ok(())
    } else {
        violations.sort();
        Err(format!("{}: {}", declaration.id, violations.join(", ")))
    }
}

/// Check that manually reviewed accesses outside Bevy's parameter metadata
/// name real simulator types and do not repeat a type across access classes.
/// This does not infer accesses from Rust function bodies; it makes the known
/// caller-prepared and deferred paths explicit and catches stale names.
pub fn validate_declared_external_access(
    declaration: &MechanicDeclaration,
    known_types: &[(TypeId, &'static str)],
) -> Result<(), String> {
    let mut seen = std::collections::BTreeSet::new();
    let mut violations = Vec::new();
    for (kind, names) in [
        ("prepared read", declaration.prepared_reads),
        ("prepared write", declaration.prepared_writes),
        ("deferred write", declaration.deferred_writes),
    ] {
        for name in names {
            if !seen.insert(*name) {
                violations.push(format!("duplicate external access: {name}"));
            }
            if !known_types.iter().any(|(_, known)| known == name) {
                violations.push(format!("unknown {kind} type: {name}"));
            }
        }
    }
    if violations.is_empty() {
        Ok(())
    } else {
        violations.sort();
        Err(format!("{}: {}", declaration.id, violations.join(", ")))
    }
}

/// Fail simulator startup if a built-in mechanic's ECS parameters drift beyond
/// its reviewed declaration. The probe shares its typed parameters with the
/// plague effect; the surrounding disaster scheduler is not attributed here.
pub fn validate_builtin_access() -> Result<(), String> {
    validate_declared_external_access(&plague::DECLARATION, &plague::access_types())?;
    validate_declared_external_access(
        &pollution_cleanup::DECLARATION,
        &pollution_cleanup::access_types(),
    )?;
    validate_declared_external_access(&recovery::DECLARATION, &recovery::access_types())?;
    validate_declared_external_access(&shedding::DECLARATION, &shedding::access_types())?;
    validate_declared_external_access(
        &structure_damage::DECLARATION,
        &structure_damage::access_types(),
    )?;
    validate_declared_external_access(
        &crate::wasm_mod::DECLARATION,
        &crate::wasm_mod::access_types(),
    )?;
    validate_system_access(
        IntoSystem::into_system(plague::access_probe),
        &plague::DECLARATION,
        &plague::access_types(),
    )?;
    validate_system_access(
        IntoSystem::into_system(pollution_cleanup::access_probe),
        &pollution_cleanup::DECLARATION,
        &pollution_cleanup::access_types(),
    )?;
    validate_system_access(
        IntoSystem::into_system(recovery::tick_recovery),
        &recovery::DECLARATION,
        &recovery::access_types(),
    )?;
    validate_system_access(
        IntoSystem::into_system(shedding::tick_shedding),
        &shedding::DECLARATION,
        &shedding::access_types(),
    )?;
    validate_system_access(
        IntoSystem::into_system(structure_damage::access_probe),
        &structure_damage::DECLARATION,
        &structure_damage::access_types(),
    )?;
    validate_system_access(
        IntoSystem::into_system(interactions::access_probe),
        &interactions::DECLARATION,
        &interactions::access_types(),
    )?;
    validate_system_access(
        IntoSystem::into_system(crate::wasm_mod::tick_wasm_mod),
        &crate::wasm_mod::DECLARATION,
        &crate::wasm_mod::access_types(),
    )
}

#[cfg(test)]
mod tests {
    use super::*;
    use bevy_ecs::prelude::{Res, Resource};

    #[derive(Resource)]
    struct UndeclaredResource;

    fn undeclared_probe(_extra: Res<UndeclaredResource>) {}

    #[test]
    fn declaration_ids_are_unique_and_complete() {
        let mut ids = std::collections::BTreeSet::new();
        for declaration in DECLARATIONS {
            assert!(ids.insert(declaration.id));
            assert!(declaration.snapshot_version > 0);
            assert!(declaration.certification.is_none_or(|id| !id.is_empty()));
        }
        assert_eq!(
            plague::DECLARATION.certification,
            Some("P2 B1a: docs/reboot/p2_design.md section 4.1")
        );
        assert_eq!(recovery::DECLARATION.certification, None);
    }

    #[test]
    fn builtin_bevy_access_matches_declarations() {
        validate_builtin_access().expect("built-in mechanic ECS access is declared");
    }

    #[test]
    fn external_access_contract_rejects_unknown_or_repeated_types() {
        let unknown = MechanicDeclaration {
            deferred_writes: &["MissingBundle"],
            ..plague::DECLARATION
        };
        let error = validate_declared_external_access(&unknown, &plague::access_types())
            .expect_err("unknown deferred bundle must fail");
        assert!(
            error.contains("unknown deferred write type: MissingBundle"),
            "{error}"
        );

        let duplicate = MechanicDeclaration {
            prepared_reads: &["Position"],
            prepared_writes: &["Position"],
            ..plague::DECLARATION
        };
        let error = validate_declared_external_access(&duplicate, &plague::access_types())
            .expect_err("the same type cannot have conflicting prepared access entries");
        assert!(
            error.contains("duplicate external access: Position"),
            "{error}"
        );
    }

    #[test]
    fn known_caller_prepared_and_deferred_paths_are_declared() {
        assert_eq!(plague::DECLARATION.prepared_reads, &["Position", "ZoneId"]);
        assert!(plague::DECLARATION.prepared_writes.is_empty());
        assert_eq!(plague::DECLARATION.deferred_writes, &["ResourceNodeBundle"]);
        assert_eq!(
            structure_damage::DECLARATION.prepared_reads,
            &["CurrentZone"]
        );
        assert_eq!(
            structure_damage::DECLARATION.prepared_writes,
            &["Structure"]
        );
        validate_builtin_access().expect("all known external accesses are named");
    }

    #[test]
    fn validator_rejects_undeclared_read_and_write() {
        let no_reads = MechanicDeclaration {
            reads: &[],
            ..plague::DECLARATION
        };
        let error = validate_system_access(
            IntoSystem::into_system(plague::access_probe),
            &no_reads,
            &plague::access_types(),
        )
        .expect_err("missing read must fail");
        assert!(error.contains("undeclared ECS read: "), "{error}");
        assert!(error.contains("GameParamsRes"), "{error}");

        let no_writes = MechanicDeclaration {
            writes: &[],
            ..plague::DECLARATION
        };
        let error = validate_system_access(
            IntoSystem::into_system(plague::access_probe),
            &no_writes,
            &plague::access_types(),
        )
        .expect_err("missing write must fail");
        assert!(error.contains("undeclared ECS write: "), "{error}");
        assert!(error.contains("NextEntityId"), "{error}");
        assert!(error.contains("ResourceQuantity"), "{error}");

        let error = validate_system_access(
            IntoSystem::into_system(undeclared_probe),
            &plague::DECLARATION,
            &plague::access_types(),
        )
        .expect_err("a new ECS parameter must fail");
        assert!(error.contains("unknown type"), "{error}");
    }

    #[test]
    fn recovery_rejects_missing_clock_read_and_quantity_write() {
        let no_reads = MechanicDeclaration {
            reads: &[],
            ..recovery::DECLARATION
        };
        let error = validate_system_access(
            IntoSystem::into_system(recovery::tick_recovery),
            &no_reads,
            &recovery::access_types(),
        )
        .expect_err("missing clock read must fail");
        assert!(error.contains("undeclared ECS read: SimClock"), "{error}");
        assert!(
            error.contains("undeclared ECS read: ResourceNodeId"),
            "{error}"
        );

        let no_writes = MechanicDeclaration {
            writes: &[],
            ..recovery::DECLARATION
        };
        let error = validate_system_access(
            IntoSystem::into_system(recovery::tick_recovery),
            &no_writes,
            &recovery::access_types(),
        )
        .expect_err("missing quantity write must fail");
        assert!(
            error.contains("undeclared ECS write: ResourceQuantity"),
            "{error}"
        );
    }
}
