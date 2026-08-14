import itertools
from dataclasses import dataclass, field
from pathlib import Path
from PIL import Image

THRESHOLD: int = 25

@dataclass
class SvgImage:

    image: Image = field(init=False)
    file_path: str | Path = field(init=False)
    width: int
    height: int
    background_color: str = field(init=False)
    fill_color: str = field(init=False)

    def __init__(self, image_file_path: str | Path, background_color: str = 'white', fill_color: str = 'black'):
        self.file_path = image_file_path
        self.background_color = background_color
        self.fill_color = fill_color

        img = Image.open(self.file_path)

        self.image = img
        self.width, self.height = img.size

    def convert_to_svg(self, width: int = 1000, height: int = 1000) -> str:
        # convert to RGBA
        rgba_img = self.image.convert('RGBA')
        # get image as an array of tuples
        pixels = rgba_img.get_flattened_data()
        # take raw pixel arraw and chunk based on the image width
        rows = list(itertools.batched(pixels, self.width))

        # output svg root element
        content = f'<svg viewBox="0 0 {self.width} {self.height}" width="{width}" height="{height}" xmlns="http://www.w3.org/2000/svg">\n'
        # current row of pixels
        y = 0

        for row in rows:
            # current index (col) into the row
            x = 0
            for pixel in row:
                r, g, b, _ = pixel
                is_colored = r > THRESHOLD or g > THRESHOLD or b > THRESHOLD
                # none of the pixel RGB values are above the THRESHOLD
                if not is_colored:
                    continue
                # create the rect element and add it to the collection
                content += f'  <rect x="{x}" y="{y}" width="1" height="1" fill="{self.fill_color}" />\n'
                x = x + 1
            y = y + 1
        content += "</svg>\n"
        return content


#bg_color = f'style="background-color: {background_color};"'