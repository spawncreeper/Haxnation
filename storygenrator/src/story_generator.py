import os, json, random, logging, logging.config, re, math, textwrap, hashlib, io
from datetime import datetime
from dateutil import parser as dateparser

import numpy as np
import pandas as pd
from PIL import Image, ImageDraw, ImageFont, ImageFilter

from management_utilities import slugify, row_digest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
CONFIG_PATH = os.path.join(ROOT, "config", "config.json")

def load_config():
    with open(CONFIG_PATH, "r", encoding="utf-8") as f:
        return json.load(f)

def setup_logging(cfg):
    """Setup logging using config from main config.json"""
    log_dir = cfg["paths"]["log_dir"]
    os.makedirs(log_dir, exist_ok=True)
    
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s [%(levelname)s] %(name)s: %(message)s',
        handlers=[
            logging.FileHandler(os.path.join(log_dir, 'storygen.log'), encoding='utf-8'),
            logging.StreamHandler()
        ]
    )

def pick_font(font_dir, name, size):
    """Try configured font first, then basic defaults"""
    candidates = []
    if name:
        candidates.append(os.path.join(font_dir, name))
    
    # Common fallback fonts
    fallbacks = [
        "Inter-Bold.ttf", "Inter-Regular.ttf", "Inter-ExtraBold.ttf",
        "Arial.ttf", "arial.ttf", "ArialBold.ttf", 
        "DejaVuSans.ttf", "DejaVuSans-Bold.ttf",
        "calibri.ttf", "Calibri.ttf"
    ]
    
    for fallback in fallbacks:
        candidates.append(os.path.join(font_dir, fallback))
    
    for path in candidates:
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size=size)
            except Exception:
                continue
    
    # Final fallback to default font
    return ImageFont.load_default()

def hex_to_rgb(hx):
    """Convert hex color to RGB tuple"""
    hx = hx.lstrip("#")
    return tuple(int(hx[i:i+2], 16) for i in (0,2,4))

def rounded_rectangle(draw, xy, radius, fill):
    """Draw a rounded rectangle"""
    x1, y1, x2, y2 = xy
    draw.rounded_rectangle(xy, radius=radius, fill=fill)

def wrap_text(draw, text, font, max_width, max_lines=None):
    """Wrap text to fit within specified width"""
    if not text:
        return []
    
    words = text.split()
    lines, current = [], ""
    
    for word in words:
        trial = (current + " " + word).strip()
        try:
            text_width = draw.textbbox((0, 0), trial, font=font)[2]
        except:
            # Fallback for older Pillow versions
            text_width = draw.textsize(trial, font=font)[0]
        
        if text_width <= max_width:
            current = trial
        else:
            if current:
                lines.append(current)
            current = word
    
    if current:
        lines.append(current)
    
    if max_lines and len(lines) > max_lines:
        # Truncate with ellipsis
        lines = lines[:max_lines]
        if lines and lines[-1] and not lines[-1].endswith("…"):
            while len(lines[-1]) > 1:
                trial = lines[-1][:-1] + "…"
                try:
                    text_width = draw.textbbox((0, 0), trial, font=font)[2]
                except:
                    text_width = draw.textsize(trial, font=font)[0]
                if text_width <= max_width:
                    lines[-1] = trial
                    break
                lines[-1] = lines[-1][:-1]
    
    return lines

def normalize_columns(df, cfg):
    """Normalize CSV column names to standard format"""
    colmap = {}
    for target, options in cfg["csv_columns"].items():
        for opt in options:
            if opt in df.columns:
                colmap[target] = opt
                break
        if target not in colmap:
            colmap[target] = None
    
    # Rename available columns to standard names
    rename_dict = {colmap[k]: k for k in colmap if colmap[k]}
    df = df.rename(columns=rename_dict)
    
    # Ensure required columns exist
    required_cols = ["title", "description", "category", "date", "url"]
    for col in required_cols:
        if col not in df.columns:
            df[col] = ""
    
    return df

