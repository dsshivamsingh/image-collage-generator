<div align="center">

# 🎨 Image Collage Generator

**Turn a folder of Image into beautiful, customisable image collages — automatically.**

![Python](https://img.shields.io/badge/Python-3.13-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Tkinter](https://img.shields.io/badge/GUI-Tkinter-009688?style=for-the-badge)
![Pillow](https://img.shields.io/badge/Imaging-Pillow-F59E0B?style=for-the-badge)
![NumPy](https://img.shields.io/badge/NumPy-013243?style=for-the-badge&logo=numpy&logoColor=white)
![Status](https://img.shields.io/badge/Status-In%20Development-blue?style=for-the-badge)

[Features](#-features) • [Installation](#-installation) • [Usage](#-how-to-use) • [Architecture](#-how-it-works) • [Roadmap](#-roadmap)

</div>

---

## 📖 Overview

Image Collage Generator is a Python desktop application designed to simplify the creation of Image collages. It detects near-white margins, crops artwork, resizes images while preserving their aspect ratios, and combines them into selectable layouts. Its batch mode generates unique combinations from a local folder, reducing repetitive manual editing.

The graphical interface provides image previews, styling controls, watermark options and progress feedback. All image processing takes place locally; no API key or cloud service is required.

**Ideal for:** Image portfolios, product image combinations, design collections and repetitive collage preparation.

## ✨ Features

| Feature | Description |
| :--- | :--- |
| ✂️ Smart cropping | Detects non-white regions using grayscale pixel thresholding and adds crop padding. |
| 📐 Image normalisation | Resizes Image to a target height with aspect-ratio preservation and white margins. |
| 🧩 Multiple layouts | Supports 1×2, 1×3 and 2×2 arrangements. |
| 🔄 Batch generation | Creates unordered, unique combinations without repeating an image within a combination. |
| 🪄 Seam blending | Applies Gaussian blur to vertical join regions. |
| 🖼️ Custom borders | Adjustable border thickness and rounded corners. |
| 🌗 Drop shadows | Optional shadow effect with offset and blur controls. |
| 🎨 Background colour | Colour picker or hexadecimal input for the styling canvas. |
| 🏷️ Watermarks | Text or image/logo watermark with adjustable opacity. |
| 🔍 Preview | Inspect a sample collage inside the application. |
| 📊 Progress tracking | Displays batch progress and processing status. |
| ⚙️ Background processing | Runs batch generation in a worker thread. |
| 💾 JPEG export | Saves generated images with source-based names and timestamps. |
| 🔒 Local processing | Works with local image files without uploading them. |

## 🧩 Supported layouts

| 1×2 — Two images | 1×3 — Three images | 2×2 — Four images |
| :---: | :---: | :---: |
| ` [A] [B] ` | ` [A] [B] [C] ` | ` [A] [B] ` |
| Horizontal pair | Horizontal strip | ` [C] [D] ` |
| 2 input images | 3 input images | 4 input images |

### Quality presets

| Preset | Internal target height |
| :--- | ---: |
| Normal | 900 px |
| HD | 1,920 px |
| 4K | 3,840 px |

> These are internal height targets, not fixed standard HD or 4K display resolutions. Final dimensions depend on image proportions, layout, margins and styling.

**Input formats:** JPG, JPEG, PNG. **Output format:** JPEG (`.jpg`).

## 📸 Screenshots

<!-- Add actual screenshots to assets/screenshots/ and uncomment these lines:
![Application interface](assets/screenshots/interface.png)
![Generated collage](assets/screenshots/collage.png)
-->

Application screenshots and sample outputs will be added after local testing.

## 🛠 Technology stack

| Technology | Role |
| :--- | :--- |
| Python | Core application logic |
| Tkinter / ttk | GUI, dialogs, controls and preview canvas |
| Pillow (PIL) | Cropping, resizing, drawing, filters and JPEG export |
| NumPy | Grayscale pixel analysis and Imagebounding box detection |
| itertools | Unique image combinations |
| threading | Background batch processing |
| os / datetime | File handling and timestamped output names |

## 🚀 Installation

### Prerequisites

- Python 3.13 (target environment; other versions have not been verified).
- Tkinter support and a graphical desktop environment.
- Git (optional if downloading the repository ZIP).

### 1. Get the project

Clone the repository, replacing `dsshivamsingh` with the repository owner's GitHub username:

```bash
git clone https://github.com/dsshivamsingh/image-collage-generator.git
cd image-collage-generator
```

Alternatively, select **Code → Download ZIP** on GitHub, extract the archive and open the project folder in VS Code.

### 2. Create a virtual environment and install dependencies

**Windows — PowerShell**

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

**macOS / Linux**

```bash
python3 -m venv .venv
.venv/bin/python -m pip install --upgrade pip
.venv/bin/python -m pip install -r requirements.txt
```

On Debian/Ubuntu, if Tkinter is missing, install it using `sudo apt install python3-tk` (for the system Python).

The `requirements.txt` contains:

```text
Pillow>=11.0
numpy>=2.1
```

> Install **Pillow**, not PIL. The import name in Python remains `PIL`. Tkinter is provided separately by the Python installation or operating system.

### 3. Launch the application

Windows:

```powershell
.\.venv\Scripts\python.exe imagecombiner.py
```

macOS / Linux:

```bash
.venv/bin/python imagecombiner.py
```

If dependencies are already installed in your active Python environment, simply run `python imagecombiner.py` (or `python3 imagecombiner.py`).

## 🎮 How to use

1. Launch the application and click **Browse** next to Input Folder.
2. Select a folder containing valid JPG, JPEG or PNG images.
3. Select an existing Output Folder, preferably separate from the input folder.
4. Choose a layout: `1x2`, `1x3` or `2x2`.
5. Select a quality preset: `normal`, `hd` or `4k`.
6. Adjust border thickness, corner radius, background colour and shadow settings as desired.
7. Choose a watermark mode: `none`, `text` or `image`. Enter text or load a logo, then adjust opacity.
8. Click **Preview** to inspect a sample. Ensure enough valid images exist for the selected layout.
9. Click **Start Batch** and monitor the progress indicator.
10. Open the output folder to view the generated JPEG files after **Batch Complete** appears.

### Customisation controls

| Setting | Default / available range |
| :--- | :--- |
| Layout | 1×2 |
| Quality | Normal |
| Border | 0 px; 0–200 px |
| Rounded radius | 0 px; 0–400 px |
| Drop shadow | Off |
| Shadow offset | 8 px; 0–200 px |
| Shadow blur | 12 px; 0–200 px |
| Background | `#FFFFFF` (white) |
| Watermark mode | None |
| Watermark opacity | 60%; 10–100% |

The background colour applies to optional border/shadow styling; the underlying collage canvas is white.

## ⚙️ How it works

```mermaid
flowchart TD
    A[Select input folder] --> B[Discover supported images]
    B --> C[Generate unique combinations]
    C --> D[Detect Image and crop margins]
    D --> E[Resize and normalise]
    E --> F[Compose selected layout]
    F --> G[Blur vertical seams]
    G --> H[Apply optional styling and watermark]
    H --> I[Export JPEG]
    I --> J[Update batch progress]
```

Image detection converts each image to grayscale and identifies pixels below the default threshold of 245. The bounding region is cropped with padding before resizing and composition.

### Batch combination example

The application uses `itertools.combinations` to generate combinations, not permutations. For `n` input images and `k` images per layout, the theoretical output count is `C(n, k) = n! / (k! × (n-k)!)`.

| Input images | 1×2 | 1×3 | 2×2 |
| ---: | ---: | ---: | ---: |
| 4 | 6 | 4 | 1 |
| 5 | 10 | 10 | 5 |
| 10 | 45 | 120 | 210 |
| 20 | 190 | 1,140 | 4,845 |

Actual successful exports depend on readable images and successful processing. Start with a small folder, especially at higher resolutions.

### Output naming

```text
Image_a__Image_b_20261228_133000.jpg
```

The example illustrates the source filename stems followed by a timestamp (`YYYYMMDD_HHMMSS`).

## 📁 Project structure

```text
artwork-collage-generator/
├── imagecombiner.py       # GUI and image processing logic
├── README.md              # Project documentation
├── requirements.txt       # Python dependencies
├── .gitignore             # Git exclusions
├── assets/
│   └── screenshots/       # Application screenshots (to be added)
├── input/                 # Optional local input folder
└── output/                # Optional generated image folder
```

## 🔧 Troubleshooting

| Problem | Solution |
| :--- | :--- |
| `No matching distribution found for PIL` | Run `python -m pip install Pillow`. |
| `No module named PIL` or `numpy` | Install requirements using the interpreter that launches the application. |
| `No module named tkinter` | Install or enable Tk support for your Python distribution. |
| PowerShell cannot recognise `\python` | Remove the leading backslash; use `python` or the virtual environment executable. |
| Preview fails | Check that enough readable images exist for the chosen layout. |
| No output files | Check folder paths, permissions and the minimum image count. |
| Batch is slow or consumes memory | Reduce input count or select Normal quality. |
| `ImageDraw` has no attribute `textsize` | Use the updated project source with `textbbox()` for modern Pillow. |

To check Tkinter, run `python -m tkinter` using your chosen interpreter.

## 🚧 Known limitations

- Preview loads up to four images irrespective of layout; insufficient or corrupt images can cause errors.
- The batch worker currently updates Tkinter widgets directly; thread-safe UI updates are a planned improvement.
- All combinations are materialised in memory, which may be expensive for large input folders.
- Output is JPEG only; transparency is flattened.
- The current layout and shadow implementations have room for visual refinement.
- Batch cancellation and comprehensive automated tests are not yet implemented.
- Full GUI behaviour and cross-platform compatibility have not been verified.

## 🗺 Roadmap

- [ ] Improve input validation, error handling and layout spacing.
- [ ] Add thread-safe progress updates and batch cancellation.
- [ ] Generate combinations lazily to reduce memory use.
- [ ] Add drag-and-drop input and manual image selection.
- [ ] Add custom dimensions, PNG and WebP export.
- [ ] Add dark mode and modern GUI styling.
- [ ] Add unit tests and cross-platform testing.
- [ ] Package the application as a Windows executable.

## 🤝 Contributing

Contributions and bug reports are welcome. Fork the repository, create a feature branch, make and test your changes, then submit a pull request.

```bash
git checkout -b feature/my-improvement
git add .
git commit -m "Add my improvement"
git push -u origin feature/my-improvement
```

For bug reports, include your operating system, Python version, steps to reproduce and relevant error messages. Use only images you have permission to share.

## 📄 Licence

A licence has not yet been selected. Until one is added, do not assume permission to redistribute or modify the project beyond applicable law and GitHub's terms.

## 👨‍💻 Author

**Shivam Singh**

Built with Python, image processing and desktop automation.

---

<div align="center">

**If you find this project useful, consider giving the repository a ⭐.**

</div>

</div>
