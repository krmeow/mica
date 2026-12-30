"""Write a verified, reproducible ZIP before replacing any previous package."""

from pathlib import Path, PurePosixPath
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from .metadata import VERSION
from .resources import DIST, check_files


def write_zip(
    prefix, version, files, *, limit=None, smoke_test=None, include_dirs=False, executable_scripts=False
):
    if not VERSION.fullmatch(version):
        raise ValueError(f"Invalid version: {version}")
    check_files(files)
    DIST.mkdir(exist_ok=True)
    output = DIST / f"{prefix}-v{version}.zip"
    with TemporaryDirectory(dir=DIST) as tmp:
        archive = Path(tmp) / output.name
        directories = set()
        if include_dirs:
            directories = {f"{d}/" for name in files for d in PurePosixPath(name).parents if d.parts}
        with ZipFile(archive, "w") as package:
            for directory in sorted(directories):
                entry = ZipInfo(directory)
                entry.external_attr = (0o40755 << 16) | 0x10
                package.writestr(entry, b"")
            for path, data in sorted(files.items()):
                if "\\" in path or Path(path).is_absolute() or ".." in Path(path).parts:
                    raise ValueError(f"Unsafe package path: {path}")
                entry = ZipInfo(path)
                executable = executable_scripts and path.endswith(".py")
                entry.external_attr = (0o100755 if executable else 0o100644) << 16
                package.writestr(entry, data, compress_type=ZIP_DEFLATED)
        if limit and archive.stat().st_size >= limit:
            raise ValueError(f"{output.name} exceeds {limit} bytes")
        with ZipFile(archive) as package:
            if set(package.namelist()) != files.keys() | directories or package.testzip() is not None:
                raise ValueError(f"Archive integrity check failed: {archive}")
        if smoke_test:
            smoke_test(archive)
        archive.replace(output)
    for old in DIST.glob(f"{prefix}-v*.zip"):
        if old != output:
            old.unlink()
    print(output)
    return output
