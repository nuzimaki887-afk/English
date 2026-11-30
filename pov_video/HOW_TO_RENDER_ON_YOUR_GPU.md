# How to render the POV scenes on your AMD RX 7800 XT

These two Blender files are ready to render on your graphics card:

- `blender_files/Seoul_Street_POV_GPU.blend`: the Seoul neon street at night (21 seconds)
- `blender_files/Koreatown_LA_POV_GPU.blend`: the Koreatown, L.A. sidewalk at sunset (12 seconds)

Everything (textures, 3D models, skies, fonts) is packed inside each file, so you only need these two files.

## 1. Install Blender

Download **Blender 5.2** (or newer) from https://www.blender.org/download/ and install it.

## 2. Turn on your graphics card (one time only)

1. Open Blender.
2. Go to **Edit → Preferences → System**.
3. Under **Cycles Render Devices**, click **HIP**.
4. Check the box next to **AMD Radeon RX 7800 XT**. You can uncheck your CPU.
5. Close Preferences. Blender saves this automatically.

If you don't see HIP, update your AMD graphics driver (AMD Software: Adrenalin Edition) and restart your computer.

## 3. Render each file

1. **File → Open** and choose `Seoul_Street_POV_GPU.blend`.
2. Click the **Render Properties** tab (the camera-back icon on the right side) and make sure **Device** says **GPU Compute**.
3. Click **Render → Render Animation** (or press **Ctrl + F12**).
4. A window opens and shows each frame as it renders. Leave it alone until it finishes.
5. The finished video is saved as an **MP4** in a folder called **`renders`**, next to the `.blend` file.
6. Repeat for `Koreatown_LA_POV_GPU.blend`.

Expect roughly **20–60 minutes per file** on an RX 7800 XT (1080p, high quality). The first frame is slower because Blender prepares the scene.

**Faster test first (optional):** in **Output Properties** (the printer icon), set **Resolution %** to **50%** and render. When you like the result, set it back to 100% for the final render.

## 4. Send me the two MP4 files

Upload the two MP4s from the `renders` folder into our chat, or add them to the repo. I'll add the captions, the city sounds, and the Korean/English labels, and put them into the main lesson video right after Chapter 6 (Relocation).

## If something goes wrong

- **Blender is very slow and the GPU is not being used:** check step 2 again. Device must be **GPU Compute** and HIP must be on.
- **"Out of memory":** close other programs (games, browsers) and try again. The RX 7800 XT has 16 GB, which is plenty for these scenes.
- **Pink/purple surfaces:** a texture didn't unpack. Use **File → External Data → Unpack Resources → Use files in current directory** and render again.