def parse_date(val):
    """Parse date string to datetime"""
    if pd.isna(val) or str(val).strip() == "":
        return pd.NaT
    try:
        return dateparser.parse(str(val), fuzzy=True)
    except Exception:
        return pd.NaT

def load_csv_sorted(cfg):
    """Load and sort CSV data"""
    csv_path = cfg["paths"]["csv_source"]
    if not os.path.exists(csv_path):
        raise FileNotFoundError(f"CSV source not found: {csv_path}")
    
    df = pd.read_csv(csv_path, encoding="utf-8")
    df = normalize_columns(df, cfg)
    df["date_parsed"] = df["date"].apply(parse_date)
    df = df.sort_values(by=["date_parsed", "title"], ascending=[True, True], na_position="last")
    df.reset_index(drop=True, inplace=True)
    return df

def load_processed_set(cfg):
    """Load set of already processed record hashes"""
    tracking_dir = cfg["paths"]["tracking_dir"]
    os.makedirs(tracking_dir, exist_ok=True)
    
    proc_file = os.path.join(tracking_dir, "processed_records.csv")
    if not os.path.exists(proc_file):
        # Create header for tracking file
        with open(proc_file, 'w', encoding='utf-8') as f:
            f.write("row_index,row_hash,story_path,thumb_path,source_csv,title_slug,date,url\n")
        return set()
    
    try:
        df = pd.read_csv(proc_file)
        if 'row_hash' in df.columns:
            hashes = df["row_hash"].dropna().astype(str).tolist()
            return set(hashes)
        return set()
    except Exception:
        return set()

def update_tracking(cfg, info):
    """Update tracking files with new processed record"""
    tracking_dir = cfg["paths"]["tracking_dir"]
    proc_file = os.path.join(tracking_dir, "processed_records.csv")
    
    # Append to CSV tracking file
    with open(proc_file, "a", encoding="utf-8", newline='') as f:
        row = "{},{},{},{},{},{},{},{}\n".format(
            info["row_index"], info["row_hash"], info["story_path"],
            info["thumb_path"], info["source_csv"], info["title_slug"],
            info["date"], info["url"]
        )
        f.write(row)
    
    # Update JSON index
    idx_path = os.path.join(tracking_dir, "story_index.json")
    try:
        idx = {}
        if os.path.exists(idx_path):
            with open(idx_path, "r", encoding="utf-8") as f:
                content = f.read().strip()
                if content:
                    idx = json.loads(content)
        
        idx[info["row_hash"]] = info
        
        with open(idx_path, "w", encoding="utf-8") as f:
            json.dump(idx, f, indent=2, ensure_ascii=False)
    except Exception as e:
        logging.exception("Failed updating story_index.json: %s", e)

def pick_random_background(cfg):
    """Pick a random background image"""
    bg_dir = cfg["paths"]["assets_backgrounds"]
    if not os.path.exists(bg_dir):
        raise RuntimeError(f"Background directory not found: {bg_dir}")
    
    valid_extensions = (".png", ".jpg", ".jpeg", ".bmp", ".tiff")
    files = [f for f in os.listdir(bg_dir) if f.lower().endswith(valid_extensions)]
    
    if not files:
        raise RuntimeError(f"No background images found in {bg_dir}")
    
    return os.path.join(bg_dir, random.choice(files))

def load_logo(cfg, max_width):
    """Load and resize logo image"""
    logo_dir = cfg["paths"]["assets_logos"]
    if not os.path.exists(logo_dir):
        return None
    
    valid_extensions = (".png", ".jpg", ".jpeg", ".bmp", ".tiff")
    files = [f for f in os.listdir(logo_dir) if f.lower().endswith(valid_extensions)]
    
    if not files:
        return None
    
    logo_path = os.path.join(logo_dir, files[0])
    try:
        logo = Image.open(logo_path).convert("RGBA")
        w, h = logo.size
        if w > max_width:
            ratio = max_width / float(w)
            new_size = (int(w * ratio), int(h * ratio))
            logo = logo.resize(new_size, Image.LANCZOS)
        return logo
    except Exception as e:
        logging.error(f"Error loading logo: {e}")
        return None

