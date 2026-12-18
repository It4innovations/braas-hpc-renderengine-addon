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

"""Add-on preferences of BRaaS-HPC RenderEngine (stream codec, pixel format and viewport drawing)."""

import bpy

# the package name (also when the add-on is installed under a different module path)
ADDON_NAME = __package__ or 'braas_hpc_renderengine'

# reason why the render engine could not be registered (empty = OK), shown in the preferences
_library_error = ""


def set_library_error(message):
    """Remember why the native library could not be loaded (empty string clears it)."""
    global _library_error
    _library_error = message

#######################BRaaSHPCRenderEnginePreferences#########################################
pixsize_items = [
    ("0", "Auto (from server)", "Use the pixel format announced by the server. Older servers do not announce it: "
                                "8 bit RGBA (raw or GPUJPEG) is detected, other formats have to be selected here"),
    ("8", "8 (RGBA - BYTE)", ""),
    ("16", "16 (RGBA - HALF)", ""),
    ("32", "32 (RGBA - FLOAT)", ""),
]

# values match CODEC_* in braas_hpc_renderengine_dll
codec_items = [
    ("0", "Legacy", "Original protocol: raw pixels or GPUJPEG chosen by 'Use GPUJPEG' and 'Pixel Size' "
                    "(must match the server command line)"),
    ("1", "Raw Half (linear)", "Uncompressed half float scene linear pixels, Blender applies the color management"),
    ("2", "LHC (linear, GPU)", "Scene linear half float compressed on the GPU, lossless or near lossless "
                               "(Mantissa Bits), Blender applies the color management"),
    ("3", "GPUJPEG + server color management", "The server applies the scene color management "
                                                "(Display, View, Look, Exposure, Gamma) and streams GPUJPEG - "
                                                "fastest, display referred"),
]

display_items = [
    ("AUTO", "Auto", "OpenGL texture of the library when Blender uses the OpenGL GPU backend (fastest, "
                     "CUDA-OpenGL interop), Blender GPU module with the Metal and Vulkan backends"),
    ("GPU", "Blender GPU Module", "Copy every new frame into a texture of the Blender GPU module. Works with "
                                  "every GPU backend (OpenGL, Metal, Vulkan)"),
]

class BRaaSHPCRenderEnginePreferences(bpy.types.AddonPreferences):
    bl_idname = ADDON_NAME

    # braas_hpc_renderengine_port: bpy.props.IntProperty(
    #     name="Port",
    #     min=0,
    #     max=65565,
    #     default=8000
    # ) # type: ignore

    # braas_hpc_renderengine_server_name: bpy.props.StringProperty(
    #     name="Server",
    #     default="localhost"
    # ) # type: ignore

    braas_hpc_renderengine_pixsize: bpy.props.EnumProperty(
        name="Pixel Size",
        description="Pixel format of the frames sent by the server (Legacy codec). A server that announces "
                    "its pixel format is always followed, the setting is used for older servers",
        items=pixsize_items,
        default="0"
    ) # type: ignore

    braas_hpc_renderengine_use_gpujpeg: bpy.props.BoolProperty(
        name="Use GPUJPEG",
        description="The (older) server sends GPUJPEG compressed frames. Not needed with Auto or with "
                    "a server that announces its pixel format",
        default=False
    ) # type: ignore

    braas_hpc_renderengine_codec: bpy.props.EnumProperty(
        name="Stream Codec",
        description="How the server sends the rendered pixels (applied when the viewport render starts)",
        items=codec_items,
        default="0"
    ) # type: ignore

    braas_hpc_renderengine_lhc_bits: bpy.props.IntProperty(
        name="Mantissa Bits",
        description="LHC precision: 10 = lossless half float, 8 = max. relative error 0.2%, "
                    "6 = 0.8%. Fewer bits = smaller frames",
        min=1, max=10,
        default=10
    ) # type: ignore

    braas_hpc_renderengine_jpeg_quality: bpy.props.IntProperty(
        name="JPEG Quality",
        min=1, max=100,
        default=90
    ) # type: ignore

    braas_hpc_renderengine_display: bpy.props.EnumProperty(
        name="Viewport Drawing",
        description="How the received frames are drawn into the viewport (applied when the viewport render starts)",
        items=display_items,
        default="AUTO"
    ) # type: ignore

    def stream_quality(self):
        """Quality parameter of the selected codec (LHC mantissa bits / JPEG quality, 0 = default)."""
        if self.braas_hpc_renderengine_codec == "2":
            return self.braas_hpc_renderengine_lhc_bits
        if self.braas_hpc_renderengine_codec == "3":
            return self.braas_hpc_renderengine_jpeg_quality
        return 0

    def draw(self, context):
        layout = self.layout

        if _library_error:
            box = layout.box()
            box.alert = True
            box.label(text="The render engine cannot display frames:", icon='ERROR')
            draw_wrapped(box, _library_error)

        box = layout.box()
        # box.label(text='TCP Server:')
        col = box.column()
        col.prop(self, "braas_hpc_renderengine_codec", text="Stream Codec")
        if self.braas_hpc_renderengine_codec == "0":
            col.prop(self, "braas_hpc_renderengine_pixsize", text="Pixel Size")
            if self.braas_hpc_renderengine_pixsize != "0":
                col.prop(self, "braas_hpc_renderengine_use_gpujpeg", text="Use GPUJPEG")
        elif self.braas_hpc_renderengine_codec == "2":
            col.prop(self, "braas_hpc_renderengine_lhc_bits")
        elif self.braas_hpc_renderengine_codec == "3":
            col.prop(self, "braas_hpc_renderengine_jpeg_quality")
        col.prop(self, "braas_hpc_renderengine_display")
        # col.prop(self, "braas_hpc_renderengine_server_name", text="Server")
        # col.prop(self, "braas_hpc_renderengine_port", text="Port")

def draw_wrapped(layout, text, width=90):
    """Draw a long message as several labels."""
    import textwrap
    for line in textwrap.wrap(text, width):
        layout.label(text=line)

def ctx_preferences():
    """Blender preferences (bpy.context.preferences)."""
    return bpy.context.preferences

def preferences() -> BRaaSHPCRenderEnginePreferences:
    """Preferences of this add-on."""
    return ctx_preferences().addons[ADDON_NAME].preferences

def register():
    bpy.utils.register_class(BRaaSHPCRenderEnginePreferences)

def unregister():
    bpy.utils.unregister_class(BRaaSHPCRenderEnginePreferences)
