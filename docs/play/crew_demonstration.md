# Show the whole crew working

The optional crew demonstration submits Kepler's power supply order and
Margulis's biofilter order before Fourier departs for geothermal ore. Wegener
also receives a real field move, a currently offered cryo gather and a return
trip. This repairs the presentation schedule that left Wegener at camp and
started the other two teammates only after Fourier's thermal delivery.

Run the existing real-input runner with an explicit creator world:

```sh
.venv/bin/python -B tools/viewer/selfplay.py --mission first_supply \
  --config episodes/play/first_supply.toml --crew-demo --renderer native \
  --pace 60 --viewer-binary PATH/TO/thaw-viewer \
  --bridge-binary PATH/TO/thaw-bridge --verification PATH/TO/verification \
  --out PATH/TO/output
```

Set `THAW_SIM_BINARY` to the matching simulator as usual. A presentation pack
can be supplied through the existing `--presentation-pack` option. Use an
authored larger connected world for more readable field travel, keeping its
existing three supply goals. The command is a runnable proposal; no live
mission or rendered capture has been admitted for this new schedule yet.

The hook is disabled by default and requires the four-scientist commander
grant. It refuses single-seat or scripted-companion play and other mission
schedules. All eight canonical schedules, simulator behavior, world settings
and mission goals stay unchanged. The separate `crew_demo` module owns the
controller; the original runner still owns the host, input driver, recording,
mission debrief and cleanup.

Decisions use only the current selected scientist's public observation and
displayed controls. No simulator command is injected. Resource destinations
come from the observed world; gather, process and deposit parameters must be
in current published offers. Actual queued receipts must match the owner,
tool, arguments and command identity, including integer types. The queued
body's `command_id` must equal the canonical string of the outer integer
`turn_id`. The receipt window starts before opening the menu and covers
selection too. Every queued body in that window must match, including updates
to the same outer command envelope; identical repeated acknowledgments are
allowed. Conflicting updates or extra commands refuse the gesture. Arrival and
cargo changes must be observed before continuing. Session or grant changes,
unseen destinations, unavailable or ambiguous offers and rejected receipts
refuse the demonstration.

Fourier gathers and processes heat while Wegener travels. Fourier's last heat
deposit waits until Wegener has actually gathered and returned, so the mission
cannot finish that manual goal before the fourth scientist's activity. The
existing runner still requires the actual mission-win message and settled
debrief. The local `crew-demo.json` preserves completed or refused input steps;
it cannot certify rendered movement. Video producers additionally bind the
loaded optional module and refuse a changed or stale schedule.

The CPU controls use public offer and receipt fixtures. They verify early
dispatch, fourth-scientist gather/return before the last deposit, preserved
goal requirements and meaningful permission/schema refusals. Fresh review rejected the first consumer: it accepted unrelated receipt
identities and excluded opening-menu commands. The preserved complete-hook
fixture showed ten recorded actions versus sixteen actual fixture receipts;
this did not establish renderer leakage. The corrected consumer has registered
direct and complete-hook positive/refusal controls. Its source controls and
relevant producer/staging controls pass. A subsequent fresh review found three
conflicting-body cases that still reached final delivery despite the earlier
42 independent controls, 330 registered tests and 26 producer/staging tests
passing. The new correction validates every receipt body in the complete
window for pointer and keyboard commands. All 346 registered runner controls,
six independent window controls and 26 producer/staging checks pass. Fresh
review and green CI remain
required before this bounded input-tooling milestone closes. These controls
are not live simulation or GPU results.
The coordinator owns the migration carry and a later admitted recording, which must keep the
complete original chronology at the recorded tick rate, log actual selected
owners, and show real departure, field work, return and delivery. Gait,
peer paths, body contact, spacing, three-world materials and owner art approval
remain separate checks. No default asset adoption occurs here.
