#####################################################################################################################
# Copyright(C) 2011-2025 IT4Innovations National Supercomputing Center, VSB - Technical University of Ostrava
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

"""BRaaS-HPC RenderEngine: remote viewport rendering on HPC for Blender.

Registers the "BRaaS-HPC" render engine. In the Rendered viewport shading mode it sends the
camera to a remote render server over TCP and draws the frames it streams back. The network
protocol and the pixel codecs live in the native braas_hpc_renderengine library, which is
loaded through the bundled braas_hpc_renderengine_dll ctypes wrapper.

Modules:
    braas_hpc_renderengine_pref   - add-on preferences (stream codec, pixel size)
    braas_hpc_renderengine_render - render engine, viewport drawing and the Server panel
    braas_hpc_renderengine_scene  - bounding box of the remote data ("Load BBox")
"""

#####################################################################################################################
bl_info = {
    "name": "BRaaS-HPC-RenderEngine",
    "author": "Milan Jaros, Petr Strakos, Lubomir Riha",
    "description": "Remote viewport rendering on HPC (BRaaS-HPC render engine)",
    "blender": (5, 2, 0),
    "version": (5, 2, 1),
    "location": "Properties > Render > Render Engine: BRaaS-HPC",
    "warning": "",
    "doc_url": "https://github.com/It4innovations/braas-hpc-renderengine-addon",
    "category": "Render"
}
#####################################################################################################################

# True when the render engine was registered (the native library could be loaded)
_engine_registered = False


def register():
    global _engine_registered
    from . import braas_hpc_renderengine_pref

    braas_hpc_renderengine_pref.register()

    # The render engine needs the native library (braas_hpc_renderengine_dll in the add-on folder).
    # If it is missing or unsuitable (e.g. built without OpenGL), the engine is registered anyway and
    # shows the reason in the preferences, the Server panel and the viewport instead of a black viewport.
    try:
        from . import braas_hpc_renderengine_render
        from . import braas_hpc_renderengine_scene
    except (ImportError, OSError) as e:
        # report the original error, not only the fallback import
        message = f"{e.__context__}; {e}" if e.__context__ is not None else str(e)
        braas_hpc_renderengine_pref.set_library_error(message)
        print(f"BRaaS-HPC-RenderEngine: the render engine is not available: {message}")
        return

    library_error = braas_hpc_renderengine_render.library_error()
    braas_hpc_renderengine_pref.set_library_error(library_error)
    if library_error:
        print(f"BRaaS-HPC-RenderEngine: {library_error}")
    braas_hpc_renderengine_render.register()
    braas_hpc_renderengine_scene.register()
    _engine_registered = True


def unregister():
    global _engine_registered
    from . import braas_hpc_renderengine_pref

    # reverse order of register()
    if _engine_registered:
        from . import braas_hpc_renderengine_render
        from . import braas_hpc_renderengine_scene
        try:
            braas_hpc_renderengine_scene.unregister()
            braas_hpc_renderengine_render.unregister()
        except RuntimeError:
            pass
        _engine_registered = False

    try:
        braas_hpc_renderengine_pref.unregister()
    except RuntimeError:
        pass
