"""Check MuMax3 validation output using only the Python 3 standard library.

Usage:
  python3 tests/check_results.py static RUN_DIR
  python3 tests/check_results.py torque RUN_DIR
  python3 tests/check_results.py trajectory RUN_DIR INPUT.mx3
  python3 tests/check_results.py compare BASE_RUN REFINED_RUN
"""

import json
import math
from pathlib import Path
import re
import struct
import sys


def ovf(path):
    raw = path.read_bytes()
    header, body = raw.split(b"# Begin: Data ", 1)
    header = header.decode("ascii")
    shape = tuple(int(re.search(rf"# {axis}nodes: (\d+)", header)[1])
                  for axis in "xyz")
    count = math.prod(shape)
    time = float(re.search(r"Total simulation time:\s+(\S+)", header)[1])
    if body.startswith(b"Binary 4\n"):
        data = body[len(b"Binary 4\n"):]
        assert struct.unpack("<f", data[:4])[0] == 1234567.0
        values = list(struct.iter_unpack("<fff", data[4:4 + 12 * count]))
    else:
        assert body.startswith(b"Text\n")
        data = body[len(b"Text\n"):].split(b"# End: Data Text")[0]
        values = [tuple(map(float, line.split())) for line in data.splitlines()
                  if line.strip()]
    assert len(values) == count and all(len(v) == 3 for v in values)
    assert all(math.isfinite(x) for v in values for x in v)
    return shape, time, values


def table(root):
    lines = (root / "table.txt").read_text().splitlines()
    names = [field.split()[0] for field in lines[0][2:].split("\t")]
    rows = []
    for line in lines[1:]:
        if line.strip() and not line.startswith("#"):
            fields = line.split()
            assert len(fields) == len(names)
            rows.append(dict(zip(names, map(float, fields))))
    assert rows and all(math.isfinite(x) for row in rows for x in row.values())
    return rows


def norm_error(values):
    return max(abs(math.sqrt(sum(x*x for x in v)) - 1) for v in values)


def static(root):
    p, n, z = [ovf(root / (name + ".ovf"))[2]
               for name in ("positive_d", "negative_d", "zero_d")]
    def edge(values):
        return sum(values[y*32 + 31][0] for y in range(8, 24)) / 16
    error = max(abs(a[k] - (-b[k] if k < 2 else b[k]))
                for a, b in zip(p, n) for k in range(3))
    result = {"positive_D_right_edge_mx": edge(p),
              "negative_D_right_edge_mx": edge(n),
              "max_D_reversal_error": error,
              "min_mz": min(v[2] for v in p+n+z),
              "max_norm_error": norm_error(p+n+z),
              "zero_D_max_inplane": max(math.hypot(v[0], v[1]) for v in z)}
    assert edge(p) < -0.01 and edge(n) > 0.01 and error < 1e-4
    assert result["min_mz"] > 0.95 and result["max_norm_error"] < 1e-5
    assert result["zero_D_max_inplane"] < 1e-5
    return result


def cross(a, b):
    return [a[1]*b[2] - a[2]*b[1], a[2]*b[0] - a[0]*b[2],
            a[0]*b[1] - a[1]*b[0]]


def torque(root):
    rows = table(root)
    coef = 1.054571817e-34 * (-0.3) / (2 * 1.602176634e-19 * 1e6 * 1.2e-9)
    errors = []
    currents = (0, 1.5e12, 1.5e12, -1.5e12, 1.5e12, 0)
    assert len(rows) == len(currents)
    assert all(abs(rows[4]["m"+axis] - 1/math.sqrt(3)) < 1e-6 for axis in "xyz")
    for row, current in zip(rows, currents):
        assert row["Jx"] == row["Jy"] == 0
        assert math.isclose(row["Jz"], -0.3*current, rel_tol=1e-6)
        m = [row["m" + axis] for axis in "xyz"]
        a = cross(m, [0, 1, 0])
        b = cross(m, a)
        expected = [coef * current * (-b[k] + 0.01*a[k]) / 1.0001
                    for k in range(3)]
        observed = [row["torque" + axis] for axis in "xyz"]
        scale = max(math.sqrt(sum(x*x for x in expected)), 1e-30)
        errors.append(max(abs(x-y) for x, y in zip(observed, expected)) / scale)
    assert max(errors) < 1e-4
    rates = [(rows[2]["m"+axis] - rows[1]["m"+axis]) / 1e-16 for axis in "xy"]
    expected_rates = [rows[1]["torque"+axis] * 1.760859644e11 for axis in "xy"]
    step_error = max(abs(x-y)/abs(y) for x, y in zip(rates, expected_rates))
    assert step_error < 1e-4
    return {"torque_relative_errors": errors, "short_step_relative_error": step_error,
            "positive_J_initial_rate_xy_per_s": rates}


