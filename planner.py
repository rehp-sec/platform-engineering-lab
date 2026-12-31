"""Turn an inventory snapshot into a maintenance proposal. Never contact a host."""
import json
from collections import defaultdict
from pathlib import Path


def plan(rows, capacity=2):
    """Quarantine ambiguous identities, then take one member per failure domain."""
    if type(capacity) is not int or capacity < 1:
        raise ValueError("capacity must be a positive integer")
    groups = defaultdict(list)
    for row in rows:
        key = row.get("asset")
        if not isinstance(key, str) or not key.strip():
            raise ValueError("missing identity")
        groups[key.strip().casefold()].append(row)

    held, waves, domains = {}, [], []
    for key, candidates in sorted(groups.items()):
        row = candidates[0]
        zone = row.get("domain")
        if len(candidates) != 1:
            held[key] = "duplicate identity"
        elif row.get("os") not in ("windows", "linux"):
            held[key] = "unsupported platform"
        elif not isinstance(zone, str) or not zone.strip():
            held[key] = "unknown failure domain"
        elif row.get("ready") is not True:
            held[key] = "readiness unverified"
        else:
            zone = zone.strip().casefold()
            for wave, used in zip(waves, domains):
                if len(wave) < capacity and zone not in used:
                    wave.append(key)
                    used.add(zone)
                    break
            else:
                waves.append([key])
                domains.append({zone})
    return {"waves": waves, "held": held}


if __name__ == "__main__":
    inventory = json.loads(Path(__file__).with_name("fleet.json").read_text())
    print(json.dumps(plan(inventory), indent=2))