def draw_header(draw, cfg, W, margin, logo_img, canvas):
    """Draw the header with title and logo"""
    header_font = pick_font(cfg["paths"]["assets_fonts"], 
                           cfg["render"]["header_font"], 
                           cfg["render"]["header_font_size"])
    
    text = "CYBER BYTES"
    x = margin
    y = margin + 6
    
    # Draw header text
    draw.text((x, y), text, font=header_font, fill=(255, 255, 255))
    
    # Draw rule line
    try:
        text_width = draw.textbbox((0, 0), text, font=header_font)[2]
    except:
        text_width = draw.textsize(text, font=header_font)[0]
    
    rule_x1 = x + text_width + 24
    rule_y = y + header_font.size // 2 + 6
    draw.line((rule_x1, rule_y, W - margin, rule_y), fill=(255, 255, 255), width=4)
    
    # Draw logo in top-right corner
    if logo_img:
        lx = W - cfg["render"]["logo_top_right_margin"] - logo_img.size[0]
        ly = margin
        canvas.alpha_composite(logo_img, (lx, ly))

def draw_category_pill(draw, cfg, y_top, W):
    """Draw the colorful category pill/ribbon"""
    palette = [hex_to_rgb(color) for color in cfg["render"]["category_palette_hex"]]
    h = cfg["render"]["category_pill_height"]
    left = cfg["render"]["category_pill_left"]
    
    # Calculate segment widths
    total_width = W - (2 * left)
    widths = [
        int(total_width * 0.5),  # Main segment
        int(total_width * 0.12), # Small segment
        int(total_width * 0.10), # Smaller segment
        int(total_width * 0.1)   # Smallest segment
    ]
    
    x = left
    for i, w in enumerate(widths):
        color = palette[i % len(palette)]
        draw.rectangle([x, y_top, x + w, y_top + h], fill=color)
        x += w
    
    return (cfg["render"]["category_pill_left"], y_top, x, y_top + h)

def draw_card(canvas, draw, cfg, y_top, W, H, category, title, desc):
    """Draw the main content card with text"""
    margin = cfg["render"]["safe_margin"]
    pad = cfg["render"]["card_padding"]
    radius = cfg["render"]["card_radius"]
    
    x1 = margin
    x2 = W - margin
    card_top = y_top + 20
    card_bottom = min(H - margin - 140, card_top + int(H * 0.48))
    
    # Draw shadow if enabled
    if cfg["render"]["card_shadow"]:
        shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        shadow_draw = ImageDraw.Draw(shadow)
        rounded_rectangle(shadow_draw, (x1 + 6, card_top + 8, x2 + 6, card_bottom + 8), 
                         radius, fill=(0, 0, 0, 140))
        shadow = shadow.filter(ImageFilter.GaussianBlur(8))
        canvas.alpha_composite(shadow)
    
    # Draw main card
    card = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    card_draw = ImageDraw.Draw(card)
    rounded_rectangle(card_draw, (x1, card_top, x2, card_bottom), 
                     radius, fill=hex_to_rgb(cfg["render"]["card_bg_hex"]))
    canvas.alpha_composite(card)
    
    # Setup fonts and colors
    title_font = pick_font(cfg["paths"]["assets_fonts"], 
                          cfg["render"]["title_font"], 
                          cfg["render"]["title_font_size"])
    desc_font = pick_font(cfg["paths"]["assets_fonts"], 
                         cfg["render"]["desc_font"], 
                         cfg["render"]["desc_font_size"])
    
    text_color = hex_to_rgb(cfg["render"]["text_color_hex"])
    desc_color = hex_to_rgb(cfg["render"]["desc_color_hex"])
    
    # Calculate text area
    text_x = x1 + pad
    text_width = (x2 - x1) - 2 * pad
    y = card_top + pad
    
    # Draw title
    title_lines = wrap_text(draw, title, title_font, text_width, max_lines=3)
    for line in title_lines:
        draw.text((text_x, y), line, font=title_font, fill=text_color)
        y += title_font.size + 10
    
    # Draw description
    y += 8
    desc_lines = wrap_text(draw, desc, desc_font, text_width, max_lines=10)
    for line in desc_lines:
        draw.text((text_x, y), line, font=desc_font, fill=desc_color)
        y += desc_font.size + 6

