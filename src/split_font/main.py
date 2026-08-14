import os
import shutil
import re
from pathlib import Path
from typing import List
from ansi.color import fg
from ansi.colour.fx import reset
from image_slicer import ImageSlicer
from shared.utils import SvgImage

SOURCE_BMP_FILE = 'KROM.jpg'

current_path = Path(__file__).parent
src_path = current_path.parent
root_path = src_path.parent
resources_path = Path(root_path, 'resources')
source_bmp_path = Path(resources_path, SOURCE_BMP_FILE)

if not source_bmp_path.exists():
    raise FileNotFoundError(f'Unable to find \'{SOURCE_BMP_FILE}\'.')

output_path = Path(current_path, 'output')
temp_output_path = Path(output_path, 'temp')

GLYPH_WIDTH = 16
GLYPH_HEIGHT = 15

# ranges of rows to remove
ignored_rows: List[tuple[int, int]] = list([
    [14, 29],
    [33, 217]
])

# specific items to remove (row, col)
ignored_items: list[tuple[int, int]] = list([
    [0, 1],
    [0, 10],
    [0, 12],
    [0, 13],
    [0, 15],
    [1, 2],
    [1, 3],
    [1, 4],
    [1, 5],
    [1, 6],
    [1, 7],
    [1, 8],
    [1, 9],
    [13, 1],
    [13, 2],
    [13, 3],
    [13, 4],
    [13, 5],
    [13, 6],
    [13, 7],
    [13, 8],
    [13, 9],
    [13, 10],
    [13, 11],
    [13, 12],
    [13, 13],
    [13, 14],
    [13, 15],
    [32, 2],
    [32, 3],
    [32, 4],
    [32, 5],
    [32, 6],
    [32, 7],
    [32, 8],
    [32, 9],
    [32, 10],
    [32, 11],
    [32, 12],
    [32, 13],
    [32, 14],
    [32, 15],
    [32, 12],
    [32, 13],
    [32, 14],
    [32, 15],
    [218, 0],
])

# cols=16
# rows=240

def should_delete(row: int, col: int) -> bool:

    is_ignored_row = any(row >= start and row <= end for (start, end) in ignored_rows)
    if is_ignored_row:
        return True

    result = [row, col] in ignored_items
    return result

def main():

    # clean output directory
    shutil.rmtree(output_path, ignore_errors=True)

    temp_output_path.mkdir(parents=True, exist_ok=True)

    # create the image slicer
    slicer = ImageSlicer(str(source_bmp_path))

    print(f"Image dimensions: {slicer.width}x{slicer.height}")

    slicer.slice(
        output_dir=temp_output_path,
        tile_width=GLYPH_WIDTH,
        tile_height=GLYPH_HEIGHT,
        naming_format='ps2_{row}_{col}.png'
    )

    pattern = r'ps2_(?P<row>\d+)_(?P<col>\d+)'

    for img_path in temp_output_path.iterdir():
        file_name = img_path.stem
        match = re.search(pattern, file_name)

        if not match:
            continue

        row = int(match.group('row'))
        col = int(match.group('col'))

        to_delete = should_delete(row, col)

        if to_delete:
            print(f"Deleting '{fg.brightcyan}{file_name}{reset}'... ", end='')
            os.remove(img_path)
            print(f'{fg.brightgreen}OK{reset}')
            continue

        svg = SvgImage(img_path)

        svg_path = Path(output_path, f'ps2_{row:0>3}_{col:0>3}.svg')
        svg_content = svg.convert_to_svg()

        svg_path.write_text(svg_content, encoding='utf8', newline='\n')

if __name__ == "__main__":
    main()
