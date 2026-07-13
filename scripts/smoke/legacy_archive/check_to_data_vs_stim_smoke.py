"""Validate clean-room check-to-data maps against Stim CX connectivity."""

from collections import Counter, defaultdict

import stim

from cascade_decoding.geometry import MemoryBasis, make_rotated_surface_code_geometry


def _parse_targets(line: str) -> tuple[int, ...]:
    targets = []
    for token in line.split()[1:]:
        if token.startswith("#"):
            break
        token = token.lstrip("!")
        if token.isdecimal():
            targets.append(int(token))
    return tuple(targets)


def _parse_qubit_coords(line: str) -> tuple[int, tuple[int, int]]:
    coord_text = line.split("(", 1)[1].split(")", 1)[0]
    qid = int(line.rsplit(" ", 1)[1])
    coords = tuple(int(float(part.strip())) for part in coord_text.split(","))
    if len(coords) != 2:
        raise AssertionError(f"expected 2D qubit coordinates, got {coords}")
    return qid, coords


def _parse_cx_pairs(line: str) -> tuple[tuple[int, int], ...]:
    targets = _parse_targets(line)
    if len(targets) % 2 != 0:
        raise AssertionError("CX instruction has odd number of targets")
    return tuple(zip(targets[0::2], targets[1::2], strict=True))


def _stim_adjacency(
    *,
    circuit_name: str,
    distance: int,
    rounds: int,
) -> tuple[tuple[tuple[int, int], ...], tuple[tuple[int, int], ...], dict[tuple[int, int], tuple[tuple[int, int], ...]]]:
    circuit = stim.Circuit.generated(
        circuit_name,
        distance=distance,
        rounds=rounds,
        after_clifford_depolarization=0,
        before_round_data_depolarization=0,
        before_measure_flip_probability=0,
        after_reset_flip_probability=0,
    )

    qcoords = {}
    check_qubits = set()
    data_qubits = set()
    cx_pairs = []
    for raw_line in str(circuit.flattened()).splitlines():
        line = raw_line.strip()
        if line.startswith("QUBIT_COORDS"):
            qid, coords = _parse_qubit_coords(line)
            qcoords[qid] = coords
        elif line.startswith("MR "):
            check_qubits.update(_parse_targets(line))
        elif line.startswith(("M ", "MX ")):
            data_qubits = set(_parse_targets(line))
        elif line.startswith("CX "):
            cx_pairs.extend(_parse_cx_pairs(line))

    if not data_qubits:
        raise AssertionError(f"{circuit_name} d={distance}: no final data measurement")
    if not check_qubits:
        raise AssertionError(f"{circuit_name} d={distance}: no repeated MR checks")

    missing = (data_qubits | check_qubits).difference(qcoords)
    if missing:
        raise AssertionError(f"{circuit_name} d={distance}: missing QUBIT_COORDS {sorted(missing)}")

    data_coords = tuple(sorted(qcoords[qid] for qid in data_qubits))
    check_coords = tuple(sorted(qcoords[qid] for qid in check_qubits))

    adjacency = defaultdict(set)
    for left, right in cx_pairs:
        if left in check_qubits and right in data_qubits:
            adjacency[qcoords[left]].add(qcoords[right])
        elif right in check_qubits and left in data_qubits:
            adjacency[qcoords[right]].add(qcoords[left])

    missing_checks = set(check_coords).difference(adjacency)
    if missing_checks:
        raise AssertionError(
            f"{circuit_name} d={distance}: checks without CX adjacency {sorted(missing_checks)}"
        )

    return (
        data_coords,
        check_coords,
        {coord: tuple(sorted(values)) for coord, values in adjacency.items()},
    )


def _memory_basis_for_circuit(circuit_name: str) -> MemoryBasis:
    if circuit_name.endswith("_x"):
        return MemoryBasis.X_MEMORY
    if circuit_name.endswith("_z"):
        return MemoryBasis.Z_MEMORY
    raise AssertionError(f"unknown memory basis for {circuit_name}")


def _validate_case(circuit_name: str, distance: int) -> None:
    data_coords, check_coords, stim_map = _stim_adjacency(
        circuit_name=circuit_name,
        distance=distance,
        rounds=distance,
    )
    geometry = make_rotated_surface_code_geometry(
        distance=distance,
        rounds=distance,
        memory_basis=_memory_basis_for_circuit(circuit_name),
    )

    if tuple(sorted(geometry.data_qubit_coords or ())) != data_coords:
        raise AssertionError(f"{circuit_name} d={distance}: data coordinates differ")
    if tuple(sorted(geometry.check_coords or ())) != check_coords:
        raise AssertionError(f"{circuit_name} d={distance}: check coordinates differ")
    if geometry.check_to_data_map is None:
        raise AssertionError(f"{circuit_name} d={distance}: missing check_to_data_map")
    if geometry.check_to_data_relations is None:
        raise AssertionError(f"{circuit_name} d={distance}: missing check_to_data_relations")

    data_by_id = tuple(geometry.data_qubit_coords or ())
    clean_map = {}
    clean_relations = {}
    for check_coord, data_ids, relations in zip(
        geometry.check_coords or (),
        geometry.check_to_data_map,
        geometry.check_to_data_relations,
        strict=True,
    ):
        clean_map[check_coord] = tuple(sorted(data_by_id[data_id] for data_id in data_ids))
        clean_relations[check_coord] = tuple(relations)

    if clean_map != stim_map:
        raise AssertionError(f"{circuit_name} d={distance}: clean map differs from Stim CX")

    for check_coord, relations in clean_relations.items():
        expected_relations = tuple(
            (data_coord[0] - check_coord[0], data_coord[1] - check_coord[1])
            for data_coord in clean_map[check_coord]
        )
        if tuple(sorted(relations)) != tuple(sorted(expected_relations)):
            raise AssertionError(
                f"{circuit_name} d={distance}: relation offsets differ at {check_coord}"
            )

    expected_degree_counts = {
        3: {2: 4, 4: 4},
        5: {2: 8, 4: 16},
    }
    degree_counts = dict(Counter(len(values) for values in clean_map.values()))
    if degree_counts != expected_degree_counts[distance]:
        raise AssertionError(
            f"{circuit_name} d={distance}: degree counts differ {degree_counts}"
        )


def main() -> int:
    for distance in (3, 5):
        for circuit_name in (
            "surface_code:rotated_memory_x",
            "surface_code:rotated_memory_z",
        ):
            _validate_case(circuit_name, distance)

    print("check_to_data vs Stim smoke ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
