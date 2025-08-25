import pandas as pd
from PIL import Image, ImageDraw, ImageFont
import textwrap
import os
import re
import random
from typing import Tuple, List, Union
import math

class CyberPostGenerator:
    def __init__(self, background_images: Union[str, List[str]], output_folder: str = "generated_posts"):
        """
        Initialize the post generator
        
        Args:
            background_images: Single background image path or list of background image paths
            output_folder: Folder to save generated images
        """
        # Handle both single path and list of paths
        if isinstance(background_images, str):
            self.background_paths = [background_images]
        else:
            self.background_paths = background_images
        
        # Validate all background images exist
        for bg_path in self.background_paths:
            if not os.path.exists(bg_path):
                raise FileNotFoundError(f"Background image not found: {bg_path}")
        
        self.output_folder = output_folder
        
        # Create output folder if it doesn't exist
        os.makedirs(output_folder, exist_ok=True)
        
        # Color scheme - exact match to reference image
        self.colors = {
            'title_blue': '#2563eb',  # Bright blue for title
            'description_gray': '#64748b',  # Gray for description
            'header_blue': '#3b82f6',  # Blue gradient start
            'header_purple': '#8b5cf6',  # Purple middle
            'header_cyan': '#06b6d4',  # Cyan gradient end
            'category_text': '#ffffff',
            'white_block': '#ffffff',
            'circle_blue': '#2563eb',  # Blue circles
            'circle_cyan': '#06b6d4'   # Cyan circle
        }
        
        # Font settings
        self.fonts = self._load_fonts()
        
    def _select_random_background(self) -> str:
        """Randomly select a background image from available backgrounds"""
        return random.choice(self.background_paths)
    
    def _load_fonts(self):
        """Load appropriate fonts for different text elements"""
        fonts = {}
        
        # Try to load system fonts, fall back to default if not available
        font_paths = {
            'windows': {
                'bold': 'C:/Windows/Fonts/arialbd.ttf',
                'regular': 'C:/Windows/Fonts/arial.ttf'
            },
            'mac': {
                'bold': '/System/Library/Fonts/Arial Bold.ttf',
                'regular': '/System/Library/Fonts/Arial.ttf'
            },
            'linux': {
                'bold': '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',
                'regular': '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
            }
        }
        
        # Try to load fonts from different OS paths
        for os_type, paths in font_paths.items():
            try:
                fonts['title'] = ImageFont.truetype(paths['bold'], 35)  # Larger, bold title
                fonts['description'] = ImageFont.truetype(paths['regular'], 30)  # Smaller description
                fonts['category'] = ImageFont.truetype(paths['bold'], 20)  # Medium category
                break
            except:
                continue
        
        # Fall back to default font if no system fonts found
        if not fonts:
            try:
                fonts['title'] = ImageFont.truetype("arial.ttf", 35)
                fonts['description'] = ImageFont.truetype("arial.ttf", 30)
                fonts['category'] = ImageFont.truetype("arial.ttf", 20)
            except:
                fonts['title'] = ImageFont.load_default()
                fonts['description'] = ImageFont.load_default()
                fonts['category'] = ImageFont.load_default()
        
        return fonts
    
    def _generate_category(self, title: str, description: str) -> str:
        """Auto-generate category from title and description keywords"""
        keywords_map = {
            'vulnerability': 'Critical Vulnerability',
            'exploit': 'Security Exploit',
            'breach': 'Data Breach',
            'ransomware': 'Malware Alert',
            'malware': 'Malware Alert',
            'phishing': 'Phishing Alert',
            'supply chain': 'Supply Chain',
            'apt': 'Nation State',
            'nation': 'Nation State',
            'infrastructure': 'Infrastructure Attack',
            'insider': 'Insider Threat',
            'crypto': 'Crypto Security',
            'defi': 'Crypto Security',
            'service': 'Service Disruption',
            'zero-day': 'Zero Day',
            'disruption': 'Service Disruption'
        }
        
        text = (title + " " + description).lower()
        
        for keyword, category in keywords_map.items():
            if keyword in text:
                return category
        
        return "Security Alert"
    
    def _wrap_text(self, text: str, font: ImageFont, max_width: int) -> List[str]:
        """Wrap text to fit within specified width"""
        words = text.split()
        lines = []
        current_line = []
        
        for word in words:
            # Test if adding this word would exceed max width
            test_line = ' '.join(current_line + [word])
            bbox = font.getbbox(test_line)
            text_width = bbox[2] - bbox[0]
            
            if text_width <= max_width:
                current_line.append(word)
            else:
                if current_line:
                    lines.append(' '.join(current_line))
                    current_line = [word]
                else:
                    # Single word is too long, add it anyway
                    lines.append(word)
        
        if current_line:
            lines.append(' '.join(current_line))
        
        return lines
    
    def _calculate_text_height(self, lines: List[str], font: ImageFont, line_spacing: int = 8) -> int:
        """Calculate total height of wrapped text"""
        if not lines:
            return 0
        
        # Get height of one line
        sample_bbox = font.getbbox(lines[0])
        line_height = sample_bbox[3] - sample_bbox[1]
        
        # Calculate total height
        total_height = len(lines) * line_height + (len(lines) - 1) * line_spacing
        return total_height
    
    def _calculate_block_dimensions(self, title: str, description: str) -> Tuple[int, int]:
        """Calculate optimal white block dimensions based on text content"""
        padding = 40
        max_content_width = 500  # Fixed content width
        
        # Wrap text
        title_lines = self._wrap_text(title, self.fonts['title'], max_content_width)
        desc_lines = self._wrap_text(description, self.fonts['description'], max_content_width)
        
        # Calculate heights
        title_height = self._calculate_text_height(title_lines, self.fonts['title'], 8)
        desc_height = self._calculate_text_height(desc_lines, self.fonts['description'], 6)
        
        # Calculate total content height
        content_height = title_height + 30 + desc_height  # 30px gap between title and description
        
        # Add padding and space for decorative circles
        block_width = max_content_width + (padding * 2)
        block_height = content_height + (padding * 2) + 50  # Extra space for circles
        
        # Ensure minimum dimensions
        block_width = max(block_width, 450)
        block_height = max(block_height, 300)
        
        return int(block_width), int(block_height)
    
    def _draw_three_color_gradient_header(self, draw, bbox):
        """Draw 3-color gradient header: blue → purple → cyan"""
        x1, y1, x2, y2 = bbox
        gradient_steps = 100
        step_width = (x2 - x1) / gradient_steps
        
        for i in range(gradient_steps):
            # Calculate position for this gradient step
            step_x = x1 + (i * step_width)
            step_rect = [int(step_x), y1, int(step_x + step_width + 1), y2]
            
            # Calculate color progression: blue → purple → cyan
            ratio = i / gradient_steps
            
            if ratio <= 0.5:
                # First half: blue to purple
                local_ratio = ratio * 2  # 0 to 1
                # Blue: #3b82f6, Purple: #8b5cf6
                r = int(0x3b + (0x8b - 0x3b) * local_ratio)
                g = int(0x82 + (0x5c - 0x82) * local_ratio)
                b = int(0xf6 + (0xf6 - 0xf6) * local_ratio)
            else:
                # Second half: purple to cyan
                local_ratio = (ratio - 0.5) * 2  # 0 to 1
                # Purple: #8b5cf6, Cyan: #06b6d4
                r = int(0x8b + (0x06 - 0x8b) * local_ratio)
                g = int(0x5c + (0xb6 - 0x5c) * local_ratio)
                b = int(0xf6 + (0xd4 - 0xf6) * local_ratio)
            
            color = f'#{r:02x}{g:02x}{b:02x}'
            draw.rectangle(step_rect, fill=color)
    
    def _draw_three_circles_half_overlap(self, draw, block_x, block_y, block_width, block_height):
        """Draw three decorative circles half inside and half outside the white block"""
        circle_radius = 15
        circle_spacing = 35
        
        # Position circles on the bottom edge of the white block (half in, half out)
        circles_start_x = block_x + block_width - 140  # From right edge
        circles_y = block_y + block_height  # Exactly on the bottom edge
        
        # Circle colors: blue, cyan, blue (matching reference image)
        circle_colors = [self.colors['circle_blue'], self.colors['circle_cyan'], self.colors['circle_blue']]
        
        for i, color in enumerate(circle_colors):
            circle_x = circles_start_x + (i * circle_spacing)
            circle_bbox = [
                circle_x - circle_radius,
                circles_y - circle_radius,  # Half above the edge
                circle_x + circle_radius,
                circles_y + circle_radius   # Half below the edge
            ]
            draw.ellipse(circle_bbox, fill=color)
    
    def generate_post(self, title: str, description: str, category: str = None, output_filename: str = None) -> str:
        """Generate a single post image"""
        # Randomly select a background image
        selected_background = self._select_random_background()
        background = Image.open(selected_background)
        img_width, img_height = background.size
        
        print(f"Using background: {os.path.basename(selected_background)}")  # Show which background was selected
        
        # Auto-generate category if not provided
        if not category or category.strip() == '':
            category = self._generate_category(title, description)
        
        # Calculate block dimensions
        block_width, block_height = self._calculate_block_dimensions(title, description)
        
        # Position the white block (centered horizontally, positioned vertically)
        block_x = (img_width - block_width) // 2
        block_y = int(img_height * 0.35)  # Position higher up
        
        # Category header dimensions
        category_height = 55
        category_y = block_y - category_height
        
        # Create drawing context
        draw = ImageDraw.Draw(background)
       
        # Draw category header with 3-color gradient (blue → purple → cyan)
        header_bbox = [block_x, category_y, block_x + block_width, block_y]
        self._draw_three_color_gradient_header(draw, header_bbox)
        
        # Draw category text
        category_bbox = self.fonts['category'].getbbox(category)
        category_text_x = block_x + 25  # Left padding
        category_text_y = category_y + (category_height - (category_bbox[3] - category_bbox[1])) // 2
        
        draw.text((category_text_x, category_text_y), category, 
                 fill=self.colors['category_text'], font=self.fonts['category'])
        
        # Draw white content block with rounded corners
        white_rect = [block_x, block_y, block_x + block_width, block_y + block_height]
        draw.rounded_rectangle(white_rect, radius=15, fill=self.colors['white_block'])
        
        # Draw title (blue text, bold, larger)
        title_x = block_x + 40
        title_y = block_y + 40
        max_content_width = block_width - 80
        
        title_lines = self._wrap_text(title, self.fonts['title'], max_content_width)
        current_y = title_y
        
        for line in title_lines:
            draw.text((title_x, current_y), line, fill=self.colors['title_blue'], font=self.fonts['title'])
            line_bbox = self.fonts['title'].getbbox(line)
            line_height = line_bbox[3] - line_bbox[1]
            current_y += line_height + 8  # Line spacing
        
        # Draw description (gray text, smaller)
        desc_y = current_y + 30  # Space between title and description
        
        desc_lines = self._wrap_text(description, self.fonts['description'], max_content_width)
        current_y = desc_y
        
        for line in desc_lines:
            draw.text((title_x, current_y), line, fill=self.colors['description_gray'], font=self.fonts['description'])
            line_bbox = self.fonts['description'].getbbox(line)
            line_height = line_bbox[3] - line_bbox[1]
            current_y += line_height + 6  # Tighter line spacing for description
        
        # Draw three decorative circles half overlapping the white block
        self._draw_three_circles_half_overlap(draw, block_x, block_y, block_width, block_height)
        
        # Generate output filename if not provided
        if not output_filename:
            # Clean title for filename
            clean_title = re.sub(r'[^\w\s-]', '', title)
            clean_title = re.sub(r'[-\s]+', '_', clean_title)
            output_filename = f"{clean_title[:50]}.png"
        
        # Save the image
        output_path = os.path.join(self.output_folder, output_filename)
        background.save(output_path, 'PNG', quality=95)
        
        return output_path
    
    def generate_from_excel(self, excel_path: str):
        """Generate all posts from Excel file"""
        # Read Excel file
        try:
            df = pd.read_excel(excel_path)
        except Exception as e:
            raise Exception(f"Error reading Excel file: {e}")
        
        # Validate required columns
        required_columns = ['Title', 'Description']
        missing_columns = [col for col in required_columns if col not in df.columns]
        if missing_columns:
            raise Exception(f"Missing required columns: {missing_columns}")
        
        generated_files = []
        
        # Generate posts for each row
        for index, row in df.iterrows():
            title = str(row['Title'])
            description = str(row['Description'])
            raw_category = row.get('Category', '')
            if pd.isna(raw_category) or str(raw_category).strip() == "":
                category = ""  # Let generate_post auto-generate
            else:
                category = str(raw_category)
            
            try:
                output_path = self.generate_post(
                    title=title,
                    description=description,
                    category=category,
                    output_filename=f"post_{index + 1:03d}.png"
                )
                generated_files.append(output_path)
                print(f"Generated: {output_path}")
                
            except Exception as e:
                print(f"Error generating post {index + 1}: {e}")
        
        return generated_files

