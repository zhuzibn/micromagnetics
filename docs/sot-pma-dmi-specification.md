# Approved specification for SOT with interfacial DMI

## Revision 2 — continuous DC drive

Approved on 2026-12-14. The current [MuMax3 input](../sot_pma_dmi.mx3) keeps the revision 1 [geometry and boundaries](#state-variables-geometry-and-boundaries), [conservative energy](#hamiltonian), [field derivation](#effective-fields-and-units-check), material constants, polarization, solver and temperature. This revision supersedes the earlier torque implementation, pulse schedule, current columns and retention criteria. The original [parameter evidence](#parameters-and-evidence) and calibration limits still apply.

### Native Slonczewski mapping

Use the explicit [LLGS equation](../../../spintronic_methods/sections/llg_equation.tex), `eq:ll-with-flt`, with $\tau_F=0$. The drive is a prescribed conventional charge-current density $J_{\rm dc}$ along $x$. Set `FixedLayer` to $\mathbf p=+\hat y$, `FixedLayerPosition=FIXEDLAYER_TOP`, `FreeLayerThickness=tF`, `Lambda=1`, `Pol=1` and `EpsilonPrime=0`. From Eqs. (28)–(30) of [6],

$$
\epsilon=\frac{P\Lambda^2}{(\Lambda^2+1)+(\Lambda^2-1)\mathbf m\cdot\mathbf p}=\frac12,
\qquad
J_z=\theta_{DL}J_{\rm dc},\qquad
\tau_D=\frac{\hbar J_z\epsilon}{e M_s t_F}.
$$

Since $\mathbf m\times(\mathbf p\times\mathbf m)=-\mathbf m\times(\mathbf m\times\mathbf p)$, the native torque supplies precisely the following term for this normalization:

$$
\dot{\mathbf m}_{\rm SOT}=
\frac{\gamma\tau_D}{1+\alpha^2}
\left[-\mathbf m\times(\mathbf m\times\mathbf p)+\alpha\mathbf m\times\mathbf p\right].
$$

The conventional HM current density is $+1.5\times10^{12}$ A/m² by default. The signed efficiency $-0.30$ enters once, giving an equivalent $J_z=-4.5\times10^{11}$ A/m² and $\tau_D=-0.123415$ T. The fixed layer sets a reference direction only. No physical perpendicular charge transport or second magnetic layer is modeled. Disable Zhang–Li torque and omit the custom field. SOT no longer enters `B_eff` and still has no energy term.

**Sign in Eq. (28).** In the $\mathbf m\times(\mathbf p\times\mathbf m)$ basis the paper prints $\epsilon-\alpha\epsilon'$. Writing the second vector as $-\mathbf m\times\mathbf p=\mathbf p\times\mathbf m$ and resolving the Gilbert term gives $\epsilon+\alpha\epsilon'$ for the first coefficient and $\epsilon'-\alpha\epsilon$ for the second. The user's PDF annotation and handwritten derivation [6] flag this correction. An independent MuMax3 3.12 check at $\mathbf m=+\hat z$, $\alpha=0.01$, $\epsilon'=0.1$ and the default $J_z$ gave `torquey` $-0.12364921$ T, matching the plus sign. The printed minus sign predicts $-0.12315560$ T. The production value $\epsilon'=0$ makes this discrepancy immaterial.

### Drive and observables

Relax at zero current with $B_x=+0.100$ T and save `prepared.ovf`. Start the recorded clock at zero, apply `J=vector(0,0,thetaDL*Jdc)` and integrate once for `dcTime=13e-9` s. Keep both drive and field through `final.ovf`. Record the physical `J_HM_x`, equivalent `Jz`, zero `Jx,Jy` and signed `tau_DL` from `Jz`. Keep nominal 5 ps table and 50 ps spatial sampling. The first zero crossing and the last nanosecond of the driven response replace the earlier post-pulse observables. See the [DC validation report](sot-pma-dmi-validation.md) for acceptance criteria and results.

## Revision 1 — historical pulse model

Approved on 2026-12-06. The following sections preserve the earlier design and evidence. Their implementation steps and approval questions apply only to that revision.

## Goal and Success Criteria

Create `sot_pma_dmi.mx3` for standard MuMax3: prescribe heavy-metal charge-current density, switch a perpendicular ferromagnetic free layer through SOT, and retain interfacial DMI and spatial demagnetization. Provide an editable parameter block, run instructions, and a validation report.

Success: the script passes MuMax3 syntax checking; analytical torque tests establish its amplitude and sign; the zero-current state is stable; opposite current polarities produce the corresponding opposite remanent states; mesh and timestep refinement preserve the result. A passing syntax check alone does not establish switching. The proposed drive is a candidate until tested.

Work stays in this initially empty folder. It has no independent Git repository; Git currently resolves to the parent workspace documentation repository, whose ignore rules exclude this folder. Preserve the existing parent README and quality-matrix edits. No Git initialization, staging, commit, push, dependency installation, or changes to the source projects are planned.

## Model Classification and Equation Family

**Class 5: continuum micromagnetics**, with one ferromagnetic order parameter per finite-difference cell, fixed-length LLGS, and no atomic basis or magnetic sublattice construction. This is the explicit interpretation of the user's MuMax3 request, submitted for approval under the skill's Class 5 clarification requirement. The continuum treatment, exchange, anisotropy, demagnetization, interfacial DMI, and SOT follow the model family in [1, Methods].

State: $\mathbf m(\mathbf r,t)=\mathbf M/M_s$, $|\mathbf m|=1$. Input: prescribed $J_c(t)$ in A/m² and applied flux density in T. Outputs: time, averaged magnetization, current, conservative energies, and spatial magnetization. Electronic transport, interface transparency, and electronic structure enter only through an effective signed torque efficiency; they are not solved.

## Existing Behavior and Reference Implementations

Read-only sources inspected:

- [ODE defaults](../../ODE_LLG_integral/default_params.m), [field calculation](../../ODE_LLG_integral/field_eta.m), [LLGS RHS](../../ODE_LLG_integral/LLG_solver.m), and its `AGENTS.md` and `README.md`. Defaults: $M_s=10^6$ A/m, $\alpha=0.01$, $50\times50\times0.6$ nm, intrinsic $B_k=2.0106$ T, SOT efficiency $+0.2$, SOT disabled. The active torque formula omits the commented spin-diffusion factor.
- [Compact-model README](https://github.com/zhuzibn/SOT_STT_compact_model/blob/main/README.md) and [Verilog-A source](https://github.com/zhuzibn/SOT_STT_compact_model/blob/main/STT_SOT_COSMAL.va), also inspected locally. The fetched Verilog-A blob SHA is `27c3fea4d9e61d4c3ccacea79035a0b4124db608`. Values: $M_s=10^6$ A/m, $\alpha=0.01$, $50\times50\times1.2$ nm, intrinsic $B_k=1.5$ T, no field-like SOT. **Sign conflict:** README says $\theta_{SH}=-0.3$; source line 53 says $+0.3$. The README verification uses $B_x=-0.1$ T and $J_c=9.09\times10^{11}$ A/m², but is not an unambiguous signed baseline for the present script.
- User-authorized old script: `C:\Users\zzf-m\OneDrive\code_softwares\mumax3\save_relaxm\nosave_relaxm\ipMTJ.mx3`. It uses a 120 nm disk, 1 nm thickness, $A=13$ pJ/m, $\alpha=0.025$, $M_s=1.58/\mu_0$ A/m, and $K_u=2.245\times10^5+1.286\times10^{-3}/t_F$ J/m³. Its `Vint1`, `DisableVoltageInt1`, and related variables are custom voltage-driven STT extensions. It contains neither SOT nor DMI; those extensions will not be transferred.
- [Spintronic methods](../../../spintronic_methods/spintronic_methods.tex), its `AGENTS.md` and `README.md`, `sections/material_parameters.tex`, and `sections/llg_equation.tex`: flux-density units, Eq. `eq:llg-gilbert`, Eq. `eq:ll-with-flt`, and the torque-amplitude definition govern the sign and damping conventions. The methods table gives $\alpha=0.02$ for a different cited model; the proposal deliberately retains the two requested repositories' $0.01$.

These repository values document implementations, not a jointly measured material stack. The compact-model thickness and anisotropy are selected together; the ODE default thickness and anisotropy are not silently mixed into them.

## State Variables, Geometry, and Boundaries

Proposed numerical device: a rectangular $50\times50\times1.2$ nm free layer, preserving the compact-model dimensions. Use $32\times32\times1$ cells, hence $1.5625\times1.5625\times1.2$ nm cells. A $64\times64\times1$ refinement retains the physical dimensions. The square is a modeling choice; exact fabricated shape is **REFERENCE MISSING**. Approval selects this numerical device, not an experimental geometry claim.

Axes: conventional charge current along $+x$, film normal $+z$, fixed reference polarization $\boldsymbol\sigma=+\hat y$, with the current sign and signed efficiency carried only by scalar $\tau_D$. No periodic replicas: `SetPBC(0,0,0)`. Use natural exchange/DMI edge conditions, consistent with [1, Methods; 2]:

$$
\partial_n\mathbf m=\frac{D}{2A}\big[(\mathbf n\times\hat z)\times\mathbf m\big].
$$

MuMax3's `OpenBC=false` retains its DMI boundary extrapolation; despite its name, `OpenBC=true` skips that edge contribution. This mapping was checked against [5, `cuda/dmi.cu`, v3.12]. Magnetostatics uses the finite device, not the macrospin demagnetization tensor. Atomic structure and pair tables: not applicable.

## Hamiltonian

Total conservative energy, integrated over the magnetic volume, is

$$
E=\int_V\left[A|\nabla\mathbf m|^2+K_u(1-m_z^2)
+D\{m_z\nabla_\parallel\cdot\mathbf m_\parallel-\mathbf m_\parallel\cdot\nabla_\parallel m_z\}
-M_s\mathbf B_{ext}\cdot\mathbf m-\frac12M_s\mathbf B_d\cdot\mathbf m\right]dV.
$$

Each integrand term is J/m³. The demagnetization factor $1/2$ avoids counting its self-interaction twice. $A$ is J/m, $K_u$ J/m³, and `Dind` is $D$ in J/m². This continuum energy gives the fields used in [1, Methods]; its DMI sign agrees with the inspected MuMax3 kernel [5]. SOT is nonconservative and is not assigned an energy term. No bulk DMI, cubic anisotropy, interlayer coupling, STT, or thermal energy term is included.

## Parameters and Evidence

The combined set is a **proposed numerical model**, not a measured W/CoFeB/MgO sample. “Implementation-sourced” below means the exact sample-specific material value is **REFERENCE MISSING**; it is retained from the user-requested code only with approval. Searches covered the local paper index/catalog, relevant presentation notes, and online journal evidence [1–4]. Those sources support the model family but do not establish this exact combined stack.

| Parameter | Proposed value | Meaning, source, and evidence status |
|---|---:|---|
| `Msat` | $1.0\times10^6$ A/m | Both requested repositories; $1000$ emu/cm³ converted by $\times1000$. Implementation-sourced. |
| `alpha` | $0.01$ | Both requested repositories; implementation-sourced. |
| $t_F$ | $1.2$ nm | Compact model; implementation-sourced. |
| $L_x,L_y$ | $50,50$ nm | Compact model; proposed square footprint. |
| `Ku1` | $7.5\times10^5$ J/m³ | Derived from compact-model intrinsic $B_k=1.5$ T via $K_u=M_sB_k/2$. Implementation-sourced; field definition verified from its code. |
| `AnisU` | $(0,0,1)$ | Requested PMA, consistent with [1, Methods]. |
| `Aex` | $13\times10^{-12}$ J/m | Old user-provided MuMax script. Implementation-sourced; not determined by a macrospin solver. |
| `Dind` | $+0.5\times10^{-3}$ J/m² | New exploratory input; **REFERENCE MISSING for this exact stack, value, and chirality**. Interfacial form and edge behavior are supported by [1–3]. Controls: $D=0$ and $-D$. |
| Effective signed $\theta_{DL}$ | $-0.30$ | Choose compact README convention, overriding the source's conflicting $+0.30$. Effective efficiency; no additional diffusion or transparency factor. Exact stack calibration: **REFERENCE MISSING**. |
| $\beta=\tau_F/\tau_D$ | $0$ | Damping-like SOT only, matching both reference defaults. Zero FLT is an intentional baseline assumption, not a material measurement. |
| $\boldsymbol\sigma$ | $(0,1,0)$ | Fixed reference axis from both repositories; the efficiency/current sign must not also be put into this vector. |
| $B_x$ | $+0.100$ T | Proposed assist field, same magnitude as compact verification. Positive sign chosen explicitly with negative efficiency and initial $+z$. Polarity must be verified. |
| $J_{peak}$ | $+1.5\times10^{12}$ A/m² | Proposed HM charge-current pulse; not a known threshold. If needed, test $0.5$–$2.0\times10^{12}$ A/m² in $0.25\times10^{12}$ steps. |
| Pulse duration | $2$ ns | Proposed rectangular pulse; permitted candidate durations $1,2,5$ ns if needed to locate a stable example. No guaranteed switching time. |
| `Temp` | $0$ K | Deterministic first test, like compact model; no RNG or switching-probability claim. |
| $\gamma$ | $1.760859644\times10^{11}$ rad/(s T) | Compact-model convention; set explicitly if supported by installed MuMax3, otherwise report its actual default and mismatch. |
| Mesh | $32\times32\times1$ | Numerical choice; refine to $64\times64\times1$. |
| Solver | RK45 (`SetSolver(5)`) | MuMax3 numerical choice [5]; adaptive, `MaxErr=1e-6`, `MaxDt=1e-12` s. Verify with `MaxErr=1e-7`, `MaxDt=0.5e-12` s. |
| Output cadence | table 5 ps; magnetization 50 ps | Numerical output choices; explicit snapshots at all protocol transitions. |

Heavy-metal dimensions are only needed to convert current density to current: using the compact model's $55$ nm width and $4$ nm thickness, $I=J_cw_{HM}t_{HM}=330$ µA at the candidate peak. No voltage, resistance, TMR, or spin-dependent circuit feedback is needed. The HM itself is not meshed as a magnet.

Sanity estimates, derived from the proposed values (infinite-film approximations, not finite-device switching predictions):

$$
K_{eff}=K_u-\frac12\mu_0M_s^2=1.2168\times10^5\ {\rm J/m^3},\qquad B_{k,eff}=0.24336\ {\rm T}.
$$

$$
\ell_{ex}=\sqrt{\frac{2A}{\mu_0M_s^2}}=4.55\ {\rm nm},\qquad
\Delta=\sqrt{\frac{A}{K_{eff}}}=10.34\ {\rm nm}.
$$

The exchange-length criterion follows [1, Methods]; the wall-width scale follows [3, slides 5–7] with effective anisotropy. The thin-film wall estimate $\sigma_{DW}=4\sqrt{AK_{eff}}-\pi|D|$ gives $D_c=4\sqrt{AK_{eff}}/\pi=1.60$ mJ/m² (derived by integrating the stated energy over a favorable-chirality 180° wall). Thus $|D|/D_c\simeq0.31$: a moderate exploratory DMI, not a guarantee against finite-device textures. The compact tensor gives a different $B_{k,eff}\simeq0.372$ T; MuMax3 must determine the spatial demagnetization rather than assume either estimate.

## Effective Fields and Units Check

Use the functional derivative convention $\mathbf B_c=-M_s^{-1}\delta E/\delta\mathbf m$, giving

$$
\mathbf B_{ex}=\frac{2A}{M_s}\nabla^2\mathbf m,\qquad
\mathbf B_{an}=\frac{2K_u}{M_s}m_z\hat z,
$$

$$
\mathbf B_{DMI}=\frac{2D}{M_s}(\partial_xm_z,\partial_ym_z,-\partial_xm_x-\partial_ym_y),\qquad
\mathbf B_c=\mathbf B_{ex}+\mathbf B_{an}+\mathbf B_{DMI}+\mathbf B_d+\mathbf B_{ext}.
$$

These are the flux-density equivalents of [1, Methods]. The derivatives of exchange, anisotropy, and DMI respectively introduce factors $2A$, $2K_u$, and $2D$; integration by parts supplies the stated natural edge condition. All fields are T: for example, $D\partial_x/M_s$ has units $({\rm J/m^2})({\rm m^{-1}})/({\rm A/m})={\rm T}$. No extra $\mu_0$ is inserted. **Do not put $K_{eff}$ into `Ku1` while retaining demagnetization**, which would subtract the shape contribution twice.

## Dynamical Equation and Nonconservative Torques

Adopt the requested repositories' explicit LLGS convention, as recorded in `sections/llg_equation.tex`, Eq. `eq:ll-with-flt`:

$$
\dot{\mathbf m}=\frac{\gamma}{1+\alpha^2}\left[-\mathbf m\times\mathbf B_c-\alpha\mathbf m\times(\mathbf m\times\mathbf B_c)
-\tau_D\mathbf m\times(\mathbf m\times\boldsymbol\sigma)+\alpha\tau_D\mathbf m\times\boldsymbol\sigma
+\tau_F\mathbf m\times\boldsymbol\sigma+\alpha\tau_F\mathbf m\times(\mathbf m\times\boldsymbol\sigma)\right],
$$

$$
\tau_D(t)=\frac{\hbar\theta_{DL}J_c(t)}{2eM_st_F},\qquad \tau_F=\beta\tau_D=0.
$$

The damping-like structure is also consistent with [1, Methods, Eqs. (2)–(4)] after fixing axes and units. At the proposed peak, $\tau_D=-0.123415$ T. This is a torque amplitude, not a static applied magnetic field.

Implement SOT through the exactly equivalent dynamic custom field

$$
\mathbf B_{SOT}=\tau_D(\mathbf m\times\boldsymbol\sigma)-\tau_F\boldsymbol\sigma.
$$

Inserting it into MuMax3's Gilbert-resolved LL operator yields every damping-dependent cross term above; use $\mathbf m\times(\mathbf m\times(\mathbf m\times\boldsymbol\sigma))=-\mathbf m\times\boldsymbol\sigma$ to verify. `AddFieldTerm` evaluates the current magnetization; construct its amplitude from the live quantity `J.Comp(0)`, not a frozen initial scalar. Set `J=vector(Jc,0,0)` so it records the physical current direction. Disable both native Zhang–Li and Slonczewski torques to avoid extra STT. No fictitious perpendicular charge current or Slonczewski polarization normalization is required. Do not call `AddEdensTerm` for SOT. `B_eff` then includes this nonconservative implementation field, while `E_total` remains the conservative energy.

At $\mathbf m=+\hat z$, zero conservative field, and $\tau_F=0$, the analytical initial rates are $\dot m_x=-\gamma\alpha\tau_D/(1+\alpha^2)$, $\dot m_y=\gamma\tau_D/(1+\alpha^2)$, $\dot m_z=0$. This supplies an independent sign and amplitude test. There is no stochastic convention at 0 K.

## Initial Conditions, Solver, and Outputs

Start at uniform $+z$. Relax with $J_c=0$, DMI active, and the assist field applied, allowing the edge canting to develop. Use physical `Run`, not `Relax`, throughout the driven trajectory and its post-pulse evolution [5].

Protocol after preparation: 1 ns at zero current and $B_x=+0.1$ T; 2 ns current pulse; 5 ns at zero current retaining the bias; then 5 ns with both current and bias zero to test remanence. Rectangular stage boundaries are explicit. Pulse-off magnetization alone is not the success metric. The reverse-polarity run starts independently from $-z$ and uses $-J_{peak}$ with the same bias.

Save preparation, pulse-on/off, bias-removal, and final OVF states; periodic OVFs; and `table.txt` containing $t$, $\langle m_x,m_y,m_z\rangle$, $\mathbf J$, $\mathbf B_{ext}$, torque amplitude, and conservative energies. Use OVF2 binary for normal output; a text snapshot may be used for focused checks. Keep exact input, command, MuMax version, and GPU information with validation results. Each run uses a fresh output directory; never use `-f` on existing data. No production baselines exist in this folder.

## Implementation Mapping

After approval, create one editable `sot_pma_dmi.mx3`, a `README.md` with model assumptions and a complete `Custom parameters` run example, `.gitignore` for generated outputs/caches, focused validation inputs if needed, and `docs/sot-pma-dmi-validation.md`. Initialize `CHANGELOG.md` from the required canonical template and add one feature entry only when implementation is delivered. No new framework or Python environment is needed.

| Stage | Implementation | Verification gate |
|---|---|---|
| 1 | State, mesh, material block; native exchange, anisotropy, demag, and DMI | `mumax3 -vet`; correct dimensions/units; zero-current relaxed PMA; reversal of DMI edge canting under $D\to-D$ at zero bias. |
| 2 | Live current-driven SOT custom field, native STT disabled | Single-cell zero-conservative-field rates agree with the explicit RHS to relative $10^{-4}$; reversing current reverses torque; zero current gives zero SOT. |
| 3 | Adaptive integrator and pulse stages | Finite outputs, correct current timing, saved times consistent with states, occupied-cell norm errors below $10^{-5}$. |
| 4 | Switching trajectories, controls, and convergence | Acceptance below; publish actual tested inputs and failures, not only a favorable image. |

Proceed to a later stage only after the previous gate passes. Data flow is parameter block → verified native conservative fields and separately defined SOT amplitude → MuMax3 LL operator → MuMax3 integrator → staged orchestration and output. No geometry or material-coefficient derivation belongs inside a custom RHS.

## Verification and Acceptance Criteria

Installed environment inspected: MuMax3 executable resolves to `mumax3-3.12-cuda12.9`; `mumax3 -h` succeeds. `nvidia-smi` reports an NVIDIA GeForce RTX 5070 Ti Laptop GPU, driver 591.76, 12227 MiB. This is availability evidence only; CUDA simulation execution remains untested.

1. Run `mumax3 -vet sot_pma_dmi.mx3`, followed by focused stage-1 and stage-2 checks in fresh directories. Use short analytical tests, not agreement between two copies of the same expression.
2. Run `mumax3 -http= -o runs/<fresh-name> sot_pma_dmi.mx3` after syntax/term checks pass. Confirm the preparation remains in the intended PMA basin and the current waveform has the exact requested amplitude and duration.
3. Run a same-duration $J_c=0$ control: no sign reversal, finite energies, and final $|\langle m_z\rangle|>0.95$ after bias removal. Inspect spatial maps; an average alone can hide domains.
4. Default intended $+z\to-z$ run: final $\langle m_z\rangle<-0.95$ and less than 0.01 change in mean $m_z$ over the last 1 ns, with no significant unreversed interior domain. Reverse the current and initial state for the corresponding $-z\to+z$ check. Treat a failed candidate as a reported failure and search only the approved drive window. Do not alter material parameters silently to obtain switching.
5. Repeat a successful candidate with $64\times64\times1$ mesh and with the stricter numerical settings. Require the same final polarity, final mean $m_z$ agreement within 0.02, and switching-time agreement within 5%. Define switching time as the first zero crossing that is not followed by a return to the initial-sign basin during the rest of the protocol. These are proposed practical convergence criteria, not literature-derived error bounds.
6. Compare $D=0$ with the selected $D$ to expose the effect of DMI on spatial behavior; do not require DMI to be essential for field-assisted switching. Report mesh sensitivity near a threshold and distinguish qualitative mechanism evidence from material validation.
7. Check `git diff --stat`, `git diff --check`, `git diff --cached --check`, and staged names in the parent repository to confirm unrelated changes were preserved. Because this folder is ignored there, also check the new files directly for whitespace and inventory them explicitly. Do not mistake an empty Git diff for absence of new work.

## References

1. Minyi Dai, Jia-Mian Hu, Field-free spin–orbit torque perpendicular magnetization switching in ultrathin nanostructures, npj Computational Materials **6**, 78 (2020). DOI: [10.1038/s41524-020-0347-0](https://www.nature.com/articles/s41524-020-0347-0). Online full Methods consulted: micromagnetic fields, DMI boundaries, and SOT conversion. Its particular material values and field-free switching regime are not claimed as reproduced here.
2. Stanislas Rohart*, André Thiaville, Skyrmion confinement in ultrathin film nanostructures in the presence of Dzyaloshinskii-Moriya interaction, Physical Review B **88**, 184422 (2013). DOI: [10.1103/PhysRevB.88.184422](https://journals.aps.org/prb/abstract/10.1103/PhysRevB.88.184422). Online abstract consulted for DMI-induced edge canting; full text was unavailable through the web tool. Detailed field/boundary expressions were checked through [1] and [5], not inferred from the abstract.
3. [EE237 Week 13 reviewed summary](../../../presentation-knowledge/notes/ee237/week13-dw-publish/summary.md) and [reviewed slide text](../../../presentation-knowledge/notes/ee237/week13-dw-publish/slides.md), slides 5–7, 18–20, and 23–25. Full summary and applicable extracted slide text consulted. Supports wall scales, DMI/chirality, and the need for explicit current conventions; it does not establish this numerical material set. The slide-18 underlying paper is André Thiaville, Stanislas Rohart, Émilie Jué, Vincent Cros, Albert Fert, Dynamics of Dzyaloshinskii domain walls in ultrathin magnetic films, Europhysics Letters **100**, 57002 (2012), DOI: [10.1209/0295-5075/100/57002](https://doi.org/10.1209/0295-5075/100/57002). Evidence used here is the reviewed presentation record.
4. Xue Zhang, Zhengde Xu, Zhifeng Zhu*, Revisiting the analytical solution of spin-orbit torque switched nanoscale perpendicular ferromagnets, Physical Review B **110**, 184428 (2024). DOI: [10.1103/PhysRevB.110.184428](https://journals.aps.org/prb/abstract/10.1103/PhysRevB.110.184428). Located in `papers.jsonl`, paper ID `spin_orbit_coupling/2024-Revisiting the analytical solution of spin-orbit torque switched-PRB-Xue Zhang`; online abstract consulted. Indexed summary/PDF reside in the separately protected OneDrive paper library and were not read. Exact parameter/torque-table claims are not sourced to inaccessible contents.
5. MuMax3 [API documentation](https://mumax.github.io/api.html), [examples](https://mumax.github.io/examples.html), and [v3.12 DMI kernel](https://github.com/mumax/3/blob/v3.12/cuda/dmi.cu), accessed 2026-12-06. API and kernel are implementation evidence, not experimental material evidence. DMI kernel blob: `c955915f48f158542507bad160144688aee5088f`.
6. Arne Vansteenkiste, Jonathan Leliaert, Mykola Dvornik, Mathias Helsen, Felipe Garcia-Sanchez, Bartel Van Waeyenberge, The design and verification of MuMax3, AIP Advances **4**, 107133 (2014). [DOI](https://doi.org/10.1063/1.4899186). Revision 2 source. Local paper ID `micromagnetics_FEM/2014-The design and verification of MuMax3-Arne Vansteenkiste`, reviewed summary and source PDF, Section III H, p. 107133-11 (PDF page 12). The sign correction comes from the separate `zhuzibn` annotation of 2019-04-19 and `eq2eq28.jpg`, corroborated by the single-cell test. The extracted Markdown omits the annotation text.

## Assumptions, Missing References, Risks, and Approval Questions

- Approve Class 5 as a single-order-parameter continuum ferromagnet with the proposed square geometry and field-assisted pulse protocol. The task does not require field-free switching; that would require a distinct specification and validation.
- Approve the combined numerical parameter set, including the explicitly provisional $A=13$ pJ/m and $D=+0.5$ mJ/m². Exact stack calibration is **REFERENCE MISSING** for the proposed combined material, shape, torque efficiency, and DMI sign. Search scope and consequence are recorded above: exploratory simulation only, no measured-device or switching-probability claim.
- Approve the signed convention $\theta_{DL}=-0.3$, $\boldsymbol\sigma=+y$, $B_x=+0.1$ T and initial $+z$, resolving the compact README/source conflict explicitly. Final switching polarity remains a numerical verification item.
- Approve the small drive search window only if the starting pulse fails, with material parameters held fixed. Report failure if no stable converged switching example is found; do not expand the search or claim success without evidence.
- Finite temperature, Joule heating, Oersted fields, roughness, grains, current shunting, and FLT are outside this first baseline. Low damping may require a longer reported settling interval; any material change to this plan requires renewed review.

**Approval requested:** implement and validate this revision, or revise the listed model choices before writing code.
