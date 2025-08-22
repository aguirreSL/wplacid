from PIL import Image
import sys


def convert_to_pixelart(input_path, output_path, pixel_size=16, resize_factor=1.0):
    """
    Converts a JPG image to pixel art style and saves as JPEG.
    Optionally resizes the image before pixelation.
    Args:
        input_path (str): Path to input JPG image.
        output_path (str): Path to output JPEG image.
        pixel_size (int): Size of pixel blocks (higher = more pixelated).
        resize_factor (float): Resize factor (e.g. 0.5 = half size).
    """
    img = Image.open(input_path)
    # Resize image if needed
    if resize_factor != 1.0:
        new_size = (int(img.width * resize_factor), int(img.height * resize_factor))
        img = img.resize(new_size, Image.Resampling.LANCZOS)
    # Downscale for pixelation
    small = img.resize(
        (max(1, img.width // pixel_size), max(1, img.height // pixel_size)),
        resample=Image.Resampling.NEAREST
    )
    # Upscale back to resized size
    pixelart = small.resize(img.size, Image.Resampling.NEAREST)
    pixelart.save(output_path, format='JPEG')
    print(f"Pixel art saved to {output_path}")

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python pixelart_converter.py input.jpg output_pixelart.jpg [pixel_size] [resize_factor]")
        sys.exit(1)
    input_path = sys.argv[1]
    output_path = sys.argv[2]
    pixel_size = int(sys.argv[3]) if len(sys.argv) > 3 else 16
    resize_factor = float(sys.argv[4]) if len(sys.argv) > 4 else 1.0
    convert_to_pixelart(input_path, output_path, pixel_size, resize_factor)
