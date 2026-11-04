import argparse
import os
import sys
from pathlib import Path

from astropy.io import fits

ROOT_DIR = Path(r'D:\AstroPhotography\Capture2\HD925')

TARGET_KEYWORDS = ("OBJECT", "TARGET")
FITS_SUFFIXES = (".fits", ".fit", ".fts")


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


def print_objects_by_directory(root_dir=ROOT_DIR, object_filter=None):
    if not root_dir.is_dir():
        raise FileNotFoundError(f"Search directory does not exist: {root_dir}")

    normalized_filter = object_filter.casefold() if object_filter else None
    matching_directories = []
    matching_objects = set()

    for dirpath, _, filenames in os.walk(root_dir):
        fits_files = [name for name in filenames if is_fits_file(name)]
        if not fits_files:
            continue

        objects = set()
        for filename in fits_files:
            file_path = Path(dirpath) / filename
            try:
                object_name = read_object_name(file_path)
                if object_name:
                    objects.add(object_name)
            except (OSError, ValueError) as exc:
                print(
                    f"Warning: could not read {file_path}: {exc}",
                    file=sys.stderr,
                )

        if not objects:
            continue

        if normalized_filter is not None:
            matching_names = {
                name for name in objects if normalized_filter in name.casefold()
            }
            if matching_names:
                matching_objects.update(matching_names)
                matching_directories.append(dirpath)
            continue

        if objects:
            print(f"\nDirectory: {dirpath}")
            for name in sorted(objects):
                print(f"  {name}")

    if normalized_filter is not None and matching_objects:
        for name in sorted(matching_objects):
            print(f"Object: {name}")
        print("Directories:")
        for dirpath in matching_directories:
            print(f"  {dirpath}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="List FITS objects by directory."
    )
    parser.add_argument(
        "--object",
        dest="object_filter",
        help="Only show directories containing an object with this case-insensitive substring.",
    )
    args = parser.parse_args()
    print_objects_by_directory(object_filter=args.object_filter)