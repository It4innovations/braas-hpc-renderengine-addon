# BRaaS-HPC RenderEngine - Blender addon

## Overview

BRaaS-HPC RenderEngine is a Blender add-on that shows an interactive remote render in the Blender viewport. The render runs on a remote server, typically on a GPU node of an HPC cluster. The add-on sends the camera to the server over TCP/IP and draws the frames that the server streams back.

The server is started separately, for example with [BRaaS-HPC-Interactive](https://github.com/It4innovations/braas-hpc-interactive) in a cluster job. The network protocol and the pixel codecs are implemented in the native [braas-hpc-renderengine](https://github.com/It4innovations/braas-hpc-renderengine) library, which is included in the release zip.

The add-on is designed for scientific visualization, volumetric rendering and scenes that need more computing power than a workstation has.

## What is this for?

- **Remote HPC Rendering:** Use supercomputing resources for real-time viewport rendering
- **Scientific Visualization:** Render complex volumetric data and scientific datasets
- **Real-Time Preview:** See the remote render in the Blender viewport while you move the camera
- **Custom Rendering Pipelines:** Control the server with commands from a Blender text block

## Features

- **TCP/IP Server Connection:** Configurable server host and port
- **Viewport Integration:** The remote render is shown in the **Rendered** viewport shading mode
- **Pixel Format Negotiation:** The server announces its pixel format (8-bit, 16-bit half float or 32-bit float RGBA, raw or GPUJPEG) and the add-on follows it
- **Stream Codecs:** Raw half float, LHC (GPU compressed half float) or GPUJPEG with server-side color management
- **Camera Synchronization:** The Blender camera is sent to the server with every change
- **Bounding Box Visualization:** Create a box object with the bounds of the remote data
- **Command Script Integration:** Send commands to the server from a Blender text block
- **Frame Animation Support:** Multi-frame rendering with time steps
- **Status Line:** Remote and local frame rates, pixel format and frame size in the viewport
- **Clear Error Messages:** A missing library, a library without OpenGL, a wrong GPU backend or a lost connection is reported instead of a black viewport

## Requirements

- **Blender:** Version 5.2 or higher (tested with Blender 5.2.5 LTS and 5.3.0)
- **GPU backend: OpenGL.** The native library draws the frames into an OpenGL texture. Under Vulkan the viewport cannot be drawn. Blender 5.3 uses Vulkan by default: set *Edit > Preferences > System > Display Graphics > Backend* to **OpenGL** and restart Blender, or start Blender with `--gpu-backend opengl`
- **GPU:** NVIDIA GPU with a current driver. The library in the release zip uses CUDA (GPUJPEG, LHC and the CUDA-OpenGL interop that copies the frames into the texture)
- **Operating System:** Windows. The release zip contains the Windows library only; on Linux and macOS the library has to be built from source (see [Development](#development))
- **Python:** Included with Blender (Python 3.13)
- **Render server:** A running BRaaS-HPC RenderEngine server that you can reach over TCP, usually through an SSH tunnel
- **Dependencies:**
  - The [braas_hpc_renderengine_dll](https://github.com/It4innovations/braas-hpc-renderengine) package (Python wrapper + native library) inside the add-on folder. It is included in the release zip

## Installation

### Step 1: Download

Download `braas-hpc-renderengine-v5.2.0.zip` from https://github.com/It4innovations/braas-hpc-renderengine-addon/releases

Do not use the source code zip that GitHub generates: it does not contain the native library.

### Step 2: Install and Enable the Add-on

1. Open Blender (version 5.2 or higher) with the OpenGL backend (see [Requirements](#requirements))
2. Go to `Edit > Preferences > Add-ons`
3. Open the drop-down menu (**˅**) in the top-right corner and choose **Install from Disk...**
4. Select `braas-hpc-renderengine-v5.2.0.zip` and install it
5. Check the box next to **BRaaS-HPC-RenderEngine** to enable the add-on

The zip contains the folder `braas_hpc_renderengine/` with the add-on and the native library package `braas_hpc_renderengine_dll/` (`braas_hpc_renderengine.dll`, `gpujpeg.dll`).

If the native library cannot be used (it is missing, built for another platform or built without OpenGL), the add-on is still enabled. It shows the reason in the add-on preferences, in the **Server** panel and in the viewport instead of a black viewport.

### Step 3: Configure Add-on Preferences

Expand the add-on in `Edit > Preferences > Add-ons`. The settings apply when the viewport render starts.

- **Stream Codec:** How the server sends the pixels. The codec must be supported by the library on both sides:
  - **Legacy** (default): Original protocol. Raw pixels or GPUJPEG in the pixel format of the server
  - **Raw Half (linear):** Uncompressed half float scene linear pixels. Blender applies the color management
  - **LHC (linear, GPU):** Scene linear half float, compressed on the GPU. **Mantissa Bits**: 10 = lossless, 8 = max. relative error 0.2%, 6 = 0.8%. Fewer bits = smaller frames
  - **GPUJPEG + server color management:** The server applies the scene color management (Display, View, Look, Exposure, Gamma) and streams JPEG (**JPEG Quality**). Fastest, display referred
- **Pixel Size** (Legacy codec only): **Auto (from server)** (default), **8 (RGBA - BYTE)**, **16 (RGBA - HALF)** or **32 (RGBA - FLOAT)**
  - A server that announces its pixel format is always followed, whatever you select here.
  - Older servers do not announce it. With **Auto**, 8-bit RGBA (raw or GPUJPEG) is detected; a larger format stops the render with an error message. In that case select the pixel size of the server here.
- **Use GPUJPEG** (only with a fixed **Pixel Size**): The older server sends GPUJPEG compressed frames. Not needed with **Auto**

## How to Use

### Select the Render Engine

1. Open the **Render Properties** tab in the Properties editor
2. In the **Render Engine** drop-down, select **BRaaS-HPC**

### Configure the Server Connection

The **Server** panel in the **Render Properties** tab has these settings:

1. **TCP Server:**
   - **Server:** Host name or IP address of the render server (default: `localhost`)
   - **Port:** TCP port of the render server (default: `8000`)

   The connection is neither authenticated nor encrypted. For a render server on an HPC cluster, use an SSH tunnel and connect to `localhost`, for example `ssh -L 8000:<compute-node>:8000 <login-node>`. BRaaS-HPC-Interactive creates the tunnel for you and uses the **Port** set here.

2. **Width / Height:** The current viewport resolution (read-only)

3. **Command Script:** A Blender text block with commands for the server. The text is sent as plain text whenever it changes

### Start the Viewport Render

1. Start the render server
2. In the 3D viewport, press `Z` and choose **Rendered** (or click the rightmost shading button in the viewport header)
3. The add-on connects to the server, sends the camera and shows the frames that the server streams back
4. Move the camera: the server renders the new view

To reconnect, for example after the server was restarted, switch the viewport shading to **Solid** and back to **Rendered**.

### Load the Bounding Box

When the add-on is connected, the **Server** panel shows the **Load BBox** button. It creates the object **BRaaS-HPC BBOX**, a box (edges only) with the bounds of the data on the server.

### Status Line

While rendering, the viewport shows:

- **Time:** Time since the render started
- **Samples:** Number of samples rendered by the server
- **FPS (r):** Frame rate of the remote server
- **FPS:** Local display frame rate
- **Pixels:** Pixel format of the received frames (8, 16 or 32 bit; `GPUJPEG` with the Legacy codec when the frames are JPEG compressed)
- **Frame:** Size of the last received frame in MB

### Animation Rendering

For multi-frame data:

1. Set **Time Steps** (`scene.braas_hpc_renderengine.server_settings.timesteps`). It is not shown in the panel; set it, for example, in the Python console
2. The add-on selects the time step from the current frame (`frame % timesteps`)
3. Scrub the timeline to see different frames

### Troubleshooting

Errors are shown in the **Server** panel (box **BRaaS-HPC error:**), in the viewport status line and in the system console (*Window > Toggle System Console*).

- **"Blender uses the VULKAN GPU backend ..."**: Start Blender with `--gpu-backend opengl`, or set *Edit > Preferences > System > Display Graphics > Backend* to **OpenGL** and restart Blender.
- **"The native library is missing ..."**: The add-on folder has no `braas_hpc_renderengine_dll` package. Install the add-on from the release zip, not from the source code zip.
- **"Cannot load the BRaaS-HPC render engine library ..."**: The library or one of its dependencies cannot be loaded. Check that you use Windows and an NVIDIA GPU with a current driver, and reinstall the add-on from the release zip.
- **"The native library was built without OpenGL support ..."**: The library cannot draw into the viewport. Install the add-on from the release zip or rebuild the library with `-DWITH_CLIENT_EPOXY=ON`.
- **"Cannot connect to the server ..." / "Cannot send to the server ..." / "Connection to the server ... lost"**: The server is not running, the port is wrong or the SSH tunnel is closed. Check **Server** and **Port**, restart the server or the tunnel, then switch the viewport to **Solid** and back to **Rendered**.
- **"Pixel format mismatch: the server does not announce its pixel format ..."**: An older server sends frames larger than 8-bit RGBA. Select its **Pixel Size** (and **Use GPUJPEG**) instead of **Auto** in the add-on preferences.
- **Black viewport, no error**: Make sure the server is rendering and the Blender window runs on the NVIDIA GPU. On laptops with two GPUs, set Blender to the high-performance NVIDIA GPU in the NVIDIA Control Panel or in the Windows graphics settings.
- **Stream codec not supported**: If the library does not support the selected **Stream Codec**, the add-on falls back to **Legacy** and writes a message to the system console.

## Architecture

### Key Components

1. **`__init__.py`**
   - Main add-on entry point
   - Registers the add-on; reports why the render engine cannot display frames if the native library is unusable

2. **`braas_hpc_renderengine_pref.py`**
   - Add-on preferences (stream codec, pixel size, GPUJPEG, LHC mantissa bits, JPEG quality)

3. **`braas_hpc_renderengine_render.py`**
   - Render engine **BRaaS-HPC** and the **Server** panel
   - TCP/IP communication with the remote server (through the native library)
   - Camera synchronization
   - Viewport drawing of the frame texture
   - Rendering loop in a background thread
   - Checks of the library and the GPU backend, error messages

4. **`braas_hpc_renderengine_scene.py`**
   - Bounding box of the remote data (**Load BBox**)

5. **`braas_hpc_renderengine_dll/`** (release zip only)
   - Python wrapper (ctypes) and the native library from [braas-hpc-renderengine](https://github.com/It4innovations/braas-hpc-renderengine)

### Rendering Pipeline

1. **Initialization:** Connect to the remote server via TCP/IP
2. **Synchronization:** Send camera parameters and scene settings
3. **Command Execution:** Send the command script (if specified and changed)
4. **Rendering:** The remote server renders the frame
5. **Pixel Format:** The server announces the pixel format; the library adapts its buffers
6. **Data Transfer:** Receive the pixels via TCP/IP and decode them on the GPU (GPUJPEG, LHC)
7. **Display:** Copy the frame into an OpenGL texture and draw it in the viewport
8. **Iteration:** Continuously update on camera/scene changes

# License
This software is licensed under the terms of the [GNU General Public License v3.0 or later](https://github.com/It4innovations/braas-hpc-renderengine-addon/blob/main/LICENSE).


# Acknowledgement
This work was supported by the Ministry of Education, Youth and Sports of the Czech Republic through the e-INFRA CZ (ID:90254).

This work was supported by the SPACE project. This project has received funding from the European High- Performance Computing Joint Undertaking (JU) under grant agreement No 101093441. This project has received funding from the Ministry of Education, Youth and Sports of the Czech Republic (ID: MC2304).

# Development
AI agent harnesses were used for selected development, testing, and optimization tasks.

## Building the Release Zip

The native library is not part of this repository. Build it from [braas-hpc-renderengine](https://github.com/It4innovations/braas-hpc-renderengine) with `-DWITH_CLIENT_EPOXY=ON` (OpenGL, required for the viewport). The library in the release zip is also built with GPUJPEG (`-DWITH_CLIENT_GPUJPEG=ON`, CUDA). Then package the add-on with `make_release.py`:

```bash
python make_release.py --lib <build>/src/Release --gpujpeg <build>/submodules/braas-hpc-gpujpeg/Release
```

The script:

- reads the version from `bl_info` in `addons/braas_hpc_renderengine/__init__.py`
- takes the wrapper `python/braas_hpc_renderengine_dll` from a `braas-hpc-renderengine` checkout next to this repository
- adds the library (`braas_hpc_renderengine.dll`, plus `gpujpeg.dll` when built with GPUJPEG; `.so`/`.dylib` on Linux/macOS)
- refuses a library built without OpenGL and warns about a library without pixel format negotiation
- writes the zip to `dist/` (for 5.2.0: `braas-hpc-renderengine-v5.2.0.zip` with the folder `braas_hpc_renderengine/`)

Options:

| Option | Description |
|--------|-------------|
| `--lib <dir>` | Directory with the built library, e.g. `<build>/src/Release` or `<install>/bin` (required) |
| `--gpujpeg <dir>` | Directory with the GPUJPEG library when it is not next to the main library |
| `--renderengine <dir>` | `braas-hpc-renderengine` checkout (default: `../braas-hpc-renderengine`) |
| `--out <dir>` | Output directory of the zip (default: `dist`) |
| `--in-place` | Also copy the package into `addons/braas_hpc_renderengine/` for development (ignored by git) |
| `--allow-no-opengl` | Package a library built without `WITH_CLIENT_EPOXY` (it cannot draw into the viewport) |

The `dist/` directory and the package `addons/braas_hpc_renderengine/braas_hpc_renderengine_dll/` are ignored by git.
