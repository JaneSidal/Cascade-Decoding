"""Helpers for sparse valid-site detector lattice mapping."""


def _validate_lattice_shape(detector_lattice_shape):
    if not isinstance(detector_lattice_shape, (tuple, list)):
        raise ValueError("detector_lattice_shape must be a tuple or list")
    if not detector_lattice_shape:
        raise ValueError("detector_lattice_shape must be non-empty")
    shape = tuple(int(dim) for dim in detector_lattice_shape)
    if any(dim <= 0 for dim in shape):
        raise ValueError("detector_lattice_shape dimensions must be positive")
    return shape


def _validate_coords(detector_lattice_coords, detector_lattice_shape):
    try:
        coords = tuple(tuple(int(part) for part in coord) for coord in detector_lattice_coords)
    except TypeError as exc:
        raise ValueError("detector_lattice_coords must be a sequence of coordinates") from exc
    rank = len(detector_lattice_shape)
    for coord in coords:
        if len(coord) != rank:
            raise ValueError("detector_lattice coordinate rank must match lattice shape")
        for axis, value in enumerate(coord):
            if value < 0 or value >= detector_lattice_shape[axis]:
                raise ValueError("detector_lattice coordinate is out of bounds")
    return coords


def _shape_of(value):
    return getattr(value, "shape", None)


def _validate_array_bits(detector_bits, expected_columns: int) -> tuple[int, int]:
    shape = _shape_of(detector_bits)
    if shape is None:
        rows = list(detector_bits)
        if not rows:
            raise ValueError("detector_bits must be non-empty")
        for row in rows:
            if isinstance(row, (str, bytes)):
                raise ValueError("detector_bits must be 2D")
            try:
                row_len = len(row)
            except TypeError as exc:
                raise ValueError("detector_bits must be 2D") from exc
            if row_len != expected_columns:
                raise ValueError("detector_bits column count must match detector_lattice_coords")
        return len(rows), expected_columns
    if len(shape) != 2:
        raise ValueError("detector_bits must be 2D")
    if int(shape[1]) != expected_columns:
        raise ValueError("detector_bits column count must match detector_lattice_coords")
    return int(shape[0]), int(shape[1])


def detector_bits_to_detector_lattice(
    detector_bits,
    detector_lattice_shape,
    detector_lattice_coords,
):
    """Map flat detector bits into a dense sparse/valid-site lattice canvas."""

    lattice_shape = _validate_lattice_shape(detector_lattice_shape)
    coords = _validate_coords(detector_lattice_coords, lattice_shape)
    batch_size, _ = _validate_array_bits(detector_bits, len(coords))

    if hasattr(detector_bits, "dtype") and hasattr(detector_bits, "__getitem__"):
        import numpy as np

        detector_lattice = np.zeros((batch_size, *lattice_shape), dtype=detector_bits.dtype)
        for detector_index, coord in enumerate(coords):
            detector_lattice[(slice(None), *coord)] = detector_bits[:, detector_index]
        return detector_lattice

    rows = [list(row) for row in detector_bits]
    import numpy as np

    detector_lattice = np.zeros((batch_size, *lattice_shape), dtype=object).tolist()
    for shot_index, row in enumerate(rows):
        for detector_index, coord in enumerate(coords):
            target = detector_lattice[shot_index]
            for axis_index in coord[:-1]:
                target = target[axis_index]
            target[coord[-1]] = row[detector_index]
    return detector_lattice


def extract_valid_detector_bits(detector_lattice, detector_lattice_coords):
    """Extract valid detector sites from a dense lattice in detector index order."""

    shape = _shape_of(detector_lattice)
    if shape is not None:
        if len(shape) < 2:
            raise ValueError("detector_lattice must include batch and lattice dimensions")
        lattice_shape = tuple(int(dim) for dim in shape[1:])
        coords = _validate_coords(detector_lattice_coords, lattice_shape)
        import numpy as np

        gathered = np.empty((int(shape[0]), len(coords)), dtype=detector_lattice.dtype)
        for detector_index, coord in enumerate(coords):
            gathered[:, detector_index] = detector_lattice[(slice(None), *coord)]
        return gathered

    rows = list(detector_lattice)
    if not rows:
        raise ValueError("detector_lattice must be non-empty")
    lattice_shape = _nested_shape(rows[0])
    coords = _validate_coords(detector_lattice_coords, lattice_shape)
    gathered = []
    for lattice in rows:
        row = []
        for coord in coords:
            value = lattice
            for axis_index in coord:
                value = value[axis_index]
            row.append(value)
        gathered.append(row)
    return gathered


def _nested_shape(value):
    shape = []
    current = value
    while isinstance(current, list):
        shape.append(len(current))
        if not current:
            break
        current = current[0]
    if not shape:
        raise ValueError("detector_lattice must have lattice dimensions")
    return tuple(shape)


def valid_site_mask(detector_lattice_shape, detector_lattice_coords):
    """Return a boolean mask for valid detector sites."""

    lattice_shape = _validate_lattice_shape(detector_lattice_shape)
    coords = _validate_coords(detector_lattice_coords, lattice_shape)
    import numpy as np

    mask = np.zeros(lattice_shape, dtype=bool)
    for coord in coords:
        mask[coord] = True
    return mask


def invalid_sites_are_zero(detector_lattice, detector_lattice_coords) -> bool:
    """Return whether all invalid detector lattice cells are zero/False."""

    shape = _shape_of(detector_lattice)
    import numpy as np

    if shape is None:
        array = np.asarray(detector_lattice)
    else:
        array = detector_lattice
    mask = valid_site_mask(tuple(int(dim) for dim in array.shape[1:]), detector_lattice_coords)
    for batch_index in range(int(array.shape[0])):
        if np.any(array[batch_index][~mask]):
            return False
    return True


__all__ = [
    "detector_bits_to_detector_lattice",
    "extract_valid_detector_bits",
    "invalid_sites_are_zero",
    "valid_site_mask",
]
