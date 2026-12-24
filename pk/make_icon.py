from PIL import Image, ImageDraw

img = Image.new("RGBA", (128, 128), (0, 0, 0, 0))
d = ImageDraw.Draw(img)
d.rounded_rectangle([4, 4, 124, 124], radius=24, fill=(46, 125, 50, 255))
d.rectangle([52, 24, 76, 104], fill="white")
d.rectangle([24, 52, 104, 76], fill="white")
img.save("icon.png")
img.save("icon.ico", sizes=[(16,16),(32,32),(48,48),(64,64),(128,128)])