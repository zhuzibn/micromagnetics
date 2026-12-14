# Micromagnetics development reference

This note connects the reviewed presentation
`summary-macrospin-micromagnetic.pptx` to the current SOT/DMI model.
It is a guide to parameter provenance and setup decisions, reviewed on
2026-12-06. The model is **Class 5 continuum micromagnetics**: one fixed-length
ferromagnetic order parameter per cell, with LLGS dynamics, as defined in the
[approved specification](sot-pma-dmi-specification.md).

## Where to look

| Need | Maintained location |
|---|---|
| Actual inputs and implemented protocol | [MuMax input](../sot_pma_dmi.mx3) |
| Current defaults, custom parameters, and run commands | [Project README](../README.md) |
| Approved equations, signs, and parameter provenance | [Model specification](sot-pma-dmi-specification.md) |
| Completed checks, pending checks, and evidence limits | [Validation report](sot-pma-dmi-validation.md) |
| Reviewed deck overview and source uncertainties | [Knowledge-base summary][deck] |
| Exact slide text, recovered equations, figures, and original snippets | [Slide transcription][slides] |

The knowledge-base record is
`presentations/summary-macrospin-micromagnetic`, reviewed on 2026-12-06.
It is private secondary research-summary evidence. Its linked publications
were not independently checked during ingestion or this documentation step.
Slide numbers below refer to the 36-slide deck. Original transcription and
review observations remain distinguishable in the knowledge base.

## Parameter choices: source examples versus current model

This comparison is a **2026-12-06 snapshot**, not a second configuration file.
Use the script and README for current defaults. The deck labels the following
material values as **Co**, with attribution to its reference [14]
([slides 18–21][slides]):

| Quantity | Deck's Co example | Current input mapping and value | Current provenance / unresolved comparison |
|---|---|---|---|
| Exchange stiffness | 16 pJ/m, slide 18 | `exchangeA` → `Aex`: 13 pJ/m | Current value comes from the older user-specified MuMax script; the deck supplies an alternative literature example. |
| Anisotropy | 1.27 MJ/m³, slide 19 | `Bk=1.5` T and `Ms0=1` MA/m → `Ku1=0.75` MJ/m³ | Current `Bk` is intrinsic anisotropy from the compact-model setup; the slide does not resolve intrinsic versus effective anisotropy. |
| Saturation magnetization | 1100 kA/m, slide 20 | `Ms0` → `Msat`: 1000 kA/m | Current value comes from the macrospin/compact-model inputs. Exact material-stack comparability is unresolved. |
| Interfacial DMI | 0.1–1.5 mJ/m², slide 21 | `dmiD` → `Dind`: +0.5 mJ/m² | Current signed value is an approved exploratory choice. Being inside the slide's range does not establish its sign or calibration for this stack. |

