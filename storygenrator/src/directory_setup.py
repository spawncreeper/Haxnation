#!/usr/bin/env python3
"""
Directory Setup Script for Haxnation Story Generator
Creates all required directories and sets up the project structure
"""

import os
import json
from pathlib import Path

def create_directory_structure():
    """Create the complete directory structure for the project"""
    
    # Get the project root (parent of src directory)
    current_dir = Path(__file__).parent
    project_root = current_dir.parent
    
    print(f"🚀 Setting up Haxnation Story Generator directories...")
    print(f"📁 Project root: {project_root}")
    print("-" * 60)
    
    # Define required directories
    directories = [
        "assets/backgrounds",
        "assets/logos", 
        "assets/fonts",
        "output/stories",
        "output/thumbnails",
        "output/archive",
        "data/tracking",
        "data/backup",
        "logs",
        "config"
    ]
    
    # Create all directories
    created_count = 0
    for dir_path in directories:
        full_path = project_root / dir_path
        if not full_path.exists():
            full_path.mkdir(parents=True, exist_ok=True)
            print(f"📁 Created: {dir_path}")
            created_count += 1
        else:
            print(f"✅ Exists: {dir_path}")
    
    # Create placeholder files to preserve empty directories
    placeholder_files = {
        "assets/backgrounds/.gitkeep": "# Background images go here (PNG, JPG, JPEG)\n",
        "assets/logos/.gitkeep": "# Haxnation logo goes here (PNG recommended)\n", 
        "assets/fonts/.gitkeep": "# Custom fonts go here (TTF files)\n# Inter fonts recommended for best results\n",
        "data/backup/.gitkeep": "# Backup files stored here\n",
        "logs/.gitkeep": "# Log files stored here\n"
    }
    
    for file_path, content in placeholder_files.items():
        full_path = project_root / file_path
        if not full_path.exists():
            with open(full_path, 'w', encoding='utf-8') as f:
                f.write(content)
            print(f"📄 Created: {file_path}")
    
    # Create logging config if it doesn't exist
    logging_config_path = project_root / "config" / "logging.json"
    if not logging_config_path.exists():
        logging_config = {
            "version": 1,
            "formatters": {
                "standard": {
                    "format": "%(asctime)s [%(levelname)s] %(name)s: %(message)s"
                }
            },
            "handlers": {
                "console": {
                    "class": "logging.StreamHandler",
                    "formatter": "standard",
                    "level": "INFO"
                },
                "file": {
                    "class": "logging.FileHandler",
                    "filename": str(project_root / "logs" / "storygen.log"),
                    "formatter": "standard",
                    "level": "INFO",
                    "encoding": "utf-8"
                }
            },
            "loggers": {
                "generator": {
                    "level": "INFO",
                    "handlers": ["console", "file"],
                    "propagate": False
                }
            },
            "root": {
                "level": "INFO",
                "handlers": ["console", "file"]
            }
        }
        
        with open(logging_config_path, 'w', encoding='utf-8') as f:
            json.dump(logging_config, f, indent=2)
        print(f"📄 Created: config/logging.json")
    
    print("-" * 60)
    if created_count > 0:
        print(f"🎉 Setup complete! Created {created_count} new directories.")
    else:
        print("✅ All directories already exist.")
    
    # Check for required assets
    print("\n📋 Asset Check:")
    bg_dir = project_root / "assets" / "backgrounds"
    logo_dir = project_root / "assets" / "logos"
    
    bg_files = list(bg_dir.glob("*.png")) + list(bg_dir.glob("*.jpg")) + list(bg_dir.glob("*.jpeg"))
    logo_files = list(logo_dir.glob("*.png")) + list(logo_dir.glob("*.jpg")) + list(logo_dir.glob("*.jpeg"))
    
    if bg_files:
        print(f"✅ Background images: {len(bg_files)} found")
    else:
        print("⚠️  No background images found in assets/backgrounds/")
        print("   Add PNG/JPG images to this folder before generating stories")
    
    if logo_files:
        print(f"✅ Logo images: {len(logo_files)} found")
    else:
        print("⚠️  No logo images found in assets/logos/")
        print("   Add your Haxnation logo (PNG recommended) to this folder")
    
    print("\n🚀 Ready to generate stories!")
    print("   Run: python src/story_generator.py --one")

def check_dependencies():
    """Check if required Python packages are installed"""
    required_packages = [
        'PIL', 'pandas', 'numpy', 'dateutil'
    ]
    
    missing = []
    for package in required_packages:
        try:
            __import__(package)
        except ImportError:
            missing.append(package)
    
    if missing:
        print(f"⚠️  Missing packages: {', '.join(missing)}")
        print("   Run: pip install -r requirements.txt")
        return False
    else:
        print("✅ All required packages are installed")
        return True

if __name__ == "__main__":
    print("🔧 Checking dependencies...")
    deps_ok = check_dependencies()
    print()
    
    create_directory_structure()
    
    if not deps_ok:
        print("\n❌ Please install missing dependencies first:")
        print("   pip install -r requirements.txt")
    else:
        print("\n✅ Project setup complete and ready to use!")