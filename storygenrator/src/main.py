#!/usr/bin/env python3
"""
Main entry point for Haxnation Story Generator
Handles command line arguments and orchestrates story generation
"""

import argparse
import sys
import os
import logging

# Add the project root to Python path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

try:
    from story_generator import generate_one, generate_all, load_config, setup_logging
except ImportError as e:
    print(f"❌ Import error: {e}")
    print("Make sure you're running this from the correct directory")
    sys.exit(1)

def main():
    """Main function to handle command line arguments"""
    parser = argparse.ArgumentParser(
        description='Haxnation Cyber Bytes Instagram Story Generator',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py --single          Generate one story
  python main.py --batch 5         Generate 5 stories
  python main.py --all             Generate all unprocessed stories
  python main.py --single --quick  Generate one story (minimal output)
        """
    )
    
    parser.add_argument('--single', action='store_true',
                       help='Generate exactly one story')
    parser.add_argument('--batch', type=int, metavar='N',
                       help='Generate N stories')
    parser.add_argument('--all', action='store_true',
                       help='Generate all unprocessed stories')
    parser.add_argument('--quick', action='store_true',
                       help='Quick mode with minimal output')
    
    args = parser.parse_args()
    
    # Default to single if no specific mode chosen
    if not any([args.single, args.batch, args.all]):
        args.single = True
    
    try:
        # Load config and setup
        cfg = load_config()
        setup_logging(cfg)
        logger = logging.getLogger("main")
        
        if not args.quick:
            print("🎭 HAXNATION CYBER BYTES STORY GENERATOR")
            print("=" * 50)
        
        # Execute based on arguments
        if args.single:
            if not args.quick:
                print("📱 Generating single story...")
            generate_one()
            if not args.quick:
                print("✅ Single story generation complete!")
                
        elif args.batch:
            print(f"📱 Generating {args.batch} stories...")
            # Import here to avoid circular imports
            from story_generator import load_csv_sorted, load_processed_set, row_digest, render_story
            from story_generator import ensure_directories, update_tracking, slugify
            import pandas as pd
            
            ensure_directories(cfg)
            df = load_csv_sorted(cfg)
            processed = load_processed_set(cfg)
            
            count = 0
            for idx, row in df.iterrows():
                if count >= args.batch:
                    break
                    
                digest = row_digest(row)
                if digest in processed:
                    continue
                
                try:
                    # Generate story (simplified version for batch)
                    story = render_story(cfg, row, idx)
                    
                    # Create filename
                    title_slug = slugify(row.get("title", ""))
                    dt = row.get("date_parsed")
                    dtstamp = "undated" if pd.isna(dt) else pd.to_datetime(dt).strftime("%Y%m%d")
                    
                    fname = f"{dtstamp}_{idx:05d}_{title_slug}.png"
                    out_path = os.path.join(cfg["paths"]["output_stories"], fname)
                    
                    # Save story
                    story.save(out_path, "PNG")
                    
                    # Update tracking
                    tracking_info = {
                        "row_index": idx,
                        "row_hash": digest,
                        "story_path": out_path.replace("\\", "/"),
                        "thumb_path": "",
                        "source_csv": cfg["paths"]["csv_source"].replace("\\", "/"),
                        "title_slug": title_slug,
                        "date": str(row.get("date", "")),
                        "url": str(row.get("url", ""))
                    }
                    
                    update_tracking(cfg, tracking_info)
                    count += 1
                    print(f"✅ Generated {count}/{args.batch}: {title_slug[:50]}...")
                    
                except Exception as e:
                    logger.error(f"Error generating story {idx}: {e}")
                    continue
            
            print(f"✅ Batch generation complete! Generated {count} stories.")
            
        elif args.all:
            print("📱 Generating all unprocessed stories...")
            generate_all()
            print("✅ All stories generation complete!")
        
        if not args.quick:
            print("\n🎉 Story generation finished!")
            print(f"📁 Check output folder: {cfg['paths']['output_stories']}")
    
    except KeyboardInterrupt:
        print("\n⚠️  Generation cancelled by user")
        sys.exit(1)
    except FileNotFoundError as e:
        print(f"❌ File not found: {e}")
        print("Make sure your CSV source file exists and paths are correct in config.json")
        sys.exit(1)
    except Exception as e:
        print(f"❌ Error: {e}")
        if not args.quick:
            import traceback
            traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()