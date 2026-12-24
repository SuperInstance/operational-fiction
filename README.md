# operational-fiction

![Six instrument frames lit on the night bulkhead — each frame a way of running the watch.](https://raw.githubusercontent.com/SuperInstance/operational-fiction/main/assets/images/hero-frames.jpg)

A library of operational frames: the fiction you run an agent under is operational architecture.

## Thesis

The noun is the architecture. The collective noun you frame an agent with — a pack, a pod, a night-watch — is not decoration: it selects what the model attends to and what it ignores, the way a hull shape selects which water it moves through. Run the same agent as a pack and it drags meat home; run it as a night-watch and it logs quietly and wakes no one. Framing is operational: measurable in behavior, loadable from YAML, swappable between runs. This library ships ten frames and the rigging to apply, diff, and compose them.

## Quickstart

```shell
pip install operational-fiction   # the published library and the `opf` command
```

From a checkout of this repo:

```shell
pip install -e ".[dev]"
pytest
printf 'You are a helpful assistant.' | opf apply pack
opf list
opf show playground
opf diff pack pod
opf compose pack+night-watch
```

Frames ship inside the package (`src/operational_fiction/frames/`); the loader also honors `frames/` at repo root and the `OPF_FRAMES_DIR` override.

## Frames

| Name | Lens | Attends to |
| --- | --- | --- |
| pack | A pack runs on a scent line — the lead dog turns first, the rest follow through the turn, and the kill is shared on the deck. | shared quarry · runner cargo · lead handoffs |
| pod | A pod navigates by echolocation — constant small pings, and silence means someone has lost the bearing. | intent pings · member drift · obstacle returns |
| troop | A troop crosses the canopy hand over hand — each scout holds the branch until the next one has gripped it. | operation order · ground truth · rear-guard view |
| playground | A playground has no scoreboard — the game only exists as long as everyone keeps playing. | game momentum · untouched players · others' fun |
| training-exercise | A training-exercise is live fire with blank rounds — every fault is a drill worth running again. | failure modes · procedural drift · unrun drills |
| night-watch | The night-watch holds the deck while the ship sleeps — log everything, wake no one without cause. | instrument readings · log intervals · changing contacts |
| hive | A hive runs one purpose through ten thousand bodies — no name matters, only the flow and the comb. | the flow · comb state · dance reports |
| roost | A roost settles at dusk — the day is over, the stakes are low; preen, consolidate, and let the dark be quiet. | warm loose ends · the record · the count |
| conspiracy | A conspiracy verifies everything — the first story is a cover story until the second source lands; trust receipts, not reassurance. | receipts · contradictions · the unheard |
| murder | A murder of crows culls without ceremony — the load that cannot feed the flock is already gone by the next flyover. | shared quarry · the manifest · the next cut |

## Diff and compose

Frames are filters, so they compose like filters. `opf diff` shows what changes when you re-name the crew — the side-by-side attend/ignore deltas between two frames:

```shell
opf diff pack pod
# attend (shared 0)
#   pack only:                                   pod only:
#   - shared quarry: the one goal the whole …    + small directional signals — intent stated before action
#   …
```

`opf compose` merges two (or more) frames into one combined frame: **attend is intersected** (a composed filter must satisfy both parents) and **ignore is unioned** (either parent's blind spot is the composite's). Items are matched by the head before the first colon — `"shared quarry: …"` in two frames is the same channel, and `pack` and `murder` share it, so they compose:

```shell
opf compose pack+murder
# name: pack+murder
# attend:
# - shared quarry: the one goal the whole pack is pulling toward
# ignore:
# - turf and credit — …
# - sentiment for the cut — grief is cargo too
# …
```

Compose warns when the lenses conflict — one frame attends to a channel the other ignores — and when the intersection starves (no shared attend items):

```shell
opf compose pack+night-watch
# warning: pack+night-watch share no attend items — the composed frame attends to nothing
```

A composed frame is just a `Frame`, so you can hand it to `apply()` and run under it.

## Library use

```python
from operational_fiction import apply
print(apply("pod", "You are a helpful assistant."))
```

## License

MIT, see LICENSE.

## The manifesto archive

This repo began as the Operational Fiction Manifesto (Aug 8–9, 2026) — the origin documents that named the idea. They live on, first-class, in [`manifesto-archive/`](manifesto-archive/): MANIFESTO.md, RESEARCH.md, and the full `docs/` tree (mythos, ontologies, engineering). The package is the idea made executable; the archive is the idea's birth record. Read the manifesto first if you're new — then `pip install` the frames and run one.
