# Terminal tool replies and recorded dispatch

The first observed-delay reference sweep retained all 72 declared attempts.
Five failed replay, so its report is incomplete and publishes no aggregate.
Four traces label a terminal acknowledgement as a dispatched world command even
though the environment returns without sending it. The fifth contains a real
final command whose terminal ToolOutput omits action_result; the model runner
labels that reply finished, while replay compared the raw missing value.

The producer repair marks an acknowledgement undispatched only when it reports
a recognized terminal outcome, no action tick advances, and its scored ending
tick is at or before the attempted dispatch. A command that causes the episode
to finish on the next tick remains dispatched. Tokens, billed clock windows,
tool arguments, terminal reward and raw terminal metadata are retained.
Command-gap readouts exclude explicitly undispatched rows.

Replay keeps every submitted-command comparison. It recognizes the model
runner's finished label only for a genuine terminal ToolOutput with a missing
action_result and a valid scored tick. Its missing action completion tick is
bound to that scored tick, so an incorrect recorded completion tick fails.
A final command batch can use the reliable terminal score at
that same tick for score/metrics replay; capture callbacks still require their
seat views. The score, metrics and full-snapshot rules are unchanged. Original
failed traces and replay reports are never rewritten or waived into success.

Free rehearsals of all five affected seed/clock cases pass exact replay with
the repair and retain identical original scores and all scored metric hashes.
The local evidence is target/terminal-dispatch-rehearsal in the repair checkout.
It is instrument validation, not five more independent benchmark episodes.

After independent repair review, repeat the complete predeclared 72-cell design
with the same policies, worlds, seeds, sampler seeds, pools and charge rates in
a new output directory. Retain the first sweep as an excluded instrument
attempt, without pooling duplicate seeds or selecting only its successful
rows. The full repaired corpus needs its own complete artifact/replay audit.
No paid model call or new model confirmation is authorized by this repair.

The complete repaired repeat retained all 72 cells but one replay returned a
pending move view instead of the terminal finished wrapper. Both refer to the
same submitted move at 6843 to 6844; all scored metrics and the score match.
That repeat also remains incomplete and unaggregated. Replay now records an
explicit terminal-reply projection only for a recorded finished move whose
actual pending move metadata, completion tick, reliable terminal score and
episode ending tick all agree on the next tick after dispatch. Rejected or
failed actions and every other result label still fail. The submitted command
is retained. The projection does not assert that the move completed before
the episode ended. The next full repeat uses the same declared 72 cells;
both earlier sweeps remain excluded instrument attempts, without pooled seeds.
