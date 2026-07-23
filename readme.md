*This project has been created as part of the 42 curriculum by ael-bala.*


# Fly-in

## Description

Fly-in simulates a fleet of drones autonomously routing themselves through a
network of **hubs** (zones) connected by capacity-limited **links**, from a
single start hub to a single end hub — similar to an air-traffic-control
problem. Given a small text file describing the network (hubs, their
coordinates, per-zone rules, and the links between them), the program:

1. computes several distinct shortest routes across the network,
2. spreads the fleet of drones across those routes to balance traffic, and
3. simulates the fleet moving turn by turn, respecting every zone's and
   link's capacity, until every drone has reached the end hub.

It then prints a turn-by-turn, color-coded log of every move, and the total
number of turns the fleet needed.

## Instructions

### Requirements

- Python 3.10+
- No third-party runtime dependencies (standard library only)
- `flake8`, `mypy`, and `pytest` for linting/testing (installed via
  `make install`)

### Setup

```sh
make install
```

### Running

```sh
make run                        # uses maps/example.map by default
make run MAP=path/to/your.map   # or point at your own network file
```

which is equivalent to:

```sh
python3 main.py path/to/your.map
```

### Debugging

```sh
make debug MAP=path/to/your.map
```

drops you into `pdb` at the start of `main.py`.

### Linting

```sh
make lint          # flake8 + mypy with the required flags
make lint-strict    # flake8 + mypy --strict
```

### Cleaning

```sh
make clean
```

removes `__pycache__`, `.mypy_cache`, `.pytest_cache`, and stray `.pyc`
files.

### The map file format

```
nb_drones: <int>
start_hub: <name> <x> <y> [zone=... color=... max_drones=...]
hub: <name> <x> <y> [zone=... color=... max_drones=...]
end_hub: <name> <x> <y> [zone=... color=... max_drones=...]
connection: <src>-<dst> <max_link_capacity>
```

- `zone` is one of `normal` (default), `priority`, or `restricted`.
- Lines starting with `#`, and blank lines, are ignored.
- See `maps/example.map` for a complete example.

## Resources

- [Dijkstra's algorithm](https://en.wikipedia.org/wiki/Dijkstra%27s_algorithm)
  — the single-source shortest-path search the pathfinder is built on.
- [Yen's algorithm](https://en.wikipedia.org/wiki/Yen%27s_algorithm) — the
  k-shortest-loopless-paths algorithm layered on top of it.
- [PEP 257 – Docstring Conventions](https://peps.python.org/pep-0257/)
- [flake8 documentation](https://flake8.pycqa.org/)
- [mypy documentation](https://mypy.readthedocs.io/)
- [ANSI escape codes](https://en.wikipedia.org/wiki/ANSI_escape_code) — used
  for the terminal color output.

**How AI was used:** An AI assistant (Claude, Anthropic) was used to review
the codebase against this project's coding-standard requirements and to
draft this README and the `Makefile`. Concretely, it: added the missing
type hints and docstrings across all modules so the project passes
`flake8` and `mypy --strict`; fixed two crash bugs — an unhandled
`NameError` when the map file doesn't exist, and an unhandled
`AttributeError` when a hub has no `color=` set — plus a case-sensitivity
inconsistency in zone-cost lookup; and removed one piece of dead/unused
code (`_init_conn`). It did not change the pathfinding or simulation
algorithms themselves. *(Update this section with anything else AI was
used for during the rest of development.)*

## Algorithm Choices & Implementation Strategy

**Parsing (`parsing.py`).** The map file uses a small, line-oriented,
`key: value` mini-language. Each line is matched with a regular expression
and validated as it's read; any malformed line, duplicate zone
name/coordinates, or connection to an undefined hub causes an immediate,
human-readable error and a clean exit — parsing never partially succeeds.

**Graph construction (`graph.py`).** `Graph` is an adapter that turns the
parser's raw hubs/connections into the richer objects the simulation
needs. In particular, it assigns a **pathfinding cost** to every hub based
on its `zone`:

| zone         | cost                                          |
|--------------|------------------------------------------------|
| `priority`   | 0.9 (cheaper — routes are pulled toward it)     |
| `normal`     | 1                                                |
| `restricted` | 2 (more expensive — routes avoid it if possible) |

**Pathfinding (`pathfinder.py`).** The fleet isn't sent down a single
shortest path — that would immediately bottleneck at the first busy link.
Instead, `Pathfinder` looks for up to `k=4` distinct paths using **Yen's
algorithm** on top of a plain **Dijkstra** search. A naive alternative —
deleting every edge of each path already found — turns this into an
*edge-disjoint* paths problem, and breaks as soon as two good routes are
forced to share a bottleneck edge (e.g. a single link feeding the end
hub). Yen's algorithm instead only blocks edges/nodes *relative to the
specific point where a new route needs to branch off* an existing one, so
multiple distinct paths can legitimately share a required segment (like a
common tail into the end hub) while still being different routes overall.

**Drone assignment (`simulation.py: setup_drones`).** Each new drone is
assigned to whichever discovered path currently has the lowest running
cost, and that path's running cost is bumped afterward. This greedily
load-balances the fleet across all available routes instead of sending
every drone down the single cheapest one.

**Turn-based movement (`simulation.py: play_turn`).** Every turn, each
unfinished drone attempts one hop along its precomputed path. A hop is
only allowed if the destination hub still has spare `max_drones` capacity
*and* the connecting link still has spare `max_link_capacity` — both
counted against the moves already made *this same turn*, so capacity is
never oversold within a turn. `restricted` hubs are entered in two
half-steps (onto the connecting link, then into the hub itself) via the
drone's `in_transit` flag, modelling an extra transit delay/checkpoint
that ordinary hubs don't need.

## Visual Representation

Rather than a flat list of coordinates, each turn is printed as a compact,
**color-coded** line such as:

```
Turn 2: D1 C D3 B D4 A
```

where each drone's destination is printed in the color configured for
that hub (`color=...` in the map file, via 24-bit ANSI truecolor escape
codes), falling back to white when a hub has no color set. This lets you
visually group drones by which zone they're moving into at a glance,
rather than having to read every zone name — which matters once a run
spans many drones and many turns. Drones that are mid-transit through a
restricted hub's connecting link are shown uncolored (they're on a link,
not "in" a colored zone yet).