def render_story(cfg, row, row_index):
    """Render a complete Instagram story"""
    W = cfg["render"]["canvas_width"]
    H = cfg["render"]["canvas_height"]
    margin = cfg["render"]["safe_margin"]
    
    # Load and resize background
    try:
        bg_path = pick_random_background(cfg)
        bg = Image.open(bg_path).convert("RGBA")
        bg = bg.resize((W, H), Image.LANCZOS)
    except Exception as e:
        logging.error(f"Error loading background: {e}")
        # Create a default gradient background
        bg = Image.new("RGBA", (W, H), (20, 20, 80, 255))
    
    # Create main canvas
    canvas = Image.new("RGBA", (W, H))
    canvas.alpha_composite(bg)
    draw = ImageDraw.Draw(canvas)
    
    # Load logo
    logo = load_logo(cfg, cfg["render"]["logo_max_width"])
    
    # Draw header with logo
    draw_header(draw, cfg, W, margin, logo, canvas)
    
    # Draw category ribbon
    cat_rect = draw_category_pill(draw, cfg, y_top=H // 3, W=W)
    
    # Extract content
    category = str(row.get("category", "Update")).strip()
    title = str(row.get("title", "")).strip()
    desc = str(row.get("description", "")).strip()
    
    # Draw category text on the ribbon
    if category:
        cat_font = pick_font(cfg["paths"]["assets_fonts"], cfg["render"]["desc_font"], 36)
        draw.text((cat_rect[0] + 16, cat_rect[1] + 20), category, 
                 font=cat_font, fill=(255, 255, 255))
    
    # Draw main content card
    draw_card(canvas, draw, cfg, y_top=cat_rect[3], W=W, H=H, 
              category=category, title=title, desc=desc)
    
    return canvas

def ensure_directories(cfg):
    """Ensure all required directories exist"""
    dirs_to_create = [
        cfg["paths"]["output_stories"],
        cfg["paths"]["output_thumbs"],
        cfg["paths"]["tracking_dir"],
        cfg["paths"]["log_dir"]
    ]
    
    for dir_path in dirs_to_create:
        os.makedirs(dir_path, exist_ok=True)

def generate_all():
    """Generate stories for all unprocessed CSV rows"""
    cfg = load_config()
    setup_logging(cfg)
    ensure_directories(cfg)
    logger = logging.getLogger("generator")
    
    try:
        df = load_csv_sorted(cfg)
        processed = load_processed_set(cfg)
        
        logger.info("Rows in CSV: %d | Already processed: %d", len(df), len(processed))
        
        out_count = 0
        for idx, row in df.iterrows():
            digest = row_digest(row)
            if digest in processed:
                continue
            
            # Generate story
            try:
                story = render_story(cfg, row, idx)
                
                # Create filename
                title_slug = slugify(row.get("title", ""))
                dt = row.get("date_parsed")
                if pd.isna(dt):
                    dtstamp = "undated"
                else:
                    dtstamp = pd.to_datetime(dt).strftime("%Y%m%d")
                
                fname = f"{dtstamp}_{idx:05d}_{title_slug}.png"
                out_path = os.path.join(cfg["paths"]["output_stories"], fname)
                
                # Save story
                story.save(out_path, format="PNG")
                
                # Save metadata
                meta = {
                    "row_index": int(idx),
                    "row_hash": digest,
                    "source_csv": cfg["paths"]["csv_source"],
                    "title": str(row.get("title", "")),
                    "category": str(row.get("category", "")),
                    "date": str(row.get("date", "")),
                    "url": str(row.get("url", "")),
                    "output_file": out_path
                }
                
                meta_path = out_path.replace(".png", ".json")
                with open(meta_path, "w", encoding="utf-8") as f:
                    json.dump(meta, f, indent=2, ensure_ascii=False)
                
                # Generate thumbnail
                thumb_path = ""
                if cfg["thumbnail"]["enabled"]:
                    thumb_fname = fname.replace(".png", ".jpg")
                    thumb_path = os.path.join(cfg["paths"]["output_thumbs"], thumb_fname)
                    
                    tw = cfg["thumbnail"]["width"]
                    th = cfg["thumbnail"]["height"]
                    thumb = story.convert("RGB").resize((tw, th), Image.LANCZOS)
                    thumb.save(thumb_path, "JPEG", quality=cfg["thumbnail"]["jpg_quality"])
                
                # Update tracking
                tracking_info = {
                    "row_index": idx,
                    "row_hash": digest,
                    "story_path": out_path.replace("\\", "/"),
                    "thumb_path": thumb_path.replace("\\", "/"),
                    "source_csv": cfg["paths"]["csv_source"].replace("\\", "/"),
                    "title_slug": title_slug,
                    "date": str(row.get("date", "")),
                    "url": str(row.get("url", ""))
                }
                
                update_tracking(cfg, tracking_info)
                
                out_count += 1
                logger.info("Generated: %s", out_path)
                
            except Exception as e:
                logger.error(f"Error generating story for row {idx}: {e}")
                continue
        
        logger.info("Done. New stories generated: %d", out_count)
        
    except Exception as e:
        logger.error(f"Error in generate_all: {e}")
        raise

def generate_one():
    """Generate exactly one next unprocessed story"""
    cfg = load_config()
    setup_logging(cfg)
    ensure_directories(cfg)
    logger = logging.getLogger("generator")
    
    try:
        df = load_csv_sorted(cfg)
        processed = load_processed_set(cfg)
        
        for idx, row in df.iterrows():
            digest = row_digest(row)
            if digest in processed:
                continue
            
            # Generate single story
            story = render_story(cfg, row, idx)
            
            # Create filename
            title_slug = slugify(row.get("title", ""))
            dt = row.get("date_parsed")
            dtstamp = "undated" if pd.isna(dt) else pd.to_datetime(dt).strftime("%Y%m%d")
            
            fname = f"{dtstamp}_{idx:05d}_{title_slug}.png"
            out_path = os.path.join(cfg["paths"]["output_stories"], fname)
            
            # Save story
            story.save(out_path, "PNG")
            
            # Save metadata
            meta = {
                "row_index": int(idx),
                "row_hash": digest,
                "source_csv": cfg["paths"]["csv_source"],
                "title": str(row.get("title", "")),
                "category": str(row.get("category", "")),
                "date": str(row.get("date", "")),
                "url": str(row.get("url", "")),
                "output_file": out_path
            }
            
            with open(out_path.replace(".png", ".json"), "w", encoding="utf-8") as f:
                json.dump(meta, f, indent=2, ensure_ascii=False)
            
            # Generate thumbnail
            thumb_path = ""
            if cfg["thumbnail"]["enabled"]:
                thumb_fname = fname.replace(".png", ".jpg")
                thumb_path = os.path.join(cfg["paths"]["output_thumbs"], thumb_fname)
                
                tw = cfg["thumbnail"]["width"]
                th = cfg["thumbnail"]["height"]
                thumb = story.convert("RGB").resize((tw, th), Image.LANCZOS)
                thumb.save(thumb_path, "JPEG", quality=cfg["thumbnail"]["jpg_quality"])
            
            # Update tracking
            tracking_info = {
                "row_index": idx,
                "row_hash": digest,
                "story_path": out_path.replace("\\", "/"),
                "thumb_path": thumb_path.replace("\\", "/"),
                "source_csv": cfg["paths"]["csv_source"].replace("\\", "/"),
                "title_slug": title_slug,
                "date": str(row.get("date", "")),
                "url": str(row.get("url", ""))
            }
            
            update_tracking(cfg, tracking_info)
            logger.info("Generated ONE: %s", out_path)
            return
        
        logger.info("Nothing new to generate - all records processed.")
        
    except Exception as e:
        logger.error(f"Error in generate_one: {e}")
        raise

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--one", action="store_true", help="Generate only one story")
    args = parser.parse_args()
    
    if args.one:
        generate_one()
    else:
        generate_all()