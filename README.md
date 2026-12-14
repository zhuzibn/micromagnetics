# DC-driven spin–orbit torque with interfacial DMI

[`sot_pma_dmi.mx3`](sot_pma_dmi.mx3) models a perpendicular ferromagnetic free layer under a constant heavy-metal (HM) charge current and in-plane assist field. MuMax3's native Slonczewski torque represents damping-like SOT. The model includes exchange, anisotropy, interfacial DMI and spatial demagnetization.

This is a deterministic, field-assisted micromagnetic starting model assembled from the user's macrospin, compact-model, and older MuMax inputs. It is not a calibrated experimental material stack. In particular, the proposed DMI magnitude and sign have no measurement for this exact stack.

## Parameters

All editable inputs are at the beginning of the script. SI units are used throughout.

| Input | Default | Origin or interpretation |
|---|---:|---|
| Free-layer dimensions | 50 × 50 × 1.2 nm | Compact model; square numerical device |
| Mesh | 32 × 32 × 1 | 1.5625 × 1.5625 × 1.2 nm cells |
| `Ms0` → `Msat` | 1 MA/m | Both requested repositories; 1000 emu/cm³ |
| `Bk` → `Ku1` | 1.5 T → 750 kJ/m³ | Compact model's intrinsic anisotropy field |
| `exchangeA` → `Aex` | 13 pJ/m | Older user-provided MuMax script |
| `dmiD` → `Dind` | +0.5 mJ/m² | Approved exploratory interfacial DMI |
| `damping` | 0.01 | Both requested repositories |
| `thetaDL` | −0.30 | Signed effective torque efficiency; compact README convention |
| Reference spin polarization | +y | Fixed. The sign comes from `thetaDL*Jdc`. |
| `biasX` | +0.100 T | In-plane assist field |
| `Jdc` | +1.5 × 10¹² A/m² | Conventional HM charge-current density along +x |
| `initialZ` | +1 | Prepare the +z PMA basin |
| `dcTime` | 13 ns | Observation time under DC drive |
| Temperature | 0 K | No thermal noise |
| [Gyromagnetic ratio](#gyromagnetic-ratio-gammall) | 1.760859644 × 10¹¹ rad/(s T) | Explicit compact-model value |
| [Solver](#adaptive-rk45) | Adaptive RK45 | `MaxErr=1e-6`, `MaxDt=1 ps` |

The script relaxes the magnetization at zero current with the bias applied. At $t=0$ it sets the DC current and starts a single `Run(dcTime)`. Both current and bias remain on through the final sample. The last state describes the driven device. This protocol does not measure remanence.

The 1.5 T input is **intrinsic anisotropy**, so

$$
K_u=\frac12 M_s B_k=7.5\times10^5\ \mathrm{J/m^3}.
$$

MuMax3 calculates demagnetization separately. Do not replace `Ku1` with a demagnetization-subtracted effective anisotropy. The infinite-film estimates are $K_{eff}=121.68$ kJ/m³, exchange length 4.55 nm, and wall-width parameter 10.34 nm; the finite-device field is spatially nonuniform.

### Gyromagnetic ratio (`GammaLL`)

Setting `GammaLL` is optional. [MuMax3 3.12](https://github.com/mumax/3/blob/v3.12/engine/torque.go#L24) defaults to `1.7595e11` rad/(s T). The input sets `GammaLL = 1.760859644e11` to match the compact model, about **0.0773% higher**. In this 0 K model with constant current and bias, $\gamma$ scales every term in the magnetization rate. Omitting the assignment would slow the dynamics slightly while leaving the equilibrium orientations unchanged.

Keep the explicit value when comparing switching times across models. If you change it project-wide, update the [torque test](tests/sot_torque.mx3), [static test](tests/static_edges.mx3) and [rate checker](tests/check_results.py) together. The checker multiplies MuMax3's `torque` in tesla by the hard-coded $\gamma$ to predict $\dot{\mathbf m}$ in s⁻¹.

### Adaptive RK45

The current is constant, but the magnetization can precess and reverse rapidly before settling. For `Run(dcTime)`, `SetSolver(5)` selects [Dormand–Prince RK45](https://github.com/mumax/3/blob/v3.12/engine/rk45dp.go), MuMax3's default. It compares fourth- and fifth-order estimates to control the local error. With `FixDt = 0`, the solver can retry a step at a smaller timestep or take larger steps when the motion allows.

- `MaxErr = errorLimit` sets the tolerance per step to `1e-6`. It gives no bound on the error accumulated over 13 ns.
- `MaxDt = maxTimeStep` caps the integration step at 1 ps. The table and snapshot intervals of 5 ps and 50 ps control output separately.

In the [DC convergence check](docs/sot-pma-dmi-validation.md#dc-device-results), tightening `MaxErr` to `1e-7` and halving `MaxDt` to 0.5 ps gave the same approximate first zero crossing of mean $m_z$ (95.4 ps). The mean magnetization components over the last nanosecond differed by at most $6.71\times10^{-8}$. This supports the chosen settings for these observables. Solver speeds were not compared.

The [MuMax3 3.12 API](https://mumax.github.io/api.html) lists the following options. The initial `Relax()` uses RK23 internally with precession disabled and leaves the simulation clock unchanged.

| `SetSolver` argument | Method | When to use it |
|---|---|---|
| `1` | Euler | Mainly for debugging. Requires a fixed timestep. |
| `2` | Heun | Low memory use. Supports adaptive steps or small fixed steps. |
| `3` | RK23 (Bogacki–Shampine) | Often efficient near equilibrium and uses less memory than RK45. |
| `4` | Classical RK4 | Useful for fixed steps. Check convergence by reducing `FixDt`. |
| `5` | RK45 (Dormand–Prince) | General choice for precession and switching at 0 K. |
| `6` | RK56 (Fehlberg) | Higher order, usually no faster than RK45. |
| `-1` | [Backward Euler](https://github.com/mumax/3/blob/v3.12/engine/backwardeuler.go) | Specialized option. MuMax3 3.12 evaluates the torque at the midpoint in time and requires `FixDt > 0`. |

## Run

Requires MuMax3 and a compatible NVIDIA CUDA GPU. The script was developed with MuMax3 3.12 / CUDA 12.9. It needs no Python packages. The optional numerical checks use only the Python 3 standard library.

From this directory in Bash/WSL, keep each exact input and its output together:

```bash
mkdir -p runs
run_root=$(mktemp -d "$PWD/runs/sot.XXXXXX")
cp sot_pma_dmi.mx3 "$run_root/input.mx3"
mumax3 -vet "$run_root/input.mx3"
mumax3 -http= -o "$run_root/output" "$run_root/input.mx3"
python3 tests/check_results.py trajectory "$run_root/output" "$run_root/input.mx3"
```

Use a fresh output directory. Do not use MuMax3's `-f` option on saved results. The `runs` parent must exist before MuMax3 is launched. For a Windows MuMax3 installation, the same `.mx3` input works with an unused `-o` destination passed to `mumax3.exe`.

## Custom parameters

Copy the script and edit its parameter block. To reverse both the DC drive and the initial magnetization, change these two lines.

```go
Jdc := -1.5e12              // A/m^2, conventional current along -x
initialZ := -1.0            // start in the -z basin
```

Complete Bash/WSL example:

```bash
mkdir -p runs
run_root=$(mktemp -d "$PWD/runs/reverse.XXXXXX")
sed -e 's/^Jdc := 1.5e12/Jdc := -1.5e12/' \
    -e 's/^initialZ := 1.0/initialZ := -1.0/' \
    sot_pma_dmi.mx3 > "$run_root/input.mx3"
mumax3 -vet "$run_root/input.mx3"
mumax3 -http= -o "$run_root/output" "$run_root/input.mx3"
python3 tests/check_results.py trajectory "$run_root/output" "$run_root/input.mx3"
```

Set `Jdc := 0.0` for the undriven control. Keep `Ms0`, dimensions, exchange and times positive. `Nx` and `Ny` must be positive integers. `initialZ` is ±1. `Jdc`, `thetaDL`, `biasX` and `dmiD` are signed. Changing `tF` updates both the mesh thickness and `FreeLayerThickness`. Keeping `Bk` fixed assumes constant intrinsic anisotropy. Changes to the material, device or drive require fresh validation.

## Torque and DMI conventions

### LLGS equation with DLT and FLT

For each cell, $\mathbf m$ is the unit magnetization and $\boldsymbol\sigma$ is the unit spin polarization. The damping-like torque (DLT) and field-like torque (FLT) have signed amplitudes $\tau_D$ and $\tau_F$ in tesla, the same units as the effective field $\mathbf B_{\rm eff}$. With Gilbert damping $\alpha$ and positive gyromagnetic ratio $\gamma$, the Landau–Lifshitz–Gilbert–Slonczewski equation is

$$
\begin{aligned}
\dot{\mathbf m}
={}&-\gamma\,\mathbf m\times\mathbf B_{\rm eff}
 +\alpha\,\mathbf m\times\dot{\mathbf m}\\
&-\gamma\tau_D\,\mathbf m\times(\mathbf m\times\boldsymbol\sigma)
 +\gamma\tau_F\,\mathbf m\times\boldsymbol\sigma.
\end{aligned}
$$

Solving for $\dot{\mathbf m}$ shows how Gilbert damping mixes the two torque components.

$$
\begin{aligned}
\frac{1+\alpha^2}{\gamma}\dot{\mathbf m}
={}&-\mathbf m\times\mathbf B_{\rm eff}
 -\alpha\,\mathbf m\times(\mathbf m\times\mathbf B_{\rm eff})\\
&-(\tau_D-\alpha\tau_F)\,\mathbf m\times(\mathbf m\times\boldsymbol\sigma)\\
&+(\tau_F+\alpha\tau_D)\,\mathbf m\times\boldsymbol\sigma.
\end{aligned}
$$

Even when $\tau_F=0$, damping produces the term $\alpha\tau_D\,\mathbf m\times\boldsymbol\sigma$. Its presence alone does not imply an independent FLT. The [transcription of `eq2eq28.jpg`](docs/eq2eq28.md) derives both cross terms and shows why the first numerator in Eq. (28) of the MuMax3 paper should contain $\epsilon+\alpha\epsilon'$.

### Native Slonczewski mapping

Set the physical current with `Jdc`. MuMax3 receives an equivalent spin current in charge-current units along $z$. The spin polarization is fixed at $\boldsymbol\sigma=+\hat y$ by `FixedLayer`. With `FixedLayerPosition=FIXEDLAYER_TOP`, `Lambda=1` and `Pol=1`, the Slonczewski efficiency is $\epsilon=1/2$ for all magnetization directions.

$$
J_z=\theta_{DL}J_{\rm dc},\qquad
\tau_D=\frac{\hbar J_z}{2eM_st_F}.
$$

The Slonczewski convention pairs $\epsilon'$ (`EpsilonPrime`) with $\boldsymbol\sigma\times\mathbf m$. The Gilbert equation above uses the opposite order, $\mathbf m\times\boldsymbol\sigma$. For a nonzero DLT, the signed FLT/DLT ratio therefore satisfies

$$
\beta_{\rm SOT}=\frac{\tau_F}{\tau_D}=-\frac{\epsilon'}{\epsilon},
\qquad \epsilon'=-\frac{\beta_{\rm SOT}}{2}.
$$

The [DC input](sot_pma_dmi.mx3) uses `EpsilonPrime=0`, so $\tau_F=0$. The default equivalent current is $-4.5\times10^{11}$ A/m², giving $\tau_D=-0.123415$ T.

Zhang–Li torque is disabled. The Slonczewski term supplies the full SOT, so adding the old custom field would double count it. For a 55 nm wide, 4 nm thick HM channel, `Jdc` corresponds to 330 µA. The [specification](docs/sot-pma-dmi-specification.md#native-slonczewski-mapping) records a single-cell check of the sign using nonzero `EpsilonPrime`.

The compact-model README specifies −0.3, whereas its current Verilog-A source specifies +0.3. This script deliberately adopts the README's negative sign, +y reference polarization, and +x assist field. A material's spin Hall sign should not be transferred independently of the layer-normal, current, and torque conventions.

### Interfacial DMI

`Dind` is the interfacial coefficient in J/m², with energy density

$$
w_D=D[m_z\nabla_\parallel\cdot\mathbf m_\parallel-
\mathbf m_\parallel\cdot\nabla_\parallel m_z].
$$

It is not an atomic bond energy or an interface-integrated coefficient in J/m. `OpenBC=false` preserves MuMax3's natural exchange/DMI edge extrapolation. `SetPBC(0,0,0)` makes this a finite device; those settings serve different purposes.

## Outputs and validation

- `table.txt` records actual times, mean magnetization, `J_HM_x` (physical current density), `Jx=Jy=0` and `Jz` (equivalent current density), applied field, `tau_DL` in T, conservative energies and maximum neighboring-cell angle. Samples are nominally 5 ps apart. An explicit final save can repeat the final timestamp.
- `m*.ovf`: spatial magnetization at nominal 50 ps intervals in OVF2 binary format.
- `prepared.ovf` contains the relaxed initial magnetization. `final.ovf` contains the state at `dcTime` under drive. OVF headers record actual times.
- `log.txt` and `references.bib` record MuMax3 runtime information, executed commands and software citations.
- `checks.json` reports the first zero crossing of mean $m_z$ if present, final mean magnetization, component means and ranges over the last nanosecond, and per-cell norm error. The checker verifies the waveform and state data without requiring a particular driven polarity. Check its exit status.

`E_exch` includes DMI. `E_anis` uses $-K_um_z^2$, differing from $K_u(1-m_z^2)$ by a constant $K_uV=2.25\times10^{-18}$ J for this device. Native SOT acts directly on the dynamics and contributes to neither `B_eff` nor `E_total`.

When migrating from the pulse input, replace `Jpeak` with `Jdc` and the four stage times with `dcTime`. Read `J_HM_x` in place of the old `Jx`. The trajectory checker now takes only the run directory and input path. Pulse-transition snapshots and retention diagnostics are retired.

Under continuous drive, the default and reverse runs reached mean $m_z=-0.99537$ and $+0.99537$ at 13 ns, respectively. The zero-current control stayed in its initial basin. See the [DC validation report](docs/sot-pma-dmi-validation.md) for the checks, convergence results and limitations.

## Sources and scope

See the [micromagnetics development reference](docs/micromagnetics-reference.md)
for a slide-cited comparison of the reviewed presentation's parameter examples
with this model, MuMax setup notes, and unresolved source issues. Current
defaults remain in the input and parameter table above; measured results and
pending checks are recorded in the validation report.

For agent-assisted development, [AGENTS.md](AGENTS.md) defines required reading,
source roles, and the workflow for verifying and adopting source material.

Parameter provenance: [ODE defaults](../ODE_LLG_integral/default_params.m), [ODE field and torque coefficients](../ODE_LLG_integral/field_eta.m), [compact-model README](https://github.com/zhuzibn/SOT_STT_compact_model/blob/main/README.md), and [Verilog-A source](https://github.com/zhuzibn/SOT_STT_compact_model/blob/main/STT_SOT_COSMAL.va). Exchange was retained from the user-specified `nosave_relaxm/ipMTJ.mx3`; its voltage-driven STT extensions were not reused.

The equation convention follows [the spintronic-methods LLGS reference](../../spintronic_methods/sections/llg_equation.tex), Eq. `eq:ll-with-flt`. Continuum DMI and SOT methodology is supported by [Dai and Hu, npj Computational Materials 6, 78 (2020)](https://www.nature.com/articles/s41524-020-0347-0); that paper's specific field-free regime is not reproduced here. Detailed references and the local knowledge-base search limitations are retained in the validation report.

Thermal noise, Joule heating, Oersted fields, field-like torque, grains, roughness, and current shunting are omitted. Numerical reversal at 0 K does not establish a room-temperature switching probability or a measured threshold.

This project has an independent public repository at
[zhuzibn/micromagnetics](https://github.com/zhuzibn/micromagnetics).
Generated run outputs remain local and are ignored by Git. Links to sibling
projects and private presentation records describe local provenance; those
sources are not included in this repository and require separate access.