The deck's reference [14] is recorded as “2012—Dynamics of Dzyaloshinskii
domain walls in ultrathin magnetic films—EPL—Andre Thiaville” on slide 36.
The slide citation is incomplete and the parameter slides do not establish
stack, thickness, temperature, or all conventions. See the [specification's
parameter evidence](sot-pma-dmi-specification.md#parameters-and-evidence) for
the current model's separate provenance. **REFERENCE MISSING:** experimental
calibration of the combined current parameter set and its chosen DMI
magnitude/chirality, as already recorded there.

The script derives anisotropy through

$$
K_u=\frac12 M_s B_k,
$$

and calculates demagnetization separately. When reviewing a candidate $K_u$,
identify whether its source includes a demagnetization subtraction before
mapping it to `Ku1`. For the current configuration, `Ms0` is in A/m, `Bk` in T,
`Aex` in J/m, `Ku1` in J/m³, and `Dind` in J/m²; these mappings are explicit in
the [input](../sot_pma_dmi.mx3) and [README](../README.md#parameters).
Slide 26 provides a useful unit list but does not define the complete torque
or anisotropy convention.

## Mesh selection and convergence

The printed expression on [slide 16][slides], attributed there to reference
[8], is

$$
\ell_{\mathrm{ex}}=\sqrt{\frac{2A}{\mu_0 M_s^2}}.
$$

Using the current script's $A=13$ pJ/m and $M_s=10^6$ A/m gives about
4.55 nm, consistent with the [README](../README.md#parameters). The current
$50\times50\times1.2$ nm device uses $32\times32\times1$ cells, giving
$1.5625\times1.5625\times1.2$ nm cell dimensions. These arithmetic comparisons
do not establish mesh convergence.

Slides 12 and 16–17 give characteristic-length guidance and examples from
different systems; slide 24 describes $2^N\times2^M\times2^P$ cell counts as
a rule of thumb. Keep **physical cell size** and **cell-count performance
choices** separate. The existing model's refinement protocol keeps the device
dimensions fixed and changes `Nx,Ny` to 64. Consult the [validation report's
DC results](sot-pma-dmi-validation.md#dc-device-results) for the measured
response and convergence checks.

The handwritten example on slide 16 uses $A=13$ pJ/m but labels $M_s=1.58$ T,
mixes unit conventions, and has an unclear final decimal. Its original image
and review are preserved in the [transcription][slides]. Use the printed
formula with explicitly identified SI quantities when evaluating a new case;
the handwritten result is not a verified mesh recommendation.

## MuMax setup notes and their project relevance

The following table distinguishes inspected project behavior from slide-only
examples. The latter have not been run or verified against a current API in
this documentation step.

| Topic and source slide | Existing project behavior | How to use the source note |
|---|---|---|
| Periodic boundaries, 25 | `SetPBC(0,0,0)`; `OpenBC=false` | The current finite device retains natural exchange/DMI edge behavior, as documented in the specification. The slide's `setPBC(Px,Py,Pz)` pointer does not define arguments or explain DMI edge conditions. |
| Demagnetization, 28 | Spatial demagnetization is included; `E_demag` is recorded | The screenshot says `EnableDemag` defaults to true. The existing implementation/validation record supplies project evidence; the slide alone is a dated software claim. |
| Surface-charge removal, 27 | `ext_rmSurfaceCharge` is not used | Preserve this as a specialized example with an incomplete physical setup. Introducing it would change the model and needs separate justification and tests. |
| Region initialization, 29 | `m=uniform(0,0,initialZ)` followed by `Relax()` | The three-region example has 1 nm gaps between its stated intervals. Check region coverage for the actual grid before developing a region-based model. |
| Translated domain walls, 30 | The current model does not prescribe a domain-wall initial state | The slide defines regions 50 and 100 but initializes 50 twice. Targeting 100 in the second call is a proposed correction, not a tested recipe. |
| Finite-temperature solver, 15 | `Temp=0`, `SetSolver(5)`, `FixDt=0`, `MaxErr=1e-6`, `MaxDt=1e-12` | The current documented solver is adaptive RK45 at 0 K. The slide's thermal-solver and speedup claims do not validate finite-temperature use of this model. |
| Field-like torque label, 26 | As of 2026-12-14, native Slonczewski torque models DC SOT with `Lambda=1`, `Pol=1` and `EpsilonPrime=0`. Zhang–Li is disabled. | Slide 26 labels `epsilonprime` as an FLT coefficient. The [native mapping](sot-pma-dmi-specification.md#native-slonczewski-mapping) gives the sign convention and explains why the signed efficiency enters only through `Jz=thetaDL*Jdc`. |
| OVF-to-PNG output, 31 | Magnetization OVFs and named protocol states are saved | The report documents the conversion settings used for existing maps. Follow that record for comparable images. |

The source conversion command is:

```bash
mumax3-convert -png *.ovf
```

It comes from slide 31. The [validation report](sot-pma-dmi-validation.md)
records the explicit component and color-range options used for this project's
maps. Output conversion is visualization; numerical checks use the original
OVFs and tables. For copyable simulation commands and parameter edits, use
the README's [Run](../README.md#run) and
[Custom parameters](../README.md#custom-parameters) sections.

## Points to resolve before adopting more slide content

| Source | Unresolved point | Development consequence |
|---|---|---|
| Slide 2 | LLGS derivative glyphs are damaged in the reviewed rendering | Use the existing specification and shared equation convention for the current model; native source inspection is needed to recover that slide line completely. |
| Slide 4 | The initial-distribution excerpt is cropped and lacks an explicit publication identifier | Its quoted width at 300 K is not a parameter choice for this 0 K model. |
| Slides 6–7 | “Modified Euler” label/formula mismatch; damaged Heun accent; ambiguous predictor–corrector iteration sequence and annotation | Keep the source examples as teaching material until the precise method is resolved and tested. |
| Slide 11 | Anisotropy denominator is visibly `B_sat`, unlike `M_sat` in other field expressions | Do not silently reinterpret it; the current intrinsic-anisotropy mapping is documented separately. |
| Slide 14 | Dipolar expression lacks a complete total-energy/pair-counting definition | Do not replace the current demagnetization implementation from this expression alone. |
| Slides 3, 15, 35 | Broad AFM/FiM limitation, thermal-solver speedup, and NeuralMAG complexity claims | Treat these as source claims awaiting separate verification, not project capabilities or benchmarks. |

The current field/torque convention is effective flux density in tesla with
$\gamma$ in rad/(s T), following the shared
[symbol definitions][symbols] and [LLGS reference][llgs],
Eq. `eq:ll-with-flt`, as cited by the approved specification. Those local files
define the implementation convention; they do not independently substantiate
material properties reported by the deck.

When a new development task adopts a slide value or recipe, record its
material/geometry, units, exact slide and underlying publication, target input,
and evidence status in that task's model specification. Resolve the relevant
source uncertainties and identify the required tests before changing the
implemented model. Full slide extraction remains in the knowledge base so
future corrections can be traced to the original evidence.

## Verification scope of this note

The comparison was checked against the current script, README, approved
specification, validation report, and reviewed deck records. Local links,
parameter arithmetic, and Markdown formatting were checked. No new simulation,
MuMax API check, or primary-literature verification is claimed by this note.
Validation progress remains in the existing report rather than being copied
into this reference.

[deck]: ../../../presentation-knowledge/notes/presentations/summary-macrospin-micromagnetic/summary.md
[slides]: ../../../presentation-knowledge/notes/presentations/summary-macrospin-micromagnetic/slides.md
[symbols]: ../../../spintronic_methods/symbols.tex
[llgs]: ../../../spintronic_methods/sections/llg_equation.tex
