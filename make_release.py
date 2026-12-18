#####################################################################################################################
# Copyright(C) 2011-2026 IT4Innovations National Supercomputing Center, VSB - Technical University of Ostrava
#
# This program is free software : you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with this program.  If not, see <https://www.gnu.org/licenses/>.
#
#####################################################################################################################

"""Build the release zip of the add-on, including the native library.

The add-on needs the braas_hpc_renderengine_dll package (ctypes wrapper + native library) inside its folder.
The binaries are not kept in this repository: this script takes the wrapper from a braas-hpc-renderengine
checkout and the library from its build/install directory and writes

    dist/braas-hpc-renderengine-v<version>.zip
        braas_hpc_renderengine/...                         (add-on sources)
        braas_hpc_renderengine/braas_hpc_renderengine_dll/ (__init__.py + library + dependencies)

Usage:
    python make_release.py --lib <dir with braas_hpc_renderengine.dll [gpujpeg.dll]>
                           [--renderengine <braas-hpc-renderengine checkout>] [--out dist] [--in-place]
                           [--allow-no-opengl]

--lib            directory with the built library, e.g. <build>/src/Release or <install>/bin; gpujpeg.dll
                 (libgpujpeg.so) is taken from there or from --gpujpeg
--gpujpeg        directory with the GPUJPEG library when it is not next to the main library
--renderengine   checkout of braas-hpc-renderengine (default: ../braas-hpc-renderengine next to this repository)
--in-place       also copy the package into addons/braas_hpc_renderengine/ (development, ignored by git)
--allow-no-opengl  package a library built without WITH_CLIENT_EPOXY (it cannot draw into the viewport)
"""

import argparse
import ast
import os
import shutil
import subprocess
import sys
import tempfile
import zipfile

ROOT = os.path.dirname(os.path.abspath(__file__))
ADDON_NAME = "braas_hpc_renderengine"
ZIP_NAME = "braas-hpc-renderengine"
ADDON_DIR = os.path.join(ROOT, "addons", ADDON_NAME)
PACKAGE = "braas_hpc_renderengine_dll"

if sys.platform == "win32":
    LIBRARY, DEPENDENCIES = "braas_hpc_renderengine.dll", ["gpujpeg.dll"]
elif sys.platform == "darwin":
    LIBRARY, DEPENDENCIES = "libbraas_hpc_renderengine.dylib", ["libgpujpeg.dylib"]
else:
    LIBRARY, DEPENDENCIES = "libbraas_hpc_renderengine.so", ["libgpujpeg.so"]


def addon_version():
    """bl_info["version"] of the add-on as "x.y.z"."""
    with open(os.path.join(ADDON_DIR, "__init__.py"), encoding="utf-8") as f:
        tree = ast.parse(f.read())
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(getattr(t, "id", "") == "bl_info" for t in node.targets):
            return ".".join(str(v) for v in ast.literal_eval(node.value)["version"])
    raise SystemExit("bl_info not found in the add-on")


def stage_package(dest, wrapper_dir, lib_dir, gpujpeg_dir):
    """Copy the wrapper, the library and its dependencies into dest/braas_hpc_renderengine_dll."""
    pkg = os.path.join(dest, PACKAGE)
    os.makedirs(pkg, exist_ok=True)
    shutil.copy2(os.path.join(wrapper_dir, "__init__.py"), pkg)

    library = os.path.join(lib_dir, LIBRARY)
    if not os.path.isfile(library):
        raise SystemExit(f"library not found: {library}")
    shutil.copy2(library, pkg)

    for name in DEPENDENCIES:
        for d in (lib_dir, gpujpeg_dir):
            if d and os.path.isfile(os.path.join(d, name)):
                shutil.copy2(os.path.join(d, name), pkg)
                break
    return pkg


