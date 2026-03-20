# Godot Capture

Screenshot and video capture for Godot projects.

The Godot project is the working directory. All paths below are relative to it.

## Platform Choice

- On Windows, call `godot --write-movie ...` directly.
- On Linux, you can optionally use a GPU-backed X display with `--rendering-method forward_plus`, or fall back to `xvfb-run`.
- If the project already has a reliable capture command for the current machine, prefer that over the examples below.

## Screenshot Capture

Screenshots go in `screenshots/` (gitignored). Each task gets a subfolder.

Windows / PowerShell example:

```powershell
$movie = "screenshots/{task_folder}"
New-Item -ItemType Directory -Force $movie | Out-Null
New-Item -ItemType File -Force "screenshots/.gdignore" | Out-Null
godot --write-movie "$movie/frame.png" `
  --fixed-fps 10 --quit-after {N} `
  --script test/test_task.gd
```

Linux GPU example:

```bash
MOVIE="screenshots/{task_folder}"
mkdir -p "$MOVIE"
touch screenshots/.gdignore
DISPLAY="$GPU_DISPLAY" godot --rendering-method forward_plus \
    --write-movie "$MOVIE/frame.png" \
    --fixed-fps 10 --quit-after {N} \
    --script test/test_task.gd
```

Linux software fallback:

```bash
MOVIE="screenshots/{task_folder}"
mkdir -p "$MOVIE"
touch screenshots/.gdignore
xvfb-run -a -s '-screen 0 1280x720x24' godot --rendering-driver vulkan \
    --write-movie "$MOVIE/frame.png" \
    --fixed-fps 10 --quit-after {N} \
    --script test/test_task.gd
```

Where `{task_folder}` is derived from the task name/number (e.g., `task_01_terrain`). Use lowercase with underscores.

If capture hangs, stop the process with your shell's timeout or cancellation mechanism. `--quit-after` should normally end the run cleanly.

### Frame Rate and Duration

`--quit-after {N}` is the frame count. Choose based on scene type:
- **Static scenes** (decoration, terrain, UI): `--fixed-fps 1`. Adjust `--quit-after` for however many views needed (e.g. 8 frames for a camera orbit).
- **Dynamic scenes** (physics, movement, gameplay): `--fixed-fps 10`. Low FPS breaks physics — `delta` becomes too large, causing tunneling and erratic behavior. Typical: 3-10s (30-100 frames).

## Video Capture

**Requires GPU** — video capture only works with a GPU display (`$GPU_DISPLAY` set). Software rendering is too slow and low quality for video. If no GPU is available, skip video capture and report that to the caller.

Windows / PowerShell example:

```powershell
$video = "screenshots/presentation"
New-Item -ItemType Directory -Force $video | Out-Null
New-Item -ItemType File -Force "screenshots/.gdignore" | Out-Null
godot --write-movie "$video/output.avi" `
  --fixed-fps 30 --quit-after 900 `
  --script test/presentation.gd
ffmpeg -i "$video/output.avi" `
  -c:v libx264 -pix_fmt yuv420p -crf 28 -preset slow `
  -vf "scale='min(1280,iw)':-2" `
  -movflags +faststart `
  "$video/gameplay.mp4"
```

Linux GPU example:

```bash
VIDEO="screenshots/presentation"
mkdir -p "$VIDEO"
touch screenshots/.gdignore
DISPLAY="$GPU_DISPLAY" godot --rendering-method forward_plus \
    --write-movie "$VIDEO/output.avi" \
    --fixed-fps 30 --quit-after 900 \
    --script test/presentation.gd
ffmpeg -i "$VIDEO/output.avi" \
    -c:v libx264 -pix_fmt yuv420p -crf 28 -preset slow \
    -vf "scale='min(1280,iw)':-2" \
    -movflags +faststart \
    "$VIDEO/gameplay.mp4"
```

**AVI to MP4:** Godot outputs MJPEG AVI. ffmpeg converts to H.264 MP4. CRF 28 + `-preset slow` targets ~2-5MB for a 30s clip at 720p. `-movflags +faststart` enables Telegram preview streaming. Scale filter caps width at 1280px (no-op if already smaller).
