# operational-fiction

A library of operational frames: the fiction you run an agent under is operational architecture.

## Thesis

The noun is the architecture. The collective noun you frame an agent with — a pack, a pod, a night-watch — is not decoration: it selects what the model attends to and what it ignores, the way a hull shape selects which water it moves through. Run the same agent as a pack and it drags meat home; run it as a night-watch and it logs quietly and wakes no one. Framing is operational: measurable in behavior, loadable from YAML, swappable between runs. This library ships six frames and the rigging to apply them.

## Quickstart

```shell
pip install -e ".[dev]"
pytest
printf 'You are a helpful assistant.' | opf apply pack
opf list
opf show playground
```

Frames resolve from `frames/` at repo root; override with `OPF_FRAMES_DIR`.

## Frames

| Name | Lens | Attends to |
| --- | --- | --- |
| pack | A pack runs on a scent line — the lead dog turns first, the rest follow through the turn, and the kill is shared on the deck. | shared quarry · runner cargo · lead handoffs |
| pod | A pod navigates by echolocation — constant small pings, and silence means someone has lost the bearing. | intent pings · member drift · obstacle returns |
| troop | A troop crosses the canopy hand over hand — each scout holds the branch until the next one has gripped it. | operation order · ground truth · rear-guard view |
| playground | A playground has no scoreboard — the game only exists as long as everyone keeps playing. | game momentum · untouched players · others' fun |
| training-exercise | A training-exercise is live fire with blank rounds — every fault is a drill worth running again. | failure modes · procedural drift · unrun drills |
| night-watch | The night-watch holds the deck while the ship sleeps — log everything, wake no one without cause. | instrument readings · log intervals · changing contacts |

## Library use

```python
from operational_fiction import apply
print(apply("pod", "You are a helpful assistant."))
```

## License

MIT, see LICENSE.

## The manifesto archive

This repo began as the Operational Fiction Manifesto (Aug 8–9, 2026) — the origin documents that named the idea. They live on, first-class, in [`manifesto-archive/`](manifesto-archive/): MANIFESTO.md, RESEARCH.md, and the full `docs/` tree (mythos, ontologies, engineering). The package is the idea made executable; the archive is the idea's birth record. Read the manifesto first if you're new — then `pip install` the frames and run one.
