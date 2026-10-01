# Filtered seat text and JSON projections

`project_seat(transition, seat)` creates a compact text summary and a
canonical structured JSON document from one seat's post-tick wire observation
returned by `ThawMultiSeat`. Both identify the seat and tick. The JSON contains
the whole filtered wire observation; the text is a smaller summary of it.
Neither uses another seat, the terminal score, episode metadata, or spectator
state. The allowlist includes the current public team-marker field. Unknown
top-level observation fields and mismatched ticks fail closed.

```python
from openreward.python_api import ThawMultiSeat
from openreward.seat_projections import project_seat

with ThawMultiSeat() as env:
    state = env.reset("fog_r60_1x", seed=7)
    pair = project_seat(state, 0)
    print(pair.text)
    print(pair.structured_json)
```

The trust boundary is the Python API's seat-filtered wire observation. The
fog test checks that hidden resources stay absent, that changing another
seat or the terminal score cannot change either projection, and that a later
tick appears in both outputs. Pixel capture remains the existing
offline P6 path. This slice does not establish live pixel parity or a
privileged truth projection.