# Example usage and main execution
if __name__ == "__main__":
    # Configuration - Multiple background images
    import glob

    # Automatically load all background images from a folder
    BACKGROUND_FOLDER = r"D:\spawn\Haxnation\CodeBytes\storygenrator\assets\backgrounds"

    BACKGROUND_IMAGES = glob.glob(f"{BACKGROUND_FOLDER}/*.jpg") + glob.glob(f"{BACKGROUND_FOLDER}/*.png")

    if not BACKGROUND_IMAGES:
        raise FileNotFoundError(f"No background images found in {BACKGROUND_FOLDER}. Please add .jpg or .png files.")

    # Alternative: You can also use a single background like before
    # BACKGROUND_IMAGES = "background_1.jpg"  # Single background
    
    EXCEL_FILE = r"D:\spawn\Haxnation\CodeBytes\bleepingcrawler\bleeping_articles.xlsx"  # Replace with your Excel file path
    OUTPUT_FOLDER = "D:\spawn\Haxnation\CodeBytes\storygenrator\output\stories"
    
    try:
        # Initialize generator with multiple backgrounds
        generator = CyberPostGenerator(BACKGROUND_IMAGES, OUTPUT_FOLDER)
        
        # Generate all posts from Excel
        generated_files = generator.generate_from_excel(EXCEL_FILE)
        
        print(f"\n✅ Successfully generated {len(generated_files)} posts!")
        print(f"📁 Files saved in: {OUTPUT_FOLDER}")
        print(f"🎨 Used {len(generator.background_paths)} different backgrounds randomly")
        
        # Optional: Generate a single test post
        # test_post = generator.generate_post(
        #     title="Test: Critical Vulnerability Found in Popular Framework",
        #     description="Security researchers discovered a critical remote code execution vulnerability affecting millions of applications worldwide. Immediate patching recommended.",
        #     category="Critical Alert"
        # )
        # print(f"Test post generated: {test_post}")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        print("\n📋 Setup checklist:")
        print("1. Install required packages: pip install pandas pillow openpyxl")
        print("2. Place your background images in the same folder as this script")
        print("3. Update the BACKGROUND_IMAGES list with your actual filenames")
        print("4. Create Excel file with Title, Description, and Category columns")
        print("5. Update EXCEL_FILE path in the script")