# 🎭 HAXNATION Cyber Bytes – Instagram Story Generator

An automated story generation tool that creates engaging Instagram stories from cybersecurity news (scraped via BleepingComputer crawler).  
It supports custom branding, backgrounds, fonts, and automated tracking to prevent duplicates.

---

## 🚀 Quick Start

1. **Add Assets**
   - Put **backgrounds** in `assets/backgrounds/`
   - Put **HAX logo** in `assets/logos/`
   - (Optional) Place custom fonts in `assets/fonts/`

2. **Prepare Input**
- Ensure your crawler CSV exists at:  
     ```
     D:/spawn/Haxnation/CodeBytes/bleepingcrawler/bleeping_articles.csv
     ```

3. **Install Dependencies**
   ```bash
   pip install -r requirements.txt

4. **Run Generator**

   ```bash
   Double-click story_generator.bat (installs dependencies & prepares folders).
   ```
   ```
   Run generate_one.bat to test a single story.
   ```
   ```
   Run generate_all.bat for batch generation.
   ```
---

## 📁 Project Structure
```graphql 
storygenrator/
├── 📁 assets/
│   ├── 📁 backgrounds/          # Background images
│   ├── 📁 logos/                # Haxnation logo  
│   └── 📁 fonts/                # Custom fonts (optional)
├── 📁 output/
│   ├── 📁 stories/              # Generated stories
│   ├── 📁 thumbnails/           # Story thumbnails
│   └── 📁 archive/              # Archived stories
├── 📁 data/
│   ├── 📁 tracking/             # Tracks processed CSV records
│   └── 📁 backup/               # Backup data
├── 📁 src/                      # Source code
├── 📁 config/                   # Configuration files
└── 📁 logs/                     # Log files
```
## 📊 Features  

- 🎨 **Custom backgrounds integration**  
- 🏷️ **Automatic Haxnation logo branding**  
- 📈 **Progress tracking with CSV sidecar metadata**  
- 🗂️ **Automatic archiving of old stories**  
- 📊 **Statistics dashboard** (`show_stats.bat`)  
- 🎯 **Batch processing** (oldest → newest by CSV date)  

## 🛠️ Configuration  

Edit `config/config.json` to customize:  

- 📂 **Paths** for input/output  
- 📐 **Story dimensions, fonts, colors**  
- 🖼️ **Output formats** (`png`, `jpg`)  
- 🖼️ **Thumbnail quality & size**  
- 📜 **Logging preferences**  

# 📝 Notes  

- 📌 Stories are generated in order (**oldest → newest**) from the CSV.  

- 🗂️ Each story saves a sidecar `.json` with:  
  - 🔢 **row_index** (CSV row number)  
  - 🧩 **row_hash** (to avoid duplicates across runs)  

- 📊 **Tracking file:** `data/tracking/processed_records.csv`  
  - ✅ Prevents duplicates between sessions.  

# #📂 Outputs  

- 🖼️ `output/stories/*.png` → **Full stories**  
- 📝 `output/thumbnails/*.jpg` → **Quick previews**  
- 🗄️ `output/archive/` → **Auto-archived old stories**  

## 📝 License  

© 2025 **Haxnation** – All rights reserved  


**✨ Happy Story Generating! 🎉**