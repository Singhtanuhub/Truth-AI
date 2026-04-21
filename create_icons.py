# create_icons.py
"""
Generate browser extension icons using Python
Run: python create_icons.py
"""

from PIL import Image, ImageDraw, ImageFont
import os

def create_icon(size, filename):
    """Create a simple icon for the extension"""
    
    # Create image with gradient background
    img = Image.new('RGB', (size, size))
    draw = ImageDraw.Draw(img)
    
    # Create gradient effect
    for i in range(size):
        color = int(102 + (i * 50 / size))  # 102 to 152
        draw.rectangle([(0, i), (size, i+1)], fill=(color, 102, 255))
    
    # Draw outer circle
    circle_padding = size // 8
    draw.ellipse(
        [(circle_padding, circle_padding), 
         (size - circle_padding, size - circle_padding)],
        outline='white',
        width=max(2, size // 16)
    )
    
    # Draw magnifying glass handle
    handle_start_x = size - circle_padding - 5
    handle_start_y = size - circle_padding - 5
    handle_end_x = handle_start_x + size // 6
    handle_end_y = handle_start_y + size // 6
    draw.line(
        [(handle_start_x, handle_start_y), (handle_end_x, handle_end_y)],
        fill='white',
        width=max(2, size // 16)
    )
    
    # Draw exclamation mark or text
    try:
        # Try to use a font
        font_size = size // 2
        font = ImageFont.truetype("arial.ttf", font_size)
    except:
        font = ImageFont.load_default()
    
    draw.text(
        (size // 2.5, size // 3),
        '!',
        fill='white',
        font=font
    )
    
    # Save image
    img.save(filename)
    print(f"✅ Created: {filename}")

def create_icons():
    """Create all required icons"""
    
    # Create icons directory if it doesn't exist
    icons_dir = "browser_extension/icons"
    os.makedirs(icons_dir, exist_ok=True)
    
    # Create icons in different sizes
    sizes = [16, 48, 128]
    
    for size in sizes:
        filename = f"{icons_dir}/icon{size}.png"
        create_icon(size, filename)
    
    print("\n✅ All icons created successfully!")
    print(f"📍 Location: {icons_dir}")
    print("\nNow you can load the extension in Chrome:")
    print("1. Go to chrome://extensions/")
    print("2. Enable Developer mode")
    print("3. Click 'Load unpacked'")
    print("4. Select the 'browser_extension' folder")

if __name__ == "__main__":
    create_icons()