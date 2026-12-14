# Micromagnetics agent instructions

## Required reading and source roles

Before changing material parameters or MuMax setup, read the
[README](README.md) and [micromagnetics development reference](docs/micromagnetics-reference.md).
This includes mesh, boundaries, initialization, solver, torque, and output
choices. Follow the reference's links to reviewed presentation records and
exact slides when using information from the deck.

Keep these source roles distinct:

- [MuMax input](sot_pma_dmi.mx3): implemented behavior and current defaults.
- [README](README.md): user-facing configuration, commands, and output meanings.
- [Model specification](docs/sot-pma-dmi-specification.md): approved model choices,
  equations, conventions, and parameter provenance.
- [Validation report](docs/sot-pma-dmi-validation.md): completed and pending
  checks, measured results, and evidence limits.
- [Development reference](docs/micromagnetics-reference.md): source examples,
  comparisons, and unresolved issues; its dated comparison is not a second
  configuration file.

Report disagreements between these records before reconciling them. Code
documents implementation; it does not establish material-property evidence.

## Adopting source material

- Treat presentation values and snippets as source examples, not automatic
  defaults. Check their material/geometry, units, signs, and applicability;
  retain the exact slide and underlying publication when available.
- Resolve relevant transcription ambiguities, apparent source errors, and
  version-dependent software claims before adopting them. Keep unresolved
  points visibly labeled; do not silently repair or promote them to verified
  project guidance.
- For spin-dynamics code or model changes, use the installed
  `spin-dynamics-development` skill and its existing `plan.md`, approval, and
  validation workflow. An approval already given for the same plan revision
  need not be requested again.

## Verification and documentation

Use the README and validation report for applicable commands and checks.
Distinguish syntax checks, numerical validation, and literature support when
reporting results. For documentation-only changes, check links and whitespace;
simulation runs are unnecessary unless the task also changes numerical behavior.

Update `CHANGELOG.md` for meaningful behavior changes or significant fixes,
following the global changelog policy. Group related edits into one entry.