def trajectory(root, input_path):
    (root / "checks.json").write_text('{"passed": false}\n')
    params = {name: float(value) for name, value in re.findall(
        r"^(\w+)\s*:=\s*([+-]?[\d.]+(?:e[+-]?\d+)?)", input_path.read_text(), re.M)}
    rows = table(root)
    end = params["dcTime"]
    eps = 1e-17
    assert end > 0 and len(rows) >= 2
    assert abs(rows[0]["t"]) < eps and abs(rows[-1]["t"] - end) < eps
    initial_sign = params["initialZ"]
    assert initial_sign in (-1, 1) and rows[0]["mz"]*initial_sign > 0.9
    first_crossing = None
    for a, b in zip(rows, rows[1:]):
        dt = b["t"] - a["t"]
        assert 0 <= dt <= params["tablePeriod"] + params["maxTimeStep"] + eps
        if dt == 0:
            # The final TableSave can coincide with the last automatic save.
            assert b is rows[-1]
            assert all(abs(a["m"+axis] - b["m"+axis]) < 2e-6 for axis in "xyz")
        if first_crossing is None and b["mz"]*initial_sign <= 0:
            first_crossing = a["t"] + dt * a["mz"]/(a["mz"]-b["mz"])
    jz = params["thetaDL"] * params["Jdc"]
    amplitude = 1.054571817e-34 * jz / (2 * 1.602176634e-19 * params["Ms0"] * params["tF"])
    for row in rows:
        assert row["Jx"] == row["Jy"] == row["B_exty"] == row["B_extz"] == 0
        assert math.isclose(row["J_HM_x"], params["Jdc"], rel_tol=1e-6)
        assert math.isclose(row["Jz"], jz, rel_tol=1e-6)
        assert math.isclose(row["B_extx"], params["biasX"], rel_tol=1e-6)
        assert math.isclose(row["tau_DL"], amplitude, rel_tol=2e-6)
    samples = rows[:-1] if rows[-1]["t"] == rows[-2]["t"] else rows
    tail = [row for row in samples if row["t"] >= end - 1e-9 - eps]
    components = [[row["m"+axis] for row in tail] for axis in "xyz"]
    max_norm = 0
    snapshots = sorted(root.glob("m*.ovf"))
    assert snapshots
    for i, file in enumerate(snapshots):
        shape, t, values = ovf(file)
        assert shape == (int(params["Nx"]), int(params["Ny"]), 1)
        assert -eps <= t - i*params["snapshotPeriod"] <= params["maxTimeStep"] + eps
        assert t <= end + eps
        max_norm = max(max_norm, norm_error(values))
    assert end - t <= params["snapshotPeriod"] + params["maxTimeStep"] + eps
    for name, row in (("prepared", rows[0]), ("final", rows[-1])):
        state_shape, time, values = ovf(root / (name + ".ovf"))
        assert state_shape == shape and abs(time - row["t"]) < eps
        max_norm = max(max_norm, norm_error(values))
        for k, axis in enumerate("xyz"):
            assert abs(sum(v[k] for v in values)/len(values) - row["m"+axis]) < 2e-6
    result = {"passed": False, "first_crossing_s": first_crossing,
              "final_m": [rows[-1]["m"+axis] for axis in "xyz"],
              "last_ns_mean_m": [sum(c)/len(c) for c in components],
              "last_ns_range_m": [max(c)-min(c) for c in components],
              "max_norm_error": max_norm, "ovf_count": len(snapshots)+2, "table_rows": len(rows),
              "prepared_mz": rows[0]["mz"], "parameters": params}
    # Retain measured failure diagnostics, then signal the failed acceptance gate.
    (root / "checks.json").write_text(json.dumps(result, indent=2) + "\n")
    assert max_norm < 1e-5
    if jz == 0:
        assert first_crossing is None, result
    result["passed"] = True
    return result


def compare(base, refined):
    a, b = [json.loads((root / "checks.json").read_text()) for root in (base, refined)]
    assert a["passed"] and b["passed"]
    p, q = a["parameters"], b["parameters"]
    assert p.keys() == q.keys()
    changed = {k for k in p if p[k] != q[k]}
    assert changed and (
        (changed <= {"Nx", "Ny"} and all(q[k] > p[k] for k in changed)) or
        (changed <= {"errorLimit", "maxTimeStep"} and all(q[k] < p[k] for k in changed)))
    differences = [abs(x-y) for x, y in zip(a["last_ns_mean_m"], b["last_ns_mean_m"])]
    assert len(differences) == 3 and max(differences) < 0.02, differences
    t1, t2 = a["first_crossing_s"], b["first_crossing_s"]
    assert (t1 is None) == (t2 is None)
    error = None if t1 is None else abs(t1-t2)/t1
    assert error is None or error < 0.05, error
    return {"last_ns_mean_m_difference": differences, "relative_first_crossing_error": error}


if __name__ == "__main__":
    mode, directory, *args = sys.argv[1:]
    root = Path(directory)
    if mode == "trajectory":
        input_path, = args
        result = trajectory(root, Path(input_path))
    elif mode == "compare":
        result = compare(root, Path(args[0]))
    else:
        result = {"static": static, "torque": torque}[mode](root)
    result["passed"] = True
    print(json.dumps(result, indent=2))
    if mode != "compare":
        (root / "checks.json").write_text(json.dumps(result, indent=2) + "\n")
