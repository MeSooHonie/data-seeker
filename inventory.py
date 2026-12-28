# Data Seeker · Jordan Holmes · See LICENSE for terms.
"""Read a local safetensors inventory without reading tensor payloads.

Format: https://github.com/safetensors/safetensors#format
Types: https://docs.rs/safetensors/latest/safetensors/tensor/enum.Dtype.html
Shard maps: https://huggingface.co/docs/transformers/main/en/models
"""
import argparse
from collections import Counter
import json
import math
import os
from pathlib import Path
import re
import stat
import sys

_BITS = {
    "F4": 4, "F6_E2M3": 6, "F6_E3M2": 6,
    "BOOL": 8, "U8": 8, "I8": 8, "F8_E4M3": 8, "F8_E5M2": 8, "F8_E8M0": 8,
    "F8_E4M3FNUZ": 8, "F8_E5M2FNUZ": 8,
    "I16": 16, "U16": 16, "F16": 16, "BF16": 16,
    "I32": 32, "U32": 32, "F32": 32,
    "I64": 64, "U64": 64, "F64": 64, "C64": 64,
}
_SHARD = re.compile(r"(.+)-([0-9]{1,8})-of-([0-9]{1,8})\.safetensors")
_LAYER = re.compile(r"(?:^|\.)(?:layers?|blocks?|h)\.[0-9]+(?=\.|$)")
_EXPERT = re.compile(r"(?:^|\.)experts?\.[0-9]+(?=\.|$)")
_MAX_HEADER = 8 * 1024**2
_MAX_TOTAL = 64 * 1024**2
_MAX_SHARDS = 2048
_MAX_TENSORS = 250_000
_LIMIT = 2**63 - 1


def _gb(value):
    """Decimal GB, without a rounding step at the capacity boundary."""
    s = str(value)
    if not re.fullmatch(r"[0-9]{1,9}(?:\.[0-9]{1,9})?", s):
        raise ValueError("Use decimal GB, up to nine places after the decimal point.")
    whole, _, fraction = s.partition(".")
    return int(whole) * 10**9 + int(fraction.ljust(9, "0"))


