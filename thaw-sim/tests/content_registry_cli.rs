use std::process::Command;

#[test]
fn registry_cli_checks_candidate_data_without_starting_a_sim() {
    let path = concat!(env!("CARGO_MANIFEST_DIR"), "/content/registry_v1.toml");
    let output = Command::new(env!("CARGO_BIN_EXE_thaw-sim"))
        .args(["--check-content-registry", path])
        .output()
        .unwrap();
    assert!(
        output.status.success(),
        "{}",
        String::from_utf8_lossy(&output.stderr)
    );
    let summary: serde_json::Value = serde_json::from_slice(&output.stdout).unwrap();
    assert_eq!(summary["schema_version"], 1);
    assert_eq!(summary["events"], serde_json::json!(["plague"]));
    assert_eq!(
        summary["conditions"],
        serde_json::json!(["recover_from_plague"])
    );
    assert_eq!(
        summary["items"],
        serde_json::json!([
            "geothermal_ore",
            "heat_cell",
            "fuel_rod",
            "cryo_crystal",
            "xenoflora_sample",
            "filter_compound"
        ])
    );
    assert_eq!(
        summary["recipes"],
        serde_json::json!([
            "geothermal_ore_to_heat_cell",
            "geothermal_ore_to_fuel_rod",
            "cryo_crystal_to_fuel_rod",
            "cryo_crystal_to_filter_compound",
            "cryo_xenoflora_to_filter_compound",
        ])
    );
    assert_eq!(
        summary["buildings"],
        serde_json::json!(["field_station", "comm_relay"])
    );
    assert_eq!(summary["scoring"]["extraction_partial_threshold"], 0.0);

    let candidate = tempfile::NamedTempFile::new().unwrap();
    std::fs::write(
        candidate.path(),
        include_str!("../content/registry_v1.toml")
            .replace("schema_version = 1", "schema_version = 2"),
    )
    .unwrap();
    let failed = Command::new(env!("CARGO_BIN_EXE_thaw-sim"))
        .arg("--check-content-registry")
        .arg(candidate.path())
        .output()
        .unwrap();
    assert!(!failed.status.success());
    assert!(String::from_utf8_lossy(&failed.stderr).contains("schema_version 2 is unsupported"));

    std::fs::write(
        candidate.path(),
        include_str!("../content/registry_v1.toml")
            .replace("yield_factor = 0.8", "yield_factor = nan"),
    )
    .unwrap();
    let failed = Command::new(env!("CARGO_BIN_EXE_thaw-sim"))
        .arg("--check-content-registry")
        .arg(candidate.path())
        .output()
        .unwrap();
    assert!(!failed.status.success());
    assert!(String::from_utf8_lossy(&failed.stderr).contains("yield_factor"));

    std::fs::write(
        candidate.path(),
        include_str!("../content/registry_v1.toml")
            .replace("duration_ticks = 60", "duration_ticks = 0"),
    )
    .unwrap();
    let failed = Command::new(env!("CARGO_BIN_EXE_thaw-sim"))
        .arg("--check-content-registry")
        .arg(candidate.path())
        .output()
        .unwrap();
    assert!(!failed.status.success());
    assert!(String::from_utf8_lossy(&failed.stderr).contains("duration_ticks must be positive"));

    std::fs::write(
        candidate.path(),
        include_str!("../content/registry_v1.toml")
            .replace("processing_slots = 1", "processing_slots = 0"),
    )
    .unwrap();
    let failed = Command::new(env!("CARGO_BIN_EXE_thaw-sim"))
        .arg("--check-content-registry")
        .arg(candidate.path())
        .output()
        .unwrap();
    assert!(!failed.status.success());
    assert!(
        String::from_utf8_lossy(&failed.stderr).contains("processing_slots must be in [1, 16]")
    );

    for value in ["nan", "-0.1", "1.1"] {
        std::fs::write(
            candidate.path(),
            include_str!("../content/registry_v1.toml").replace(
                "extraction_partial_threshold = 0.0",
                &format!("extraction_partial_threshold = {value}"),
            ),
        )
        .unwrap();
        let failed = Command::new(env!("CARGO_BIN_EXE_thaw-sim"))
            .arg("--check-content-registry")
            .arg(candidate.path())
            .output()
            .unwrap();
        assert!(!failed.status.success());
        assert!(String::from_utf8_lossy(&failed.stderr).contains("extraction_partial_threshold"));
    }

    std::fs::write(
        candidate.path(),
        include_str!("../content/registry_v1.toml").replace(
            "extraction_partial_threshold = 0.0",
            "extraction_partial_threshold = 0.0\nbonus = 1",
        ),
    )
    .unwrap();
    let failed = Command::new(env!("CARGO_BIN_EXE_thaw-sim"))
        .arg("--check-content-registry")
        .arg(candidate.path())
        .output()
        .unwrap();
    assert!(!failed.status.success());
    assert!(String::from_utf8_lossy(&failed.stderr).contains("unknown field `bonus`"));

    for recorded_output in [
        ["--metrics-path", "/tmp/unused-metrics"],
        ["--zmq-spectate", "auto"],
        ["--fauna-log", "/tmp/unused-fauna"],
        ["--corruption-log", "/tmp/unused-corruption"],
    ] {
        let refused = Command::new(env!("CARGO_BIN_EXE_thaw-sim"))
            .args([
                "--content-registry",
                path,
                recorded_output[0],
                recorded_output[1],
            ])
            .output()
            .unwrap();
        assert!(!refused.status.success());
        let error = String::from_utf8_lossy(&refused.stderr);
        assert!(error.contains("cannot be used with"), "{error}");
    }
}
