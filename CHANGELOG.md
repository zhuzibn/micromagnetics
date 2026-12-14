# Project Guidelines & Documentation

All contributors (including AI Agents) must follow these protocols. Record meaningful changes concisely under the relevant sections.

---

## Section 1: Source Code Changes (Changelog)
Update `CHANGELOG.md` for meaningful behavior changes or significant fixes,
following the global changelog policy. Group related edits into one entry.

Include meaningful features, breaking changes, and setup or migration impacts.
Skip typo fixes, formatting, behavior-preserving internal refactors, test-only
changes, and routine documentation cleanup unless project conventions require them.

Append one concise entry per logical change to the bottom of this section.
Use the fields below where useful; omit inapplicable fields:

### [vX.X.X] | YYYY-MM-DD
- **Type:** (feat | fix | change)
- **Description:** Resulting behavior and user impact.
- **Motivation:** Why was this change necessary?
- **Reference:** Optional issue, commit, or detailed project documentation.
- **Test Strategy:** How was this verified?

### 2026-12-06 | Add presentation-backed development reference
- **Type:** feat
- **Description:** Connect the reviewed macrospin/micromagnetics deck to the current model through a parameter comparison and MuMax setup reference, with slide-level provenance and unresolved source issues. Link the guide from the README while retaining the existing input and validation report as the current implementation records.
- **Reference:** [Micromagnetics development reference](docs/micromagnetics-reference.md).
- **Test Strategy:** Cross-check parameter mappings and setup statements against the input and reviewed notes; check arithmetic, local links, and Markdown whitespace. No simulation behavior changed.

### 2026-12-06 | Add project agent guidance for source adoption
- **Type:** change
- **Description:** Require agents to consult the development reference before parameter or MuMax setup changes, distinguish implementation and evidence records, and resolve relevant slide uncertainties before adoption through the existing planning and approval workflow.
- **Reference:** [Project agent instructions](AGENTS.md).
- **Test Strategy:** Check document links, whitespace, and consistency with the existing spin-dynamics workflow; verify that code and model records are unchanged.

### 2026-12-06 | Add current-driven SOT switching with DMI
- **Type:** feat
- **Description:** Add a standard MuMax3 input for field-assisted perpendicular switching with prescribed heavy-metal current density, interfacial DMI, and explicit torque signs. Provide editable material/pulse parameters, opposite-polarity examples, spatial outputs, and retained-state checks without the older voltage-driven MTJ extensions.
- **Reference:** [README](README.md), [approved specification](docs/sot-pma-dmi-specification.md), and [validation report](docs/sot-pma-dmi-validation.md).
- **Test Strategy:** MuMax3 syntax checks, analytical SOT and DMI-edge checks, full pulse/remanence trajectories, zero-current and zero-DMI controls, and mesh/integrator comparisons. The report records measured outcomes and evidence limits; the combined material set remains exploratory.

### 2026-12-14 | Drive SOT with DC through native Slonczewski torque
- **Type:** change
- **Description:** Replace the pulse and custom field with constant `Jdc` and assist field for `dcTime`. Read physical HM current density from `J_HM_x` and the equivalent spin current from `Jz`. The trajectory checker drops the target sign and reports driven magnetization in place of remanence.
- **Reference:** [Run and migration instructions](README.md), [native mapping](docs/sot-pma-dmi-specification.md#native-slonczewski-mapping) and [validation](docs/sot-pma-dmi-validation.md).
- **Test Strategy:** Verify native torque against the analytical equation, check both polarities and zero current, and compare refined mesh and integrator results.

### 2026-12-14 | Prepare independent public repository
- **Type:** change
- **Description:** Establish `zhuzibn/micromagnetics` as the independent public repository. Keep generated simulation outputs local and document that sibling-project and private presentation references require separate access.
- **Test Strategy:** Audit the initial file inventory, ignored outputs, staged content, documentation links, and whitespace before publication.

---

## Section 2: Error & Solution Log
For significant resolved errors, add a concise note here when useful. Skip
routine transient errors and avoid duplicating Section 1. Keep lengthy
investigations in issues or project documentation and link them here.

### [ERROR-ID] | Short Descriptive Title
- **Context:** Where/when did it happen?
- **Symptoms:** Brief description of the failure.
- **Root Cause:** Brief explanation of the cause.
- **Resolution:** Summary of the fix.
- **Prevention:** How to avoid recurrence, when useful.

---

## Section 3: Workflow for Agents
1. **Analyze** the task or error.
2. **Execute** code changes.
3. **Verify** with tests.
4. Update `CHANGELOG.md` for meaningful behavior changes or significant fixes,
   following the global changelog policy. Group related edits into one entry.
   Use Section 1 for changes and Section 2 for useful significant-error notes.
