"""Validate clean-room logical supports against Stim observables."""

import stim

from cascade_decoding.geometry import MemoryBasis, make_rotated_surface_code_geometry
from cascade_decoding.geometry.types import LogicalBasis


def _generate_circuit(*, circuit_name: str, distance: int, rounds: int) -> stim.Circuit:
    return stim.Circuit.generated(
        circuit_name,
        distance=distance,
        rounds=rounds,
        after_clifford_depolarization=0,
        before_round_data_depolarization=0,
        before_measure_flip_probability=0,
        after_reset_flip_probability=0,
    )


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


def _parse_rec_offsets(line: str) -> tuple[int, ...]:
    offsets = []
    for token in line.split():
        if token.startswith("rec[-") and token.endswith("]"):
            offsets.append(int(token[5:-1]))
    if not offsets:
        raise AssertionError(f"OBSERVABLE_INCLUDE has no rec targets: {line}")
    return tuple(offsets)


def _expected_memory_basis(circuit_name: str) -> MemoryBasis:
    if circuit_name.endswith("_x"):
        return MemoryBasis.X_MEMORY
    if circuit_name.endswith("_z"):
        return MemoryBasis.Z_MEMORY
    raise AssertionError(f"unknown memory basis for {circuit_name}")


def _expected_logical_basis(circuit_name: str) -> LogicalBasis:
    if circuit_name.endswith("_x"):
        return LogicalBasis.X_LOGICAL
    if circuit_name.endswith("_z"):
        return LogicalBasis.Z_LOGICAL
    raise AssertionError(f"unknown logical basis for {circuit_name}")


def _expected_final_measure_kind(circuit_name: str) -> str:
    if circuit_name.endswith("_x"):
        return "MX"
    if circuit_name.endswith("_z"):
        return "M"
    raise AssertionError(f"unknown final measurement basis for {circuit_name}")


def _expected_support(*, circuit_name: str, distance: int) -> tuple[int, ...]:
    if circuit_name.endswith("_x"):
        return tuple(range(distance))
    if circuit_name.endswith("_z"):
        return tuple(row * distance for row in range(distance))
    raise AssertionError(f"unknown support for {circuit_name}")


def _resolve_observable_support(circuit: stim.Circuit) -> tuple[str, tuple[int, ...]]:
    qcoords = {}
    measurement_records = []
    final_measure_indices = set()
    final_measure_kind = None
    observable_supports = []

    for raw_line in str(circuit.flattened()).splitlines():
        line = raw_line.strip()
        if line.startswith("QUBIT_COORDS"):
            qid, coords = _parse_qubit_coords(line)
            qcoords[qid] = coords
        elif line.startswith(("M ", "MX ", "MR ")):
            kind = line.split()[0]
            targets = _parse_targets(line)
            start = len(measurement_records)
            for target in targets:
                measurement_records.append((kind, target))
            if kind in {"M", "MX"}:
                final_measure_kind = kind
                final_measure_indices = set(range(start, start + len(targets)))
        elif line.startswith("OBSERVABLE_INCLUDE"):
            rec_offsets = _parse_rec_offsets(line)
            resolved = []
            for offset in rec_offsets:
                absolute_index = len(measurement_records) - offset
                if absolute_index < 0 or absolute_index >= len(measurement_records):
                    raise AssertionError(
                        f"observable rec[-{offset}] is outside measurement records"
                    )
                kind, qid = measurement_records[absolute_index]
                if absolute_index not in final_measure_indices:
                    raise AssertionError(
                        f"observable rec[-{offset}] points to non-final measurement"
                    )
                if kind != final_measure_kind:
                    raise AssertionError(
                        f"observable kind {kind} differs from final kind {final_measure_kind}"
                    )
                if qid not in qcoords:
                    raise AssertionError(f"observable qubit {qid} lacks QUBIT_COORDS")
                resolved.append(qcoords[qid])
            observable_supports.append(tuple(sorted(resolved)))

    if final_measure_kind is None:
        raise AssertionError("no final data measurement found")
    if len(observable_supports) != 1:
        raise AssertionError(f"expected exactly one observable, got {len(observable_supports)}")
    return final_measure_kind, observable_supports[0]


def _validate_case(circuit_name: str, distance: int) -> None:
    circuit = _generate_circuit(
        circuit_name=circuit_name,
        distance=distance,
        rounds=distance,
    )
    if circuit.num_observables != 1:
        raise AssertionError(f"{circuit_name} d={distance}: expected one observable")

    geometry = make_rotated_surface_code_geometry(
        distance=distance,
        rounds=distance,
        memory_basis=_expected_memory_basis(circuit_name),
    )
    if geometry.logical_supports is None or len(geometry.logical_supports) != 1:
        raise AssertionError(f"{circuit_name} d={distance}: expected one logical support")

    support = geometry.logical_supports[0]
    if support.obs_id != 0:
        raise AssertionError(f"{circuit_name} d={distance}: support obs_id is not 0")
    if support.obs_basis != _expected_logical_basis(circuit_name):
        raise AssertionError(f"{circuit_name} d={distance}: logical basis mismatch")

    final_measure_kind, stim_support_coords = _resolve_observable_support(circuit)
    if final_measure_kind != _expected_final_measure_kind(circuit_name):
        raise AssertionError(f"{circuit_name} d={distance}: final measurement mismatch")

    data_coord_to_id = {
        coord: idx for idx, coord in enumerate(geometry.data_qubit_coords or ())
    }
    try:
        stim_support_ids = tuple(
            sorted(data_coord_to_id[coord] for coord in stim_support_coords)
        )
    except KeyError as exc:
        raise AssertionError(
            f"{circuit_name} d={distance}: observable coordinate not in geometry"
        ) from exc

    expected_support = _expected_support(circuit_name=circuit_name, distance=distance)
    if stim_support_ids != expected_support:
        raise AssertionError(
            f"{circuit_name} d={distance}: Stim support differs from expected"
        )
    if tuple(support.data_qubit_indices) != stim_support_ids:
        raise AssertionError(
            f"{circuit_name} d={distance}: clean support differs from Stim"
        )


def main() -> int:
    for distance in (3, 5):
        for circuit_name in (
            "surface_code:rotated_memory_x",
            "surface_code:rotated_memory_z",
        ):
            _validate_case(circuit_name, distance)

    print("logical support vs Stim smoke ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
