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
- **Every GPU Backend:** OpenGL, Vulkan and Metal (macOS). With OpenGL the library draws into its own OpenGL texture; with Vulkan and Metal the frames are drawn through the Blender GPU module
- **Clear Error Messages:** A missing or unusable library or a lost connection is reported instead of a black viewport

## Requirements

- **Blender:** Version 5.2 or higher (tested with Blender 5.2.5 LTS and 5.3.0)
- **GPU backend:** any (OpenGL, Vulkan, Metal). With OpenGL the native library draws the frames into an OpenGL texture (CUDA-OpenGL interop on the GPU, fastest). With Vulkan (the default of Blender 5.3) and Metal (macOS) the frames are copied into a texture of the Blender GPU module, see **Viewport Drawing** in [Step 3](#step-3-configure-add-on-preferences)
- **Operating System and GPU:** There is one release zip per platform:
  - **Windows x64:** NVIDIA GPU with a current driver. The library uses CUDA (GPUJPEG, LHC and the CUDA-OpenGL interop that copies the frames into the texture). If the OpenGL of Blender does not run on the NVIDIA GPU, the frames are copied through the CPU instead of the interop
  - **Linux x64** (glibc 2.28 or newer): NVIDIA GPU with a current driver, CUDA as on Windows
  - **macOS arm64** (macOS 11.2 or newer): the library is built without CUDA (codecs **Legacy** with raw pixels and **Raw Half**). Blender on macOS uses the Metal GPU backend; the frames are drawn through the Blender GPU module
- **Python:** Included with Blender (Python 3.13)
- **Render server:** A running BRaaS-HPC RenderEngine server that you can reach over TCP, usually through an SSH tunnel
- **Dependencies:**
  - The [braas_hpc_renderengine_dll](https://github.com/It4innovations/braas-hpc-renderengine) package (Python wrapper + native library) inside the add-on folder. It is included in the release zip

## Installation

### Step 1: Download

Download the zip for your platform from https://github.com/It4innovations/braas-hpc-renderengine-addon/releases:

| Platform | Zip |
|----------|-----|
| Windows x64 | `braas-hpc-renderengine-addon-v5.2.1-windows-x64.zip` |
| Linux x64 | `braas-hpc-renderengine-addon-v5.2.1-linux-x64.zip` |
| macOS arm64 | `braas-hpc-renderengine-addon-v5.2.1-macos-arm64.zip` |

Do not use the source code zip that GitHub generates: it does not contain the native library.

### Step 2: Install and Enable the Add-on

1. Open Blender (version 5.2 or higher)
2. Go to `Edit > Preferences > Add-ons`
3. Open the drop-down menu (**˅**) in the top-right corner and choose **Install from Disk...**
4. Select the zip for your platform and install it
5. Check the box next to **BRaaS-HPC-RenderEngine** to enable the add-on

The zip contains the folder `braas_hpc_renderengine/` with the add-on and the native library package `braas_hpc_renderengine_dll/`:

- Windows: `braas_hpc_renderengine.dll` and `gpujpeg.dll`
- Linux: `libbraas_hpc_renderengine.so` (GPUJPEG, CUDA runtime and libepoxy are linked into it)
- macOS: `libbraas_hpc_renderengine.dylib` (libepoxy is linked into it)

If the native library cannot be used (it is missing, built for another platform, or too old to draw the frames), the add-on is still enabled. It shows the reason in the add-on preferences, in the **Server** panel and in the viewport instead of a black viewport.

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
- **Viewport Drawing:**
  - **Auto** (default): with the OpenGL GPU backend the library draws into its own OpenGL texture (fastest); with Vulkan and Metal the Blender GPU module is used
  - **Blender GPU Module:** every new frame is copied into a texture of the Blender GPU module (works with every GPU backend; the frame is copied through the CPU, a few milliseconds per frame)
  - The viewport status line shows `Draw: GPU module` when the GPU module is used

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

- **"Blender uses the VULKAN GPU backend, but the installed native library can draw the frames only with OpenGL ..."**: The library is from an older release and has no `copy_pixels()` for the Blender GPU module. Install the add-on from the current release zip, or start Blender with `--gpu-backend opengl`.
- **"The native library is missing ..."**: The add-on folder has no `braas_hpc_renderengine_dll` package. Install the add-on from the release zip, not from the source code zip.
- **"Cannot load the BRaaS-HPC render engine library ..."**: The library or one of its dependencies cannot be loaded. Check that you installed the zip for your platform and, on Windows and Linux, that you use an NVIDIA GPU with a current driver. Then reinstall the add-on from the release zip.
- **"The native library was built without OpenGL support ... and is too old ..."**: The library can neither draw into an OpenGL texture nor hand the frames over to the Blender GPU module. Install the add-on from the release zip.
- **"Cannot connect to the server ..." / "Cannot send to the server ..." / "Connection to the server ... lost"**: The server is not running, the port is wrong or the SSH tunnel is closed. Check **Server** and **Port**, restart the server or the tunnel, then switch the viewport to **Solid** and back to **Rendered**.
- **"Pixel format mismatch: the server does not announce its pixel format ..."**: An older server sends frames larger than 8-bit RGBA. Select its **Pixel Size** (and **Use GPUJPEG**) instead of **Auto** in the add-on preferences.
- **The first GPUJPEG frames take long**: The first use of GPUJPEG on a GPU compiles its CUDA kernels (the driver caches them), which can take up to a few minutes. Later starts are fast.
- **Black viewport, no error**: Make sure the server is rendering. Try **Viewport Drawing: Blender GPU Module** in the add-on preferences. For the fastest drawing with OpenGL, the Blender window should run on the NVIDIA GPU. On laptops with two GPUs, set Blender to the high-performance NVIDIA GPU in the NVIDIA Control Panel or in the Windows graphics settings; on Linux, start Blender with PRIME render offload (for example `__NV_PRIME_RENDER_OFFLOAD=1 __GLX_VENDOR_LIBRARY_NAME=nvidia blender`).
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
   - Viewport drawing: the OpenGL texture of the library, or a texture of the Blender GPU module (Vulkan, Metal)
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
7. **Display:** Copy the frame into an OpenGL texture (OpenGL backend) or into a texture of the Blender GPU module (`copy_pixels()`, any backend) and draw it in the viewport
8. **Iteration:** Continuously update on camera/scene changes

# License
This software is licensed under the terms of the [GNU General Public License v3.0 or later](https://github.com/It4innovations/braas-hpc-renderengine-addon/blob/main/LICENSE).


# Acknowledgement
This work was supported by the Ministry of Education, Youth and Sports of the Czech Republic through the e-INFRA CZ (ID:90254).

This work was supported by the SPACE project. This project has received funding from the European High- Performance Computing Joint Undertaking (JU) under grant agreement No 101093441. This project has received funding from the Ministry of Education, Youth and Sports of the Czech Republic (ID: MC2304).

# Development
AI agent harnesses were used for selected development, testing, and optimization tasks.

## Building the Release Zip

The native library is not part of this repository. Build it from [braas-hpc-renderengine](https://github.com/It4innovations/braas-hpc-renderengine) with `-DWITH_CLIENT_EPOXY=ON` (OpenGL drawing; the Blender GPU module drawing needs a library with `copy_pixels()`, which every current build has). The libraries in the release zips are built like this:

| Platform | Build |
|----------|-------|
| Windows x64 | Visual Studio, CUDA 12.8, `-DWITH_CLIENT_GPUJPEG=ON -DCMAKE_CUDA_ARCHITECTURES=52`, epoxy of the Blender libraries |
| Linux x64 | Container `nvidia/cuda:12.8.1-devel-rockylinux8` (glibc 2.28) with `gcc-toolset-13`, `-DWITH_CLIENT_GPUJPEG=ON -DBUILD_SHARED_LIBS=OFF -DCMAKE_POSITION_INDEPENDENT_CODE=ON -DCMAKE_CUDA_ARCHITECTURES=52`, static libepoxy 1.5.10 (`-Ddefault_library=static`), stripped with `strip --strip-unneeded` |
| macOS arm64 | Apple Clang, `-DCMAKE_OSX_ARCHITECTURES=arm64 -DCMAKE_OSX_DEPLOYMENT_TARGET=11.2 -DWITH_CLIENT_GPUJPEG=OFF`, static libepoxy 1.5.10 |

Then package the add-on with `make_release.py`, once per platform. A library built on another computer can be packaged on any computer with `--platform`:

```bash
python make_release.py --platform windows-x64 --lib <build>/src/Release --gpujpeg <build>/submodules/braas-hpc-gpujpeg/Release
python make_release.py --platform linux-x64 --lib <dir with libbraas_hpc_renderengine.so>
python make_release.py --platform macos-arm64 --lib <dir with libbraas_hpc_renderengine.dylib>
```

The script:

- reads the version from `bl_info` in `addons/braas_hpc_renderengine/__init__.py`
- takes the wrapper `python/braas_hpc_renderengine_dll` from a `braas-hpc-renderengine` checkout next to this repository
- adds the library of the platform (`braas_hpc_renderengine.dll`, `libbraas_hpc_renderengine.so` or `libbraas_hpc_renderengine.dylib`, plus a shared GPUJPEG library when there is one)
- refuses a library that can neither draw with OpenGL nor hand the frames over (`copy_pixels()`), warns about a library without `copy_pixels()` (OpenGL backend only) and about a library without pixel format negotiation. A library of another platform cannot be loaded: its features are estimated from the binary
- writes the zip to `dist/` (for 5.2.1: `braas-hpc-renderengine-addon-v5.2.1-<platform>.zip` with the folder `braas_hpc_renderengine/`)

Options:

| Option | Description |
|--------|-------------|
| `--lib <dir>` | Directory with the built library, e.g. `<build>/src/Release` or `<install>/bin` (required) |
| `--gpujpeg <dir>` | Directory with the GPUJPEG library when it is not next to the main library |
| `--platform <name>` | `windows-x64`, `linux-x64` or `macos-arm64` (default: this computer) |
| `--renderengine <dir>` | `braas-hpc-renderengine` checkout (default: `../braas-hpc-renderengine`) |
| `--out <dir>` | Output directory of the zip (default: `dist`) |
| `--in-place` | Also copy the package into `addons/braas_hpc_renderengine/` for development (ignored by git) |
| `--allow-no-opengl` | Package an old library built without `WITH_CLIENT_EPOXY` and without `copy_pixels()` (it cannot draw into the viewport) |

The `dist/` directory and the package `addons/braas_hpc_renderengine/braas_hpc_renderengine_dll/` are ignored by git.
