# SnipLab

<img width="720" alt="SnipLab editor" src="https://github.com/user-attachments/assets/53193331-764d-4c14-9e54-b3e59dd96c4e" />

A screen capture and annotation tool for Windows, built with Python and PySide6 (Qt).

## Features

### Capture
- Region, full screen, active window (Windows), and a 3-second delay
- Region capture with a magnifier, guide lines, live size labels and a green selection tint
- Global hotkeys: `Ctrl+Shift+S` region, `Ctrl+Shift+F` full screen, `Ctrl+Shift+W` window
- Capture library with thumbnails, and a system tray icon

### Editor
- Familiar layout: menu bar (File, Edit, Object, Image, Help), top toolbar, vertical tool palette, options bar and status bar
- Tools: select, rectangle, ellipse, line, arrow, freehand, text, speech bubble, highlight, blur (pixelate), numbered steps, crop
- Text alignment: left, centre, right
- Speech bubbles with a movable pointer tip, resizable and editable
- Highlight modes: **Highlight**, **Highlight Area** (rest of the image turns monochrome and blurred, adjustable) and **Grayscale**
- Resize any object by dragging its handles. They appear when you hover or select it, with any tool active
- Change colour, stroke width and fill of existing objects, and toggle a drop shadow
- Bring to front / send to back
- Rotate the image 90° left, 90° right or 180° (Image menu)
- One undo/redo history for everything: drawing, moving, resizing, recolouring, text edits, crop and rotate
- Copy to clipboard, Save, Save As (PNG / JPG)

## Keyboard shortcuts

| Keys | Action |
|---|---|
| `Ctrl+Shift+S` / `F` / `W` | Capture region / full screen / window (global) |
| `Ctrl+S` | Save |
| `F12` | Save As |
| `Ctrl+C` | Copy image to clipboard |
| `Ctrl+Z` / `Ctrl+Y` | Undo / redo (while typing text, undoes the typing) |
| `Del` | Delete selected objects |
| `Ctrl+Shift+A` | Select all objects |
| `Ctrl` + mouse wheel | Zoom |

## Run from source

```bash
python -m venv .venv
.venv\Scripts\activate          # Windows
pip install -r requirements.txt
python run_sniplab.py
```

## Build an .exe

```bash
build.bat
```

The result is `dist\SnipLab.exe`.

## Tests

```bash
python -m unittest discover -s tests -v
```

<!-- See [GUIDE.md](GUIDE.md) for the full step-by-step build walkthrough. -->

## Known limitations

- Region and full-screen capture use the monitor under the mouse cursor.
- Saving overwrites the capture file with a flattened image; there is no editable project format yet.
- Rotating the image merges annotations into it (Undo brings them back).

## License

MIT