def check_package(stage_dir):
    """Build features of the staged library (FEATURE_* bit mask of the wrapper), None if unknown.

    The library is loaded in a separate Python. Outside Blender this may fail because of a runtime
    dependency that comes with Blender (epoxy): then OpenGL support is recognized by the epoxy import.
    """
    code = ("import sys; sys.path.insert(0, sys.argv[1]); import " + PACKAGE + " as m; "
            "print(m.get_build_features() if hasattr(m, 'get_build_features') else -1)")
    r = subprocess.run([sys.executable, "-c", code, stage_dir], capture_output=True, text=True)
    if r.returncode == 0:
        return int(r.stdout.strip().splitlines()[-1])

    with open(os.path.join(stage_dir, PACKAGE, LIBRARY), "rb") as f:
        binary = f.read()
    uses_epoxy = b"epoxy" in binary
    print("note: the library cannot be loaded outside Blender (" +
          (r.stderr.strip().splitlines() or ["?"])[-1] + "), " +
          ("it links epoxy (OpenGL)" if uses_epoxy else "it does not link epoxy"))
    return (1 if uses_epoxy else 0) | (32 if b"get_build_features" in binary else 0)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--lib", required=True, help="directory with the built library")
    parser.add_argument("--gpujpeg", default=None, help="directory with the GPUJPEG library")
    parser.add_argument("--renderengine", default=os.path.join(os.path.dirname(ROOT), "braas-hpc-renderengine"),
                        help="braas-hpc-renderengine checkout (for python/braas_hpc_renderengine_dll)")
    parser.add_argument("--out", default=os.path.join(ROOT, "dist"), help="output directory of the zip")
    parser.add_argument("--in-place", action="store_true", help="also copy the package into the add-on folder")
    parser.add_argument("--allow-no-opengl", action="store_true", help="accept a library without OpenGL")
    args = parser.parse_args()

    wrapper_dir = os.path.join(args.renderengine, "python", PACKAGE)
    if not os.path.isfile(os.path.join(wrapper_dir, "__init__.py")):
        raise SystemExit(f"wrapper not found: {wrapper_dir}")

    version = addon_version()
    with tempfile.TemporaryDirectory() as tmp:
        stage_package(tmp, wrapper_dir, args.lib, args.gpujpeg)

        features = check_package(tmp)
        if features is not None and features >= 0:
            print(f"library features: {features:#x}")
            if not features & 1 and not args.allow_no_opengl:
                raise SystemExit("the library is built without OpenGL (WITH_CLIENT_EPOXY=OFF): the viewport would "
                                 "stay black. Rebuild it with -DWITH_CLIENT_EPOXY=ON (or pass --allow-no-opengl)")
            if not features & 32:
                print("warning: the library does not negotiate the pixel format (older version)")

        os.makedirs(args.out, exist_ok=True)
        zip_path = os.path.join(args.out, f"{ZIP_NAME}-v{version}.zip")
        with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as z:
            for base, dirs, files in os.walk(ADDON_DIR):
                dirs[:] = [d for d in dirs if d not in ("__pycache__", PACKAGE)]
                for name in files:
                    if name.endswith((".pyc", ".pyo")):
                        continue
                    path = os.path.join(base, name)
                    z.write(path, os.path.join(ADDON_NAME, os.path.relpath(path, ADDON_DIR)))
            for name in sorted(os.listdir(os.path.join(tmp, PACKAGE))):
                if name == "__pycache__":
                    continue
                z.write(os.path.join(tmp, PACKAGE, name), os.path.join(ADDON_NAME, PACKAGE, name))
        print(f"written {zip_path}")

        if args.in_place:
            dest = os.path.join(ADDON_DIR, PACKAGE)
            shutil.rmtree(dest, ignore_errors=True)
            shutil.copytree(os.path.join(tmp, PACKAGE), dest, ignore=shutil.ignore_patterns("__pycache__"))
            print(f"copied into {dest}")


if __name__ == "__main__":
    main()
