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

import bpy

ADDON_NAME = 'braas_hpc_renderengine'

#######################BRaaSHPCRenderEnginePreferences#########################################
pixsize_items = [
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
        items=pixsize_items,
        default="8"
    ) # type: ignore

    braas_hpc_renderengine_use_gpujpeg: bpy.props.BoolProperty(
        name="Use GPUJPEG",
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

    def stream_quality(self):
        if self.braas_hpc_renderengine_codec == "2":
            return self.braas_hpc_renderengine_lhc_bits
        if self.braas_hpc_renderengine_codec == "3":
            return self.braas_hpc_renderengine_jpeg_quality
        return 0

    def draw(self, context):
        layout = self.layout

        box = layout.box()
        # box.label(text='TCP Server:')
        col = box.column()
        col.prop(self, "braas_hpc_renderengine_codec", text="Stream Codec")
        if self.braas_hpc_renderengine_codec == "0":
            col.prop(self, "braas_hpc_renderengine_use_gpujpeg", text="Use GPUJPEG")
            col.prop(self, "braas_hpc_renderengine_pixsize", text="Pixel Size")
        elif self.braas_hpc_renderengine_codec == "2":
            col.prop(self, "braas_hpc_renderengine_lhc_bits")
        elif self.braas_hpc_renderengine_codec == "3":
            col.prop(self, "braas_hpc_renderengine_jpeg_quality")
        # col.prop(self, "braas_hpc_renderengine_server_name", text="Server")
        # col.prop(self, "braas_hpc_renderengine_port", text="Port")

def ctx_preferences():
    try:
        return bpy.context.preferences
    except AttributeError:
        return bpy.context.user_preferences

def preferences() -> BRaaSHPCRenderEnginePreferences:
    return ctx_preferences().addons[ADDON_NAME].preferences

def register():
    bpy.utils.register_class(BRaaSHPCRenderEnginePreferences)
    pass

def unregister():
    bpy.utils.unregister_class(BRaaSHPCRenderEnginePreferences)
    pass