def _check(path):
    meta = path.lstat()
    if stat.S_ISLNK(meta.st_mode) or getattr(meta, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT:
        raise ValueError("Select real files and folders without links or junctions.")
    return meta


def _select(path):
    for parent in reversed(path.parents):
        _check(parent)
    kind = _check(path).st_mode
    files, maps = [], []
    if stat.S_ISREG(kind) and path.name.endswith(".safetensors"):
        files.append(path)
    elif stat.S_ISDIR(kind):
        with os.scandir(path) as items:
            for item in items:
                if item.name.endswith(".safetensors"):
                    files.append(Path(item.path))
                elif item.name.endswith(".safetensors.index.json"):
                    maps.append(Path(item.path))
                if len(files) > _MAX_SHARDS or len(maps) > 1:
                    raise ValueError("Select one model with up to 2048 shards and at most one map.")
    if not files:
        raise ValueError("Choose a .safetensors file or its containing directory.")
    matches = [_SHARD.fullmatch(f.name) for f in files]
    if len(files) > 1 or matches[0]:
        if not all(matches) or len({(m[1], m[3], len(m[2])) for m in matches}) != 1:
            raise ValueError("Mixed files. Select a single numbered shard family.")
        numbers = [int(m[2]) for m in matches]
        if int(matches[0][3]) != len(files) or sorted(numbers) != list(range(1, len(files)+1)):
            raise ValueError("Incomplete shard set. Select the directory containing all shards.")
    return sorted(files), maps[0] if maps else None


def _unique(pairs):
    obj = {}
    for key, value in pairs:
        if key in obj:
            raise ValueError("Duplicate JSON key.")
        obj[key] = value
    return obj


def _invalid(_):
    raise ValueError("Invalid non-finite JSON number.")


def _read(path, remaining, is_map=False):
    meta = _check(path)
    if not stat.S_ISREG(meta.st_mode):
        raise ValueError("Expected a regular safetensors file or map.")
    flags = (os.O_RDONLY | getattr(os, "O_BINARY", 0) |
             getattr(os, "O_NONBLOCK", 0) | getattr(os, "O_NOFOLLOW", 0))
    # Unbuffered reads prevent Python from prefetching any tensor values.
    with os.fdopen(os.open(path, flags), "rb", buffering=0) as stream:
        opened = os.fstat(stream.fileno())
        if not os.path.samestat(meta, opened) or not stat.S_ISREG(opened.st_mode):
            raise ValueError("Selected file changed during inspection.")
        size = opened.st_size
        prefix = 0 if is_map else 8
        head = b"" if is_map else stream.read(prefix)
        if len(head) != prefix:
            raise ValueError("Truncated safetensors length.")
        length = size if is_map else int.from_bytes(head, "little")
        if not 2 <= length <= min(_MAX_HEADER, remaining, size - prefix):
            raise ValueError("Invalid or excessive header. Limit 8 MiB each, 64 MiB combined.")
        raw = stream.read(length)
        after = os.fstat(stream.fileno())
        if (len(raw) != length or size != after.st_size or opened.st_mtime_ns != after.st_mtime_ns):
            raise ValueError("Short read or file changed during inspection.")
    if not is_map and (not raw.startswith(b"{") or not raw.rstrip(b" ").endswith(b"}")):
        raise ValueError("Invalid safetensors header framing.")
    try:
        obj = json.loads(raw.decode("utf-8"), object_pairs_hook=_unique, parse_constant=_invalid)
    except (UnicodeError, json.JSONDecodeError, RecursionError) as exc:
        raise ValueError("Invalid UTF-8 JSON header or index.") from exc
    if not isinstance(obj, dict):
        raise ValueError("Expected a JSON object.")
    return obj, length, size


def _natural(n):
    return type(n) is int and 0 <= n <= _LIMIT


def _tensors(header, payload):
    metadata = header.pop("__metadata__", {})
    if not isinstance(metadata, dict) or any(type(v) is not str for v in metadata.values()):
        raise ValueError("Safetensors metadata must map strings to strings.")
    if not header:
        raise ValueError("No tensors in selected file.")
    rows = []
    for name, item in header.items():
        if not 1 <= len(name) <= 1024 or not name.isprintable():
            raise ValueError("Tensor names must be printable and at most 1024 characters.")
        if not isinstance(item, dict) or set(item) != {"dtype", "shape", "data_offsets"}:
            raise ValueError("Each tensor needs dtype, shape and data_offsets.")
        dtype, shape, offsets = item["dtype"], item["shape"], item["data_offsets"]
        if not isinstance(dtype, str) or dtype not in _BITS:
            raise ValueError("Unknown or unsupported tensor dtype.")
        if not isinstance(shape, list) or len(shape) > 32 or not all(map(_natural, shape)):
            raise ValueError("Invalid tensor dimensions or rank over 32.")
        if not isinstance(offsets, list) or len(offsets) != 2 or not all(map(_natural, offsets)):
            raise ValueError("Invalid tensor offsets.")
        count = math.prod(shape)
        bits = count * _BITS[dtype]
        start, end = offsets
        if count > _LIMIT or bits % 8 or end - start != bits // 8 or end > payload:
            raise ValueError("Shape, dtype and byte extent disagree.")
        rows.append((start, end, name, dtype, count, shape))
    edge = 0
    for start, end, *_ in sorted(rows):
        if start != edge:
            raise ValueError("Gaps or overlapping tensor offsets.")
        edge = end
    if edge != payload:
        raise ValueError("Header does not cover the entire tensor payload.")
    return rows


def _group(name, pattern):
    hits = list(pattern.finditer(name))
    if len(hits) == 1:
        return name[:hits[0].end()]
    return None


def inspect_model(path, ram_gb=128, reserve_gb=16):
    """Inventory stored representations. Does not load, execute or verify weights."""
    ram, reserve = _gb(ram_gb), _gb(reserve_gb)
    if reserve >= ram:
        raise ValueError("Reserve less than the available RAM.")
    files, manifest = _select(Path(path).expanduser().absolute())
    available = ram - reserve
    remaining = _MAX_TOTAL
    storage = payload = elements = 0
    tensors, largest = {}, None
    layers, experts, types = Counter(), Counter(), Counter()
    for file in files:
        header, hsize, size = _read(file, remaining)
        remaining -= hsize
        storage += size
        nbytes = size - 8 - hsize
        payload += nbytes
        for start, end, name, dtype, count, shape in _tensors(header, nbytes):
            if name in tensors:
                raise ValueError("Duplicate tensor across shards.")
            tensors[name] = file.name
            if len(tensors) > _MAX_TENSORS:
                raise ValueError("More than 250000 tensors.")
            elements += count
            length = end - start
            types[dtype] += length
            if largest is None or length > largest["bytes"]:
                largest = dict(name=name, dtype=dtype, shape=shape, bytes=length)
            for pattern, groups in ((_LAYER, layers), (_EXPERT, experts)):
                key = _group(name, pattern)
                if key is not None:
                    groups[key] += length
    if manifest:
        index, _, _ = _read(manifest, remaining, is_map=True)
        # Never open filenames from JSON. Match to already inspected local files.
        if index.get("weight_map") != tensors:
            raise ValueError("The index weight_map does not exactly match the shard headers.")
    return dict(
        files=len(files), checked_weight_map=bool(manifest), tensors=len(tensors),
        file_bytes=storage, header_bytes=storage-payload, payload_bytes=payload,
        stored_elements=elements, largest_tensor=largest, dtype_bytes=dict(types),
        layer_bytes=dict(layers), expert_bytes=dict(experts),
        outside_named_layers_bytes=payload-sum(layers.values()),
        outside_named_experts_bytes=payload-sum(experts.values()),
        ram_bytes=ram, reserve_bytes=reserve, available_bytes=available,
        minimum_nonresident_bytes=max(0, payload-available),
        note=("Stored elements can be packed weights, scales or buffers. Layer and expert "
              "groups overlap. This is a raw storage bound, not a loading or inference test."))


def summary(report):
    lines = [
        f"{report['files']:,} files · {report['tensors']:,} tensors · "
        f"{report['stored_elements']:,} stored elements",
        f"Files {report['file_bytes']:,} bytes including {report['header_bytes']:,} header bytes",
        f"Tensor payload {report['payload_bytes']:,} bytes · {report['payload_bytes']/1e9:.6f} GB",
        f"Available for weights {report['available_bytes']:,} bytes after reserve",
        f"Minimum outside RAM at stored size {report['minimum_nonresident_bytes']:,} bytes",
        f"Largest tensor {report['largest_tensor']['name']} · {report['largest_tensor']['bytes']:,} bytes",
    ]
    for key, label in (("layer_bytes", "layers"), ("expert_bytes", "experts")):
        groups = report[key]
        if groups:
            biggest = max(groups, key=groups.get)
            lines.append(f"{len(groups):,} named {label} · largest {biggest} · {groups[biggest]:,} bytes")
    return "\n".join(lines + [report["note"]])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", help="Local file or directory with one complete model")
    parser.add_argument("--ram-gb", default="128", help="Total memory in decimal GB (default 128)")
    parser.add_argument("--reserve-gb", default="16", help="Memory for OS and runtime (default 16)")
    parser.add_argument("--json", action="store_true", help="Include all group totals")
    args = parser.parse_args()
    try:
        report = inspect_model(args.path, args.ram_gb, args.reserve_gb)
        print(json.dumps(report, indent=2, sort_keys=True) if args.json else summary(report))
    except (ValueError, OSError) as exc:
        print(f"Data Seeker inventory — {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
