# Data Seeker · Jordan Holmes · See LICENSE for terms.
"""Inspect system specifications and model a single AC supply and NAS link.

The inputs are assumptions. No hardware is probed, configured or energized.
"""
import argparse
import json
import math
from pathlib import Path


CATALOG = Path(__file__).with_name("systems.js")
MARKER = "globalThis.DS_SYSTEMS = "


def _number(name, value, *, zero=False, fraction=False):
    try:
        finite = type(value) in (int, float) and math.isfinite(value)
    except OverflowError:
        finite = False
    if not finite or value < 0 or (value == 0 and not zero):
        kind = "nonnegative" if zero else "positive"
        raise ValueError(f"{name} must be a finite {kind} number.")
    if fraction and value > 1:
        raise ValueError(f"{name} cannot exceed 1.")
    return value


def profiles():
    """Read only the embedded JSON. Never execute the JavaScript wrapper."""
    raw = CATALOG.read_text(encoding="utf-8").rstrip()
    prefix, marker, data = raw.partition(MARKER)
    if (not marker or not data.endswith(";")
            or any(line.strip() and not line.lstrip().startswith("//")
                   for line in prefix.splitlines())):
        raise ValueError("Invalid system catalog wrapper.")
    rows = json.loads(data[:-1])
    if not isinstance(rows, list) or not rows:
        raise ValueError("Expected a nonempty list of system profiles.")
    seen = set()
    for row in rows:
        if not isinstance(row, dict) or not all(
                isinstance(row.get(key), str) and row[key].strip()
                for key in ("id", "name", "platform")):
            raise ValueError("Missing system ID, name or platform.")
        if row["id"] in seen:
            raise ValueError(f"Duplicate system ID: {row['id']}")
        seen.add(row["id"])
        _number("ram", row.get("ram"))
        for field in ("lan", "bw", "watts", "dcV", "dcA", "acA"):
            if field not in row:
                raise ValueError(f"Missing field {field} in {row['id']}.")
            if row[field] is not None:
                _number(field, row[field])
    return rows


def lookup(system_id):
    """Return the complete matching profile, with no fallback to another SKU."""
    for row in profiles():
        if row["id"] == system_id:
            return row
    raise ValueError(f"Unknown system ID {system_id!r}. Use --list for valid IDs.")


def scenario(system_id="spark-fe", *, wall_watts=120, volts=120, pf=0.95, hours=24,
             efficiency=0.90, file_gb=38, payload=0.8):
    """Convert AC real power to VA, RMS current, energy and assumed DC output."""
    profile = lookup(system_id)
    for name, value in (("wall_watts", wall_watts), ("hours", hours), ("file_gb", file_gb)):
        _number(name, value, zero=True)
    _number("volts", volts)
    for name, value in (("pf", pf), ("efficiency", efficiency), ("payload", payload)):
        _number(name, value, fraction=True)

    # An internal rail can supply several circuits. It is not an external lead.
    dc_v = None if system_id == "minisforum-ms-s1-max" else profile["dcV"]
    lan = profile["lan"]
    try:
        apparent = wall_watts / pf
        output = wall_watts * efficiency
        rate = None if lan is None else lan * payload / 8
        values = {
            "apparent_va": apparent,
            "ac_rms_a": apparent / volts,
            "wall_energy_kwh": wall_watts * hours / 1000,
            "dc_output_w": output,
            "conversion_loss_w": wall_watts - output,
            "assumed_external_dc_v": dc_v,
            "external_dc_a": None if dc_v is None else output / dc_v,
            "nas_payload_gb_s": rate,
            "nas_transfer_seconds": 0 if file_gb == 0 else None if rate is None else file_gb / rate,
        }
        for name, value in values.items():
            if value is not None:
                _number(name, value, zero=True)
    except ArithmeticError as exc:
        raise ValueError("Scenario exceeds the supported numerical range.") from exc
    beyond = ((profile["watts"] is not None and output > profile["watts"]) or
              (dc_v is not None and profile["dcA"] is not None and
               values["external_dc_a"] > profile["dcA"]))
    if beyond:
        values["external_dc_a"] = None
    return {
        "exceeds_listed_output": beyond,
        "profile": profile,
        "assumptions": {
            "wall_watts": wall_watts, "volts_rms": volts, "power_factor": pf,
            "hours": hours, "conversion_efficiency": efficiency,
            "file_gb": file_gb, "payload_fraction": payload,
        },
        "estimates": values,
        "scope": [
            "Assumes constant single-phase AC real power and true power factor. "
            "Manufacturer ratings are separate from the scenario.",
            "DC current assumes one external output at the documented voltage. "
            "No individual lead current is calculated for internal or unknown voltages.",
            "NAS time assumes one wired LAN link at the selected payload fraction, "
            "decimal GB and no additional storage or compute delays. Unknown rates yield null.",
            "These calculations provide no measurement, compatibility, ampacity or safety assessment.",
        ],
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False,
                                     formatter_class=argparse.ArgumentDefaultsHelpFormatter)
    choice = parser.add_mutually_exclusive_group()
    choice.add_argument("--list", action="store_true", help="List model IDs and memory in GB.")
    choice.add_argument("--system", dest="system_id", default="spark-fe", help="Exact catalog ID.")
    parser.add_argument("--wall-watts", type=float, default=120, help="AC real power in W.")
    parser.add_argument("--volts", type=float, default=120, help="AC line voltage in V RMS.")
    parser.add_argument("--pf", type=float, default=0.95, help="True power factor, 0 < PF ≤ 1.")
    parser.add_argument("--hours", type=float, default=24, help="Duration at constant load.")
    parser.add_argument("--efficiency", type=float, default=0.90, help="DC watts / AC watts.")
    parser.add_argument("--file-gb", type=float, default=38, help="Transfer size in decimal GB.")
    parser.add_argument("--payload", type=float, default=0.8, help="Useful fraction of LAN line rate.")
    options = vars(parser.parse_args(argv))
    try:
        if options.pop("list"):
            result = [{k: row[k] for k in ("id", "name", "platform", "ram")} for row in profiles()]
        else:
            result = scenario(**options)
        print(json.dumps(result, indent=2, allow_nan=False))
    except (OSError, ValueError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
