import os
from itertools import combinations
import threading
from datetime import datetime
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps, ImageTk
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, colorchooser

# -----------------------------
# Utility / Image Processing
# -----------------------------

def extract_artwork(image_path, white_thresh=245, pad=10):
    """Detect non-white region and crop artwork."""
    try:
        img = Image.open(image_path).convert("RGB")
    except:
        return None
    gray = ImageOps.grayscale(img)
    arr = np.array(gray)
    mask = arr < white_thresh
    ys, xs = np.where(mask)
    if xs.size == 0 or ys.size == 0:
        return img
    x1 = max(0, xs.min() - pad)
    x2 = min(img.width, xs.max() + pad)
    y1 = max(0, ys.min() - pad)
    y2 = min(img.height, ys.max() + pad)
    return img.crop((x1, y1, x2, y2))

def normalize_artwork(img, target_h, margin=30):
    """Normalize artwork to target height and centered on canvas."""
    scale = target_h / img.height
    new_w = max(1, int(img.width * scale))
    resized = img.resize((new_w, target_h), Image.LANCZOS)
    canvas_w = new_w + margin * 2
    canvas_h = target_h + margin * 2
    canvas = Image.new("RGB", (canvas_w, canvas_h), (255,255,255))
    canvas.paste(resized, ((canvas_w - new_w)//2, margin))
    return canvas

def fit_height(img, target_h):
    """Resize keeping aspect ratio."""
    scale = target_h / img.height
    return img.resize((int(img.width*scale), target_h), Image.LANCZOS)

def add_border(img, border_px=0, rounded_radius=0, bg_color=(255,255,255)):
    if border_px <= 0 and rounded_radius <= 0:
        return img
    w, h = img.size
    out_w = w + 2*border_px
    out_h = h + 2*border_px
    base = Image.new("RGB", (out_w, out_h), bg_color)
    base.paste(img, (border_px, border_px))
    if rounded_radius > 0:
        mask = Image.new("L", (out_w, out_h), 0)
        draw = ImageDraw.Draw(mask)
        draw.rounded_rectangle((0,0,out_w-1,out_h-1), radius=rounded_radius, fill=255)
        base.putalpha(mask)
        bg = Image.new("RGB", (out_w, out_h), bg_color)
        bg.paste(base, mask=base.split()[-1])
        return bg
    return base

def add_drop_shadow(img, offset=(8,8), radius=12, shadow_color=(0,0,0,180), bg_color=(255,255,255)):
    w, h = img.size
    ox, oy = offset
    canvas_w = w + abs(ox) + 20
    canvas_h = h + abs(oy) + 20
    canvas = Image.new("RGBA", (canvas_w, canvas_h), (0,0,0,0))
    shadow = Image.new("RGBA", (w, h), shadow_color).filter(ImageFilter.GaussianBlur(radius))
    canvas.paste(shadow, (ox, oy), shadow)
    canvas.paste(img.convert("RGBA"), (10,10), img.convert("RGBA"))
    final = Image.new("RGB", canvas.size, bg_color)
    final.paste(canvas, mask=canvas.split()[-1])
    return final

def blend_seam(canvas, seam_center_x, seam_half_width=12, blur_radius=10):
    left = max(0, seam_center_x - seam_half_width)
    right = min(canvas.width, seam_center_x + seam_half_width)
    seam = canvas.crop((left, 0, right, canvas.height)).filter(ImageFilter.GaussianBlur(blur_radius))
    canvas.paste(seam, (left,0))
    return canvas

def overlay_watermark(base_img, watermark_mode, text=None, logo_img=None, opacity=0.6, pos=("right","bottom"), margin=16, font_path=None, font_size_ratio=0.05):
    base = base_img.copy().convert("RGBA")
    bw, bh = base.size
    draw = ImageDraw.Draw(base)
    if watermark_mode=="image" and logo_img:
        logo = logo_img.convert("RGBA")
        scale = min(bw*0.25/logo.width, bh*0.25/logo.height, 1.0)
        lw = max(1, int(logo.width*scale))
        lh = max(1, int(logo.height*scale))
        logo = logo.resize((lw, lh), Image.LANCZOS)
        x = margin if pos[0]=="left" else bw-lw-margin
        y = margin if pos[1]=="top" else bh-lh-margin
        a = logo.split()[-1].point(lambda p: int(p*opacity))
        base.paste(logo, (x,y), a)
    elif watermark_mode=="text" and text:
        try:
            font_size = max(12,int(min(bw,bh)*font_size_ratio))
            font = ImageFont.truetype(font_path if font_path else "arial.ttf", font_size)
        except:
            font = ImageFont.load_default()
        text_w, text_h = draw.textsize(text, font=font)
        x = margin if pos[0]=="left" else bw-text_w-margin
        y = margin if pos[1]=="top" else bh-text_h-margin
        draw.text((x+1,y+1), text, font=font, fill=(0,0,0,int(255*opacity*0.7)))
        draw.text((x,y), text, font=font, fill=(255,255,255,int(255*opacity)))
    return base.convert("RGB")

# -----------------------------
# Collage Layout Functions
# -----------------------------
def make_2_horizontal(imgs, out_h):
    a = normalize_artwork(imgs[0], out_h)
    b = normalize_artwork(imgs[1], out_h)
    w = a.width + b.width
    canvas = Image.new("RGB", (w, out_h + 60), (255,255,255))
    canvas.paste(a, (0,30))
    canvas.paste(b, (a.width,30))
    blend_seam(canvas, a.width)
    return canvas

def make_1x3(imgs, out_h):
    a = normalize_artwork(imgs[0], out_h)
    b = normalize_artwork(imgs[1], out_h)
    c = normalize_artwork(imgs[2], out_h)
    w = a.width + b.width + c.width
    canvas = Image.new("RGB", (w, out_h + 60), (255,255,255))
    x = 0
    for im in [a,b,c]:
        canvas.paste(im, (x,30))
        x += im.width
    blend_seam(canvas, a.width)
    blend_seam(canvas, a.width+b.width)
    return canvas

def make_2x2(imgs, out_h):
    cell_h = out_h//2
    cells = [normalize_artwork(im, cell_h) for im in imgs]
    row1_w = cells[0].width + cells[1].width
    row2_w = cells[2].width + cells[3].width
    w = max(row1_w,row2_w)
    canvas = Image.new("RGB", (w, cell_h*2 + 60), (255,255,255))
    x = (w - row1_w)//2
    canvas.paste(cells[0], (x,0))
    canvas.paste(cells[1], (x+cells[0].width,0))
    x2 = (w - row2_w)//2
    canvas.paste(cells[2], (x2,cell_h))
    canvas.paste(cells[3], (x2+cells[2].width,cell_h))
    blend_seam(canvas, x + cells[0].width)
    blend_seam(canvas, x2 + cells[2].width)
    return canvas

# -----------------------------
# Helper
# -----------------------------
def hex_to_rgb(hexstr):
    try:
        hexstr = hexstr.lstrip("#")
        lv = len(hexstr)
        return tuple(int(hexstr[i:i+lv//3],16) for i in range(0, lv, lv//3))
    except:
        return (255,255,255)

def get_output_size_by_preset(preset, base_height=900):
    if preset=="normal": return base_height
    if preset=="hd": return 1920
    if preset=="4k": return 3840
    return base_height

def format_output_name(template, src_files):
    names = [os.path.splitext(os.path.basename(p))[0] for p in src_files]
    mapping = {
        "a": names[0] if len(names)>0 else "img",
        "b": names[1] if len(names)>1 else "",
        "names":"__".join(names),
        "timestamp": datetime.now().strftime("%Y%m%d_%H%M%S")
    }
    try: return template.format(**mapping)
    except: return "__".join(names)+"_"+mapping["timestamp"]

def generate_collage_from_selection(selected_images, options):
    n = len(selected_images)
    layout = options.get("layout")
    out_h = options.get("out_height",900)
    if layout=="1x2":
        canvas = make_2_horizontal(selected_images, out_h)
    elif layout=="1x3":
        canvas = make_1x3(selected_images, out_h)
    elif layout=="2x2":
        canvas = make_2x2(selected_images, out_h)
    elif n==1:
        canvas = normalize_artwork(selected_images[0], out_h)
    else:
        canvas = make_2_horizontal(selected_images, out_h)
    # borders
    canvas = add_border(canvas, options["border_px"], options["rounded_radius"], hex_to_rgb(options["bg_color"]))
    # shadow
    if options["drop_shadow"]:
        canvas = add_drop_shadow(canvas, (options["shadow_offset"],options["shadow_offset"]), options["shadow_blur"], bg_color=hex_to_rgb(options["bg_color"]))
    # watermark
    if options["watermark_mode"]=="text" and options.get("watermark_text"):
        canvas = overlay_watermark(canvas, "text", text=options["watermark_text"], opacity=options.get("watermark_opacity",0.6))
    elif options["watermark_mode"]=="image" and options.get("watermark_image"):
        canvas = overlay_watermark(canvas, "image", logo_img=options["watermark_image"], opacity=options.get("watermark_opacity",0.6))
    return canvas

# -----------------------------
# GUI Application
# -----------------------------
class FullApp:
    def __init__(self, root):
        self.root = root
        root.title("Artwork Collage Generator")
        root.geometry("1000x750")
        self.build_gui()
        self.processing_thread = None
        self.stop_flag = False
        self.preview_img = None
        self.watermark_image = None

    def build_gui(self):
        self.left = ttk.Frame(self.root, padding=10)
        self.left.place(x=10, y=10, width=480, height=720)
        self.right = ttk.Frame(self.root, padding=10)
        self.right.place(x=500, y=10, width=480, height=720)

        # Input / Output
        ttk.Label(self.left, text="Input Folder").grid(row=0,column=0)
        self.input_var = tk.StringVar()
        ttk.Entry(self.left, textvariable=self.input_var,width=35).grid(row=0,column=1)
        ttk.Button(self.left,text="Browse",command=self.browse_input).grid(row=0,column=2)

        ttk.Label(self.left,text="Output Folder").grid(row=1,column=0)
        self.output_var = tk.StringVar()
        ttk.Entry(self.left, textvariable=self.output_var,width=35).grid(row=1,column=1)
        ttk.Button(self.left,text="Browse",command=self.browse_output).grid(row=1,column=2)

        # Layout options
        ttk.Label(self.left,text="Layout").grid(row=2,column=0)
        self.layout_var = tk.StringVar(value="1x2")
        ttk.Combobox(self.left,textvariable=self.layout_var, values=["1x2","1x3","2x2"],state="readonly").grid(row=2,column=1)

        # Quality
        ttk.Label(self.left,text="Quality").grid(row=3,column=0)
        self.quality_var = tk.StringVar(value="normal")
        ttk.Combobox(self.left,textvariable=self.quality_var, values=["normal","hd","4k"],state="readonly").grid(row=3,column=1)

        # Borders, shadows, background
        self.border_px = tk.IntVar(value=0)
        self.rounded_radius = tk.IntVar(value=0)
        self.drop_shadow = tk.BooleanVar()
        self.shadow_offset = tk.IntVar(value=8)
        self.shadow_blur = tk.IntVar(value=12)
        self.bg_color = tk.StringVar(value="#FFFFFF")

        ttk.Label(self.left,text="Border px").grid(row=4,column=0)
        ttk.Spinbox(self.left, from_=0,to=200,textvariable=self.border_px,width=8).grid(row=4,column=1)
        ttk.Label(self.left,text="Rounded radius").grid(row=5,column=0)
        ttk.Spinbox(self.left, from_=0,to=400,textvariable=self.rounded_radius,width=8).grid(row=5,column=1)
        ttk.Checkbutton(self.left,text="Drop Shadow",variable=self.drop_shadow).grid(row=6,column=0)
        ttk.Label(self.left,text="Shadow offset").grid(row=7,column=0)
        ttk.Spinbox(self.left, from_=0,to=200,textvariable=self.shadow_offset,width=8).grid(row=7,column=1)
        ttk.Label(self.left,text="Shadow blur").grid(row=8,column=0)
        ttk.Spinbox(self.left, from_=0,to=200,textvariable=self.shadow_blur,width=8).grid(row=8,column=1)
        ttk.Label(self.left,text="Background color").grid(row=9,column=0)
        ttk.Entry(self.left,textvariable=self.bg_color,width=12).grid(row=9,column=1)
        ttk.Button(self.left,text="Pick Color",command=self.pick_bg_color).grid(row=9,column=2)

        # Watermark
        self.watermark_mode = tk.StringVar(value="none")
        self.watermark_text = tk.StringVar()
        self.watermark_opacity = tk.DoubleVar(value=0.6)
        self.watermark_image_path = tk.StringVar()
        ttk.Label(self.left,text="Watermark mode").grid(row=10,column=0)
        ttk.Combobox(self.left,textvariable=self.watermark_mode, values=["none","text","image"],state="readonly").grid(row=10,column=1)
        ttk.Label(self.left,text="Text").grid(row=11,column=0)
        ttk.Entry(self.left,textvariable=self.watermark_text).grid(row=11,column=1)
        ttk.Label(self.left,text="Opacity").grid(row=12,column=0)
        ttk.Scale(self.left, from_=0.1,to=1.0,variable=self.watermark_opacity,orient="horizontal").grid(row=12,column=1)
        ttk.Button(self.left,text="Load Logo",command=self.load_logo).grid(row=13,column=0)
        ttk.Entry(self.left,textvariable=self.watermark_image_path).grid(row=13,column=1)

        # Buttons
        ttk.Button(self.left,text="Preview",command=self.preview).grid(row=14,column=0)
        ttk.Button(self.left,text="Start Batch",command=self.start_batch).grid(row=14,column=1)
        self.exit_btn = ttk.Button(self.left,text="Exit",command=self.root.destroy)
        self.exit_btn.grid(row=14,column=2)

        # Progress
        self.progress_var = tk.DoubleVar()
        ttk.Progressbar(self.left, variable=self.progress_var, orient="horizontal",length=450).grid(row=15,column=0,columnspan=3)
        self.status_label = ttk.Label(self.left,text="Idle")
        self.status_label.grid(row=16,column=0,columnspan=3)

        # Right panel - Preview
        ttk.Label(self.right,text="Preview").pack()
        self.canvas_preview = tk.Canvas(self.right,width=440,height=440,bg="grey")
        self.canvas_preview.pack()
        self.preview_info = ttk.Label(self.right,text="")
        self.preview_info.pack()

    # -------------------------
    # File dialogs
    # -------------------------
    def browse_input(self):
        p = filedialog.askdirectory()
        if p: self.input_var.set(p)

    def browse_output(self):
        p = filedialog.askdirectory()
        if p: self.output_var.set(p)

    def pick_bg_color(self):
        c = colorchooser.askcolor(initialcolor=self.bg_color.get())
        if c and c[1]: self.bg_color.set(c[1])

    def load_logo(self):
        p = filedialog.askopenfilename()
        if p:
            try:
                self.watermark_image = Image.open(p).convert("RGBA")
                self.watermark_image_path.set(p)
            except:
                messagebox.showerror("Error","Cannot load logo")

    # -------------------------
    # Preview
    # -------------------------
    def preview(self):
        inp = self.input_var.get().strip()
        if not os.path.isdir(inp):
            messagebox.showerror("Error","Invalid input folder")
            return
        files = [os.path.join(inp,f) for f in os.listdir(inp) if f.lower().endswith((".jpg",".jpeg",".png"))]
        if not files: return
        selected_images = []
        for p in files[:4]:
            try:
                img = extract_artwork(p)
                if img is None: img = Image.open(p).convert("RGB")
                selected_images.append(img)
            except: continue
        if not selected_images:
            messagebox.showerror("Error","No valid images")
            return
        options = self.collect_options()
        collage = generate_collage_from_selection(selected_images, options)
        self.preview_img = collage
        collage.thumbnail((440,440))
        self.tk_preview = ImageTk.PhotoImage(collage)
        self.canvas_preview.delete("all")
        self.canvas_preview.create_image(0,0,anchor="nw",image=self.tk_preview)
        self.preview_info.config(text=f"{len(selected_images)} images")

    # -------------------------
    # Batch processing
    # -------------------------
    def collect_options(self):
        opts = {
            "layout": self.layout_var.get(),
            "out_height": get_output_size_by_preset(self.quality_var.get()),
            "border_px": self.border_px.get(),
            "rounded_radius": self.rounded_radius.get(),
            "drop_shadow": self.drop_shadow.get(),
            "shadow_offset": self.shadow_offset.get(),
            "shadow_blur": self.shadow_blur.get(),
            "bg_color": self.bg_color.get(),
            "watermark_mode": self.watermark_mode.get(),
            "watermark_text": self.watermark_text.get(),
            "watermark_image": self.watermark_image,
            "watermark_opacity": self.watermark_opacity.get(),
        }
        return opts
    
    def start_batch(self):
        inp = self.input_var.get().strip()
        outp = self.output_var.get().strip()
        if not os.path.isdir(inp) or not os.path.isdir(outp):
            messagebox.showerror("Error","Input/Output folder invalid")
            return

        files = [os.path.join(inp,f) for f in os.listdir(inp) if f.lower().endswith((".jpg",".jpeg",".png"))]
        if not files:
            messagebox.showerror("Error","No images found")
            return

        options = self.collect_options()
        layout = options["layout"]
        # Determine combo size based on layout
        combo_size = 2 if layout=="1x2" else 3 if layout=="1x3" else 4 if layout=="2x2" else 1

        # Generate all unique combinations
        all_combos = list(combinations(files, combo_size))
        total = len(all_combos)

        def process():
            self.progress_var.set(0)
            for idx, combo in enumerate(all_combos):
                selected_images = []
                for f in combo:
                    try:
                        img = extract_artwork(f)
                        if img is None:
                            img = Image.open(f).convert("RGB")
                        selected_images.append(img)
                    except:
                        continue
                if selected_images:
                    collage = generate_collage_from_selection(selected_images, options)
                    name = format_output_name("{names}_{timestamp}.jpg", combo)
                    collage.save(os.path.join(outp,name))
                self.progress_var.set((idx+1)/total*100)
                self.status_label.config(text=f"Processing {idx+1}/{total}")
            self.status_label.config(text="Batch Complete")

        t = threading.Thread(target=process)
        t.start()




# -----------------------------
# Run
# -----------------------------
if __name__=="__main__":
    root = tk.Tk()
    app = FullApp(root)
    root.mainloop()
