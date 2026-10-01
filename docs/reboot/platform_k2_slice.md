# K2 mechanic access slices

Status: two built-in mechanics checked, 2026-09-28. The first is the scheduled
resource plague used by the existing P2 B1a `deplete_1x` condition. K2 as a
whole is still open.

## Contract in this slice

`thaw-sim::mechanics::MechanicDeclaration` names the mechanic's read and write
state, random streams, observation and action surfaces, emitted events,
snapshot version, and optional certification ID. `DECLARATIONS` is the built-in
registry. The first member is `resource_plague`. Its effect now runs through
`mechanics::plague::apply` after the existing disaster trigger fires. The
trigger, shared disaster tracker and event publisher still run in
`tick_disasters`. B1a's `at_tick` trigger and plague effect draw no random
numbers.

The effect receives only the node query it mutates and a zone-position list
for optional conversion. The shared scheduler builds that list only when
conversion is requested. Its other broad zone query is not presented as
plague-owned access. The declaration covers the node query components and
the state needed to construct the conversion list.
Its empty stream list describes the effect; the shared scheduler owns the
`disasters` stream for random triggers. B1a uses a fixed tick and draws none.

The certification ID is `P2 B1a`; the existing card and thresholds are in
`p2_design.md` section 4.1 and the accepted measurements are in
`p2_phaseA.md`. The next K1 slice can bind this ID to a machine-readable card
and a command that evaluates it. The string here is a lookup key, not a
claim that the K1 gate runs today.

`[[disasters]] enabled = false` turns a schedule off before evaluating its
trigger. It makes no random draw, tracker entry, event or effect. An omitted
flag is true. Legacy configs and the generated `deplete_1x.toml` remain
unchanged. Their debug-form config fingerprints and witness snapshots retain
their previous bytes. An explicit false has a distinct config fingerprint, so
a snapshot cannot restore into a twin with a different enabled setting.

Plague owns no private state. Its resource-node changes and the shared
disaster and adaptation trackers are already in snapshot format 1. The
snapshot round trip across the fire tick checks this claim. No new wire field
or viewer event is introduced; the existing `plague:<resource_type>` event
and node state remain the UI inputs.

## Boundary and next K2 work

The first declaration was reviewed metadata and tested only for identity and
required fields. The follow-up below validates its direct Bevy parameters.
The remaining disaster effects and other core mechanics still use their
current paths. Do not admit third-party mechanics or claim a complete plugin
API on this slice alone.

## Follow-up: Bevy parameter access check

The simulator now validates the `resource_plague` declaration when it builds
the FixedUpdate schedule. Bevy initializes a probe system whose `Res`,
`ResMut`, and resource-node `Query` types are shared with the plague effect.
The validator compares Bevy's registered read and write metadata to the
declaration by Rust type identity and rejects an undeclared read or write
before the sim starts. Type identity works in normal binaries where Bevy's
debug-only component names are unavailable. An access to a type absent from
the probe's named type set also fails closed.
Tests remove declared access and add an unexpected resource parameter to
exercise both failure paths. This check does not change plague timing or state.

This is a parameter-boundary check, not an ECS sandbox. Bevy does not expose
the component writes inside deferred `Commands::spawn` as system access. The
declaration now lists `ResourceNodeBundle` as a deferred write and lists the
prepared `ZoneId` and `Position` inputs separately. Startup validates that
these names resolve to known simulator types and that the same type is not
listed twice among the external access classes. Tests pin the plague's known
external entries and prove unknown or duplicate entries fail.

This still cannot infer a `Commands` effect or a caller's query from the Rust
function body. Those entries remain reviewed contract metadata; a reviewer
must update them when changing the effect or its caller. It does not inspect
the larger `tick_disasters` system or prove observation, action, snapshot, and
event declarations. Most other mechanics and a third-party extension also
remain outside the check, so the K2 gate stays open.

## Second built-in mechanic: resource recovery pulse

The opt-in fixed-interval resource recovery pulse now has its own declaration
and Bevy system. That system runs after continuous resource regeneration and
before generic negative-quantity clamping in the same tick. The validator
checks the actual system's clock read, resource-node read, and quantity write
at startup. A test removes the
clock read and quantity write from the declaration and confirms both are
rejected. It uses no random stream and adds no wire field or event; existing
resource quantities and optional pulse fields remain the viewer inputs.

The live opt-in depletion test checks recovery at successive global tick
multiples and exact continuation from snapshots just before each pulse. The
disabled comparison remains empty. This declaration has no certification
card, so it does not make a benchmark-admission claim. Its direct parameter
check complements the external-access metadata validation described above.
