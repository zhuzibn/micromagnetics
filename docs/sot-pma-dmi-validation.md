# SOT/DMI validation

## Revision 2 — native Slonczewski SOT under DC

The [approved model](sot-pma-dmi-specification.md#native-slonczewski-mapping) uses the same finite ferromagnet and zero-current preparation as revision 1. All physical-time samples have the selected DC current and $B_x=+0.100$ T. The measured final state is under drive. No current-off stability or switching probability was tested.

Validation on 2026-12-14 used MuMax3 3.12 (`6e5c98bb`), CUDA 12.9, driver API 13.4, RTX 5070 Ti Laptop GPU, WSL Ubuntu 22.04.5. The approved plan SHA-256 starts with `c3b33995`. Exact inputs, logs and measurements are in `runs/native-dc.xvQEs9/`. The `inputs/` subdirectory holds the DC variants. The files at the run root include a pre-edit copy of the old pulse input and checker. The DC checks use [the current checker](../tests/check_results.py).

### Torque and boundary checks

All input files passed `mumax3 -vet`. The static DMI check measured right-edge $m_x=-0.11284164$ and $+0.11284171$ for positive and negative DMI, respectively. Maximum sign-symmetry error was $1.50\times10^{-7}$. The default prepared magnetization matched all 1,024 cells in the earlier run.

At zero conservative field, `tests/sot_torque.mx3` tests zero drive, both signs, oblique magnetization and one $10^{-16}$ s step. The analytical test uses the prescribed physical current independently of the saved `Jz`. The maximum relative torque error was $5.83\times10^{-8}$ and the one-step error was $1.09\times10^{-7}$, below $10^{-4}$. For $\mathbf m=+\hat z$ and positive `Jdc` the measured initial rates were $(+2.172943\times10^8,-2.172943\times10^{10})$ s$^{-1}$ in $x,y$. The [sign check for Eq. (28)](sot-pma-dmi-specification.md#native-slonczewski-mapping) used a separate nonzero `EpsilonPrime` probe. All DC runs used zero.

### DC device results

Each run lasts 13 ns. The default has `J_HM_x=1.5e12` and `Jz=-4.5e11` A/m² with `tau_DL=-0.12341474` T. Reversing `Jdc` and `initialZ` reverses the two current signs. The zero-current control starts in the positive basin. The checker examines every sample, including both endpoints, for the prescribed current, field and torque amplitude. It checks the prepared basin, finite data, sample times, grid, per-cell norm error below $10^{-5}$ and consistency of the prepared and final OVFs with the table.

| Case | Final mean $m_z$ | First zero crossing | Last ns mean $m_z$ | Last ns range of mean $m_z$ | Max norm error |
|---|---:|---:|---:|---:|---:|
| Default | −0.9953707 | 95.4 ps | −0.9953687 | $1.465\times10^{-5}$ | $1.42\times10^{-7}$ |
| Reversed current and initial state | +0.9953707 | 95.4 ps | +0.9953687 | $1.465\times10^{-5}$ | $1.41\times10^{-7}$ |
| Zero current | +0.9589084 | None | +0.9589084 | $1.40\times10^{-7}$ | $1.20\times10^{-7}$ |
| Stricter integrator | −0.9953704 | 95.4 ps | −0.9953687 | $1.465\times10^{-5}$ | $1.46\times10^{-7}$ |
| 64 × 64 mesh | −0.9953526 | 95.0 ps | −0.9953574 | $1.685\times10^{-5}$ | $1.43\times10^{-7}$ |

The first crossing uses linear interpolation between adjacent mean $m_z$ samples. Times are approximate because the nominal sampling interval is 5 ps. Final-nanosecond statistics use the arithmetic mean and range of samples from 12 through 13 ns, counting a repeated final timestamp once. The control must stay in its starting basin. The checker imposes no particular final sign on the driven cases.

All five trajectories passed (2,602 rows and 263 OVFs each). Every final cell in the default case had negative $m_z$, ranging from −0.999997 to −0.980696. The checker compares each last-nanosecond mean component within 0.02, requires matching crossing occurrence and compares first crossing times within 5%. The largest component difference was $6.71\times10^{-8}$ with the tighter integrator and $1.77\times10^{-4}$ with the finer mesh. Crossing times differed by 0.000060% and 0.414%, respectively, using the unrounded interpolated values. Both comparisons passed. These checks concern the chosen observables at this drive and mesh.

Negative checks rejected an absent or reversed equivalent current, a changed HM drive, an interrupted bias, a corrupted torque amplitude, an invalid timestamp and inconsistent final magnetization. The comparison also rejected identical inputs, coarser settings and simultaneous changes to different parameter groups. These checks used in-memory copies.

### Reproducing the DC results

Use new output directories. The commands below create these input copies and reproduce the checks from the project root. The [README](../README.md#custom-parameters) gives a complete reverse-current example.

| Input | Changes to `sot_pma_dmi.mx3` |
|---|---|
| `default.mx3` | None |
| `reverse.mx3` | `Jdc := -1.5e12` and `initialZ := -1.0` |
| `zero.mx3` | `Jdc := 0.0` |
| `tight.mx3` | `errorLimit := 1e-7` and `maxTimeStep := 0.5e-12` s |
| `mesh64.mx3` | `Nx := 64` and `Ny := 64` |

```bash
mkdir -p runs
trial=$(mktemp -d "$PWD/runs/dc.XXXXXX")
mkdir "$trial/inputs"
cp sot_pma_dmi.mx3 "$trial/inputs/default.mx3"
sed -e 's/^Jdc := 1.5e12/Jdc := -1.5e12/' -e 's/^initialZ := 1.0/initialZ := -1.0/' sot_pma_dmi.mx3 > "$trial/inputs/reverse.mx3"
sed 's/^Jdc := 1.5e12/Jdc := 0.0/' sot_pma_dmi.mx3 > "$trial/inputs/zero.mx3"
sed -e 's/^errorLimit := 1e-6/errorLimit := 1e-7/' -e 's/^maxTimeStep := 1e-12/maxTimeStep := 0.5e-12/' sot_pma_dmi.mx3 > "$trial/inputs/tight.mx3"
sed -e 's/^Nx := 32/Nx := 64/' -e 's/^Ny := 32/Ny := 64/' sot_pma_dmi.mx3 > "$trial/inputs/mesh64.mx3"
mumax3 -vet tests/static_edges.mx3 tests/sot_torque.mx3 "$trial"/inputs/*.mx3
mumax3 -http= -o "$trial/static" tests/static_edges.mx3
python3 tests/check_results.py static "$trial/static"
mumax3 -http= -o "$trial/torque" tests/sot_torque.mx3
python3 tests/check_results.py torque "$trial/torque"
for case_name in default reverse zero tight mesh64
do
    mumax3 -http= -o "$trial/$case_name" "$trial/inputs/$case_name.mx3" || break
    python3 tests/check_results.py trajectory "$trial/$case_name" "$trial/inputs/$case_name.mx3" || break
done
python3 tests/check_results.py compare "$trial/default" "$trial/tight"
python3 tests/check_results.py compare "$trial/default" "$trial/mesh64"
```

The worker ran the five device cases sequentially with `python3 -I -S` for the checks. The retained `dc/worker.log` records commands and exit codes. See `dc/<case>/checks.json` for measurements, `dc/*.compare.json` for convergence and `dc/source-hashes.json` for SHA-256 hashes of the input and test copies. Two interrupted attempts (`default/` and `default2/` outside `dc/`) ended with SIGTERM and are excluded. The original pulse results remain intact.

## Revision 1 — historical pulse validation

The measurements, figures, commands and approval record below are from 2026-12-06. They apply only to the pulse model. Its checker required an expected sign and used different current columns. Use the archived checker and inputs for those results, and the commands above for the current model.

Status: implementation and all approved validation stages complete (2026-12-06).

The user approved [specification revision 1](sot-pma-dmi-specification.md). The delivered model is Class 5 continuum micromagnetics with one fixed-length ferromagnetic order parameter per cell, using the explicit LLGS convention in the spintronic-methods reference. It prescribes HM charge current and includes damping-like SOT, interfacial DMI, exchange, intrinsic perpendicular anisotropy, and spatial demagnetization. It is a deterministic field-assisted numerical model, not an experimentally calibrated stack.

## Implementation and environment

- Entry point: [`sot_pma_dmi.mx3`](../sot_pma_dmi.mx3).
- MuMax3 3.12, commit `6e5c98bb`, Linux amd64, Go 1.22.4, CUDA build 12.9.
- NVIDIA GeForce RTX 5070 Ti Laptop GPU, 12226 MB reported by MuMax3, compute capability 12.0, CUDA driver API 13.1; `nvidia-smi` reports driver 591.76.
- Host: WSL Ubuntu 22.04.5, Intel Core Ultra 9 290HX Plus.
- No dependencies installed. Numerical result checks use Python 3 standard-library modules only.

The sandboxed CUDA probe and even `-vet` initially failed with `CUDA_ERROR_OPERATING_SYSTEM`. A narrow `/dev/dxg` permission request failed at the sandbox mount layer. The user then approved external GPU execution for the `mumax3` command prefix, and `mumax3 -test -http=` passed. This is an execution-environment issue, not a model change.

The first static invocation also revealed that MuMax3 does not create a missing `runs/` parent recursively. After `mkdir -p runs`, it ran successfully; the README includes that command. No simulation output was overwritten.

The input explicitly sets `GammaLL`, keeps `Pol=1` for MuMax3's nonzero-current guard, and disables both native STT contributions. The effective SOT amplitude uses the live quantity `J.Comp(0)`. The custom field preserves the Gilbert damping cross term and has no added energy term. `E_exch` includes DMI; `E_anis` differs from the specification's energy by the constant $K_uV=2.25\times10^{-18}$ J.

## Completed term-level checks

| Check | Measured result | Acceptance |
|---|---:|---|
| Syntax of main input and all five device variants | Passed | MuMax3 `-vet` exit 0 |
| DMI edge sign, $D=+0.5$ mJ/m² | Right-edge mean $m_x=-0.11284164$ | Negative for the initial +z state |
| DMI edge sign, $D=-0.5$ mJ/m² | Right-edge mean $m_x=+0.11284171$ | Positive |
| DMI reversal symmetry | Maximum component discrepancy $1.50\times10^{-7}$ | Below $10^{-4}$ |
| Static PMA and normalization | Minimum $m_z=0.988078$; max norm error $1.28\times10^{-7}$ | $m_z>0.95$; error below $10^{-5}$ |
| Zero-DMI, zero-bias static state | Maximum in-plane component magnitude 0 | Below $10^{-5}$ |
| SOT amplitude/sign and Gilbert cross term | Max relative torque error $1.34\times10^{-7}$ | Below $10^{-4}$ |
| Short physical integration step | Relative x/y rate error $1.09\times10^{-7}$ | Below $10^{-4}$ |

The analytical test turns off demagnetization and all conservative fields. It checks zero current, both current signs at $\mathbf m=+z$, and an oblique state. MuMax3's `torque` quantity is $\dot{\mathbf m}/\Gamma_{LL}$ in T; the short-step comparison multiplies by the explicitly set gyromagnetic ratio. At positive current, the initial measured rates are $\dot m_x=2.172943\times10^8$ s⁻¹ and $\dot m_y=-2.172943\times10^{10}$ s⁻¹, as required by the negative signed efficiency.

Exact commands for the completed term tests:

```bash
mkdir -p runs
mumax3 -vet sot_pma_dmi.mx3 tests/static_edges.mx3 tests/sot_torque.mx3
mumax3 -http= -o runs/static-edges-r1 tests/static_edges.mx3
python3 tests/check_results.py static runs/static-edges-r1
mumax3 -http= -o runs/sot-torque-r1 tests/sot_torque.mx3
python3 tests/check_results.py torque runs/sot-torque-r1
```

Raw outputs and `checks.json` reside in those run directories. An independent read-only verifier checked the approved equations and implementation, identified validation false-pass paths, and reviewed their corrections. Two negative checker tests confirmed rejection of a failed-run JSON and a comparison with changed current density. Agent agreement is supplementary; the analytical and numerical comparisons above supply the evidence.

## Device trajectories and convergence

Both switching polarities, mesh and integrator refinement, and the zero-current control pass. The zero-DMI control completes numerically but does not retain reversal; this physical outcome is recorded below. Exact input copies are retained in `runs/inputs/`; output directories are separate. Each trajectory must pass the initial-basin, current-timing, finite-output, per-cell norm, final-polarity, and final-nanosecond settling checks before it can participate in a convergence comparison.

| Completed case | Final mean $m_z$ | Approx. pulse-relative final sign-crossing delay | Last-nanosecond $m_z$ range | Max per-cell norm error |
|---|---:|---:|---:|---:|
| Default, 32 × 32 | −0.997498656 | 95.4 ps | $1.6947\times10^{-4}$ | $1.389\times10^{-7}$ |
| Reversed current and initial state | +0.997498658 | 95.4 ps | $1.6930\times10^{-4}$ | $1.355\times10^{-7}$ |
| Stricter integrator, 32 × 32 | −0.997498659 | 95.4 ps | $1.6950\times10^{-4}$ | $1.426\times10^{-7}$ |
| Refined mesh, 64 × 64 | −0.997492466 | 95.0 ps | $1.9513\times10^{-4}$ | $1.419\times10^{-7}$ |
| Zero current | +0.997493036 | No crossing | $1.8770\times10^{-4}$ | $1.196\times10^{-7}$ |
| Zero DMI, same pulse | +0.999924376 | No retained reversal | $1.9196\times10^{-4}$ | $1.534\times10^{-7}$ |

In the default run, all 1024 final cells are negative-z; their $m_z$ range is [−0.9999989, −0.9868819]. The checker inspected 267 OVFs and 2602 table rows. The zero-crossing delay is an observable of this 2 ns pulse, not a minimum successful pulse width or a general switching-speed claim.

The reverse case has all 1024 cells positive-z, with the same magnitudes of the extrema. It also passes the final settling and norm checks. Neither polarity needed a change to the approved current, pulse duration, or material parameters.

Integrator refinement passes: final mean $m_z$ differs by $2.39\times10^{-9}$ and pulse-relative switching delay by $1.41\times10^{-6}$ fraction (0.000141%). The comparison uses delay after current onset, rather than including the 1 ns waiting period; this is stricter than comparing absolute timestamps. The delay is linearly interpolated from the 5 ps nominal table samples. Very small differences between interpolated values do not establish physical timing accuracy below that sampling scale.

Mesh refinement also passes. With the same physical dimensions and 0.78125 × 0.78125 × 1.2 nm cells, all 4096 final cells are negative-z, with $m_z$ in [−0.9999999, −0.9855198]. Relative to the 32 × 32 result, the final mean differs by $6.19\times10^{-6}$ and the pulse-relative crossing delay by 0.410%, both within the predeclared bounds of 0.02 and 5%. The full 13 ns trajectory contains 267 OVFs and 2602 table rows; simulation and trajectory-check exit codes are both 0. The comparison result is retained in `runs/mesh64-r2/comparison.json`. This establishes the specified refinement check for the selected observables, not universal convergence for other devices or pulse settings.

The independent verifier also parsed the refined run's final OVF and time table directly, confirming every final-cell sign, the final mean and range, the settling range, the single sign crossing, and the comparison arithmetic. All scheduled GPU runs have finished.

The zero-current trajectory never crosses $m_z=0$, retains the initial +z basin, and finishes with every cell positive-z. It uses the same 13 ns protocol and bias removal as the switching runs, isolating the effect of the current pulse.

With the same pulse and assist field, the $D=0$ control first crosses $m_z=0$ about 89.7 ps after pulse onset. Its mean $m_z$ is −0.8210 at pulse-off, but it crosses back to positive at approximately 3.2356 ns (235.6 ps after pulse-off) and finishes positive at 13 ns. The $D=0.5$ mJ/m² case retains the negative state. This is one fixed-drive comparison; it does not determine a switching threshold or establish a general advantage of DMI.

The zero-DMI simulation exited successfully, but the worker's negative-final-state assertion correctly failed (`check_exit=1`). That original result is preserved in `runs/zero-dmi-r2/negative-target-check.json` and `runs/zero-dmi-r2.check.log`. A separate check with expected final sign +1 verifies the observed returned state, timing, normalization, and settling; it is stored in `checks.json` and `runs/zero-dmi-r2.returned-state-check.log`. Its `retained_reversal` remains false. This control is not counted as successful switching and is not used for convergence comparisons.

Execution interruptions are excluded from the results: the initially concurrent `tight-r1`, `zero-current-r1`, `zero-dmi-r1`, and `mesh64-r1` jobs were paused to reduce GPU contention, then exited with signal status 143 when resumed; pending SIGTERM was observed on the stopped processes. They did not finish and contain no passing trajectory result. The exact source of the termination signal was not established. A shell-background launch for `tight-r2` produced no simulation output and is also excluded. The remaining cases were restarted in fresh directories through a user-approved detached sequential worker, retaining per-case console/check logs and `remaining-validation-status.json` with exit codes. No physical inputs changed during these execution retries.

The unchanged candidate parameters are $J_{peak}=1.5\times10^{12}$ A/m², 2 ns pulse, $D=+0.5$ mJ/m², and $B_x=+0.1$ T. The full recorded protocol lasts 13 ns. The reverse case changes only the sign of current and initial magnetization; the zero-current and zero-DMI cases change only their named input. The mesh case changes only `Nx,Ny` to 64; the stricter integrator case changes only `MaxErr` to $10^{-7}$ and `MaxDt` to 0.5 ps.

The initial run's near-crossing snapshot at 1.100073 ns has $m_z\in[-0.8801,+0.7749]$ and 48.5% negative-z cells, demonstrating nonuniform reversal. This observation is not a claim that a particular domain-wall mechanism or DMI-dependent threshold has been quantitatively established.

| Prepared, 0 ns | During reversal, 1.100073 ns | Remanent state, 13 ns |
|---|---|---|
| ![Prepared magnetization](figures/prepared.png) | ![Nonuniform reversal](figures/m000022.png) | ![Reversed remanent magnetization](figures/final.png) |

These are native MuMax3-convert maps of $m_z$, with a fixed blue (−1), white (0), red (+1) scale, covering the same 50 × 50 nm device. They were rendered with `-png -comp z -color blue,white,red -min -1 -max 1 -resize 320x320x1`, from the default run's `prepared.ovf`, `m000022.ovf`, and `final.ovf`. The numerical checks use the original OVFs, not the resized images.

The initial checker rejected table gaps at protocol transitions. Inspection of MuMax3 3.12 `engine/table.go` and `engine/autosave.go` confirmed that explicit `TableSave()` calls advance the same counter as automatic saves. The observed gaps were 10.073 ps after pulse-on and 15.000/15.027 ps after pulse-off/bias-off. The checker now permits only these source-explained transition gaps (2 or 3 sampling periods plus one timestep); elsewhere it still requires one sampling period plus one timestep. This changes output verification, not the trajectory or physical acceptance criteria, and requires no simulation rerun.

## Reproduction and retained artifacts

The following are the simulation commands for the reported device runs. The directories already contain results; use fresh names when reproducing them. The detached worker invokes the same MuMax3 and checker commands sequentially; it does not alter the inputs.

```bash
mumax3 -http= -o runs/default-r1 runs/inputs/default.mx3
mumax3 -http= -o runs/reverse-r1 runs/inputs/reverse.mx3
mumax3 -http= -o runs/tight-r3 runs/inputs/tight.mx3
mumax3 -http= -o runs/zero-current-r2 runs/inputs/zero-current.mx3
mumax3 -http= -o runs/zero-dmi-r2 runs/inputs/zero-dmi.mx3
mumax3 -http= -o runs/mesh64-r2 runs/inputs/mesh64.mx3
```

Exact input variants are copies of the delivered script with only these replacements:

| Input file under `runs/inputs/` | Replacements |
|---|---|
| `default.mx3` | None |
| `reverse.mx3` | `Jpeak := -1.5e12`, `initialZ := -1.0` |
| `tight.mx3` | `errorLimit := 1e-7`, `maxTimeStep := 0.5e-12` |
| `zero-current.mx3` | `Jpeak := 0.0` |
| `zero-dmi.mx3` | `dmiD := 0.0` |
| `mesh64.mx3` | `Nx := 64`, `Ny := 64` |

Result checks are reproducible without rerunning the GPU simulations:

```bash
python3 tests/check_results.py trajectory runs/default-r1 runs/inputs/default.mx3 -1
python3 tests/check_results.py trajectory runs/reverse-r1 runs/inputs/reverse.mx3 1
python3 tests/check_results.py trajectory runs/tight-r3 runs/inputs/tight.mx3 -1
python3 tests/check_results.py trajectory runs/zero-current-r2 runs/inputs/zero-current.mx3 1
python3 tests/check_results.py trajectory runs/zero-dmi-r2 runs/inputs/zero-dmi.mx3 1
python3 tests/check_results.py trajectory runs/mesh64-r2 runs/inputs/mesh64.mx3 -1
python3 tests/check_results.py compare runs/default-r1 runs/tight-r3
python3 tests/check_results.py compare runs/default-r1 runs/mesh64-r2
```

The +1 target in the zero-DMI check characterizes its returned state. The original −1 target failed and is preserved separately as described above. Each completed run retains its input copy, table, spatial snapshots, logs, and JSON diagnostics. `runs/source-hashes.json` records SHA-256 digests of the input, focused tests, checker, and device input copies. Generated runs are ignored; the figures embedded here are retained documentation artifacts.

## Sources, evidence boundaries, and documentation

The complete equations, parameter provenance, evidence searches, and numbered references are preserved in [the approved specification](sot-pma-dmi-specification.md). In particular:

- Read `spintronic_methods.tex`, `sections/material_parameters.tex`, and `sections/llg_equation.tex`, Eq. `eq:ll-with-flt`, under `/mnt/d/Git_control/spintronic_methods`. These determined units and torque conventions; no files there were modified.
- Compared the ODE defaults/RHS/coefficient implementation, the local and GitHub compact-model source, and the authorized older `nosave_relaxm/ipMTJ.mx3` file. The compact README's negative efficiency was selected explicitly despite the Verilog-A default's positive sign.
- Consulted the reviewed EE237 Week 13 summary and applicable slide text for wall scales and DMI/chirality conventions. Checked the paper catalog and `papers.jsonl`; the Zhang–Xu–Zhu 2024 paper's linked OneDrive artifacts were outside the separately authorized paper-library boundary and were not read. Its online abstract was consulted, not used to substantiate inaccessible parameter tables.
- Consulted the online full Methods of Minyi Dai and Jia-Mian Hu, [npj Computational Materials **6**, 78 (2020)](https://www.nature.com/articles/s41524-020-0347-0), and the abstract of Stanislas Rohart and André Thiaville, [Physical Review B **88**, 184422 (2013)](https://journals.aps.org/prb/abstract/10.1103/PhysRevB.88.184422). The latter's full text was unavailable through the web tool.
- Checked MuMax3 3.12 API/source for DMI boundaries, the native torque operator, units, and energy bookkeeping. Software references are recorded in each run's `references.bib`.

**REFERENCE MISSING:** experimental calibration of the combined material set, exact fabricated square geometry, and the selected DMI magnitude/chirality and effective torque efficiency for that exact stack. These remain approved exploratory inputs. No field-free or room-temperature switching claim is made; thermal noise, heating, Oersted fields, FLT, grains, and current shunting are absent.

Documentation impact: README contains parameter definitions, signs, copyable default/custom run commands, output interpretation, and verified results; this report and the approved specification retain the scientific evidence and validation record. All four approved implementation/verification stages are complete, and the root plan is closed with links to these records. CHANGELOG records the resulting behavior. Parent-workspace documentation and all reference projects were left unchanged by this task; concurrent additions to the local development reference and agent guidance were preserved.
