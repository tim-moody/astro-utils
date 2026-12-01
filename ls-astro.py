import argparse
import json
import sys
from pathlib import Path

from astropy.io import fits

ROOT_DIR = Path(r"D:\AstroPhotography\Capture2")
TELESCOPE_NAMES = ("ES100", "HD925")
TARGET_KEYWORDS = ("OBJECT", "TARGET")
FITS_SUFFIXES = (".fits", ".fit", ".fts")
JSON_FILENAME = "DSO-Objects.json"


def main(args=None):
    parser = argparse.ArgumentParser(
        description="List deep-sky objects found in captured FITS files."
    )
    parser.add_argument(
        "-f",
        "--force",
        action="store_true",
        help="Recreate the JSON index even if no date directory is new.",
    )
    parser.add_argument(
        "-o",
        "--object",
        dest="object_name",
        help="Only display the named object.",
    )
    parsed_args = parser.parse_args(args)

    try:
        index = get_index(parsed_args.force)
    except (OSError, ValueError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    print_index(index, parsed_args.object_name)
    return 0


def latest_date_name(date_names):
    return max(date_names, key=str.casefold, default="")


def get_index(force=False):
    if not ROOT_DIR.is_dir():
        raise FileNotFoundError(f"Search directory does not exist: {ROOT_DIR}")

    json_path = ROOT_DIR / JSON_FILENAME
    index = read_index(json_path)

    telescope_names = get_telescope_names()
    date_names = get_date_names(telescope_names)
    latest_date = latest_date_name(date_names)
    last_processed = index.get("last_date_processed", "")

    should_build = force or not json_path.is_file()
    if not should_build and latest_date:
        should_build = latest_date.casefold() > str(last_processed).casefold()

    if should_build:
        index = build_index(telescope_names, date_names)
        write_index(json_path, index)

    index.setdefault("telescopes", telescope_names)
    index.setdefault("objects", {})
    return index


def read_index(json_path):
    if not json_path.is_file():
        return {}

    try:
        with json_path.open("r", encoding="utf-8") as handle:
            index = json.load(handle)
    except json.JSONDecodeError as exc:
        raise ValueError(f"Invalid JSON index {json_path}: {exc}") from exc
    if not isinstance(index, dict):
        raise ValueError(f"Invalid JSON index {json_path}: root value must be an object")
    return index


def get_telescope_names():
    return [
        telescope_name
        for telescope_name in TELESCOPE_NAMES
        if (ROOT_DIR / telescope_name).is_dir()
    ]


def add_object_locations(
    objects,
    object_names,
    telescope_name,
    date_name,
    light_name,
    filter_name=None,
):
    relative_parts = [telescope_name, date_name, light_name]
    if filter_name:
        relative_parts.append(filter_name)
    location = str(Path(*relative_parts))

    for object_name in object_names:
        entries = objects.setdefault(object_name, [])
        if location not in entries:
            entries.append(location)


def get_date_names(telescope_names):
    date_names = set()
    for telescope_name in telescope_names:
        telescope_dir = ROOT_DIR / telescope_name
        for date_dir in telescope_dir.iterdir():
            if date_dir.is_dir():
                date_names.add(date_dir.name)
    return sorted(date_names)


def build_index(telescope_names, date_names):
    objects = {}

    for telescope_name in telescope_names:
        telescope_dir = ROOT_DIR / telescope_name
        for date_dir in telescope_dir.iterdir():
            if not date_dir.is_dir():
                continue

            light_dir = date_dir / "LIGHT"
            if not light_dir.is_dir():
                continue

            scan_directories = [
                path for path in light_dir.iterdir() if path.is_dir()
            ]
            if scan_directories:
                for filter_dir in scan_directories:
                    add_object_locations(
                        objects,
                        get_object_names(filter_dir),
                        telescope_name,
                        date_dir.name,
                        "LIGHT",
                        filter_dir.name,
                    )
            else:
                add_object_locations(
                    objects,
                    get_object_names(light_dir),
                    telescope_name,
                    date_dir.name,
                    "LIGHT",
                )

    for entries in objects.values():
        entries.sort(key=str.casefold)

    return {
        "last_date_processed": latest_date_name(date_names),
        "telescopes": telescope_names,
        "objects": objects,
    }


def get_object_names(directory):
    object_names = set()
    for file_path in directory.iterdir():
        if not file_path.is_file() or not is_fits_file(file_path.name):
            continue
        try:
            object_name = read_object_name(file_path)
        except (OSError, ValueError) as exc:
            print(f"Warning: could not read {file_path}: {exc}", file=sys.stderr)
            continue
        if object_name:
            object_names.add(object_name)
    return sorted(object_names, key=str.casefold)


def is_fits_file(filename):
    name = filename.lower()
    if name.endswith(".gz"):
        name = name[:-3]
    return name.endswith(FITS_SUFFIXES)


def read_object_name(file_path):
    header = fits.getheader(file_path, ext=0)
    for keyword in TARGET_KEYWORDS:
        value = header.get(keyword)
        if value is not None and str(value).strip():
            return str(value).strip()
    return None


def write_index(json_path, index):
    temporary_path = json_path.with_name(json_path.name + ".tmp")
    with temporary_path.open("w", encoding="utf-8") as handle:
        json.dump(index, handle, indent=2, ensure_ascii=False)
        handle.write("\n")
    temporary_path.replace(json_path)


def print_index(index, object_name=None):
    objects = index.get("objects", {})
    if not isinstance(objects, dict):
        print("Error: JSON index has an invalid objects value", file=sys.stderr)
        return

    if object_name:
        matches = [
            name
            for name in objects
            if str(name).casefold() == object_name.casefold()
        ]
        if not matches:
            return
        names = sorted(matches, key=str.casefold)
    else:
        names = sorted(objects, key=str.casefold)

    for name in names:
        print(name)
        entries = objects[name]
        if not isinstance(entries, list):
            continue

        for entry in entries:
            print(f"  {entry}")


if __name__ == "__main__":
    raise SystemExit(main())
