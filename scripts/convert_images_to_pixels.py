from pathlib import Path
import argparse

import numpy as np
from PIL import Image


def convert_images(src_dir: Path, out_dir: Path, write_csv: bool) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    image_paths = sorted(src_dir.glob("*.png"))
    if not image_paths:
        raise SystemExit(f"No PNG images found in {src_dir}")

    summary = ["filename,width,height,channels,dtype,npy_path,csv_path"]
    for image_path in image_paths:
        with Image.open(image_path) as image:
            pixels = np.array(image.convert("RGBA"), dtype=np.uint8)

        npy_path = out_dir / f"{image_path.stem}.npy"
        np.save(npy_path, pixels)

        csv_path = ""
        if write_csv:
            height, width, channels = pixels.shape
            flat = pixels.reshape(-1, channels)
            yx = np.indices((height, width)).reshape(2, -1).T
            csv_data = np.column_stack([yx[:, 0], yx[:, 1], flat])
            csv_file = out_dir / f"{image_path.stem}.csv"
            np.savetxt(
                csv_file,
                csv_data,
                fmt="%d",
                delimiter=",",
                header="y,x,r,g,b,a",
                comments="",
            )
            csv_path = str(csv_file)

        height, width, channels = pixels.shape
        summary.append(
            f"{image_path.name},{width},{height},{channels},{pixels.dtype},{npy_path},{csv_path}"
        )

    (out_dir / "summary.csv").write_text("\n".join(summary) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description="Convert plant images into RGBA pixel arrays.")
    parser.add_argument("--src", default="data/raw/plant_images", help="Source image directory")
    parser.add_argument("--out", default="data/processed/pixel_values", help="Output directory")
    parser.add_argument("--csv", action="store_true", help="Also write per-pixel CSV files")
    args = parser.parse_args()

    convert_images(Path(args.src), Path(args.out), args.csv)


if __name__ == "__main__":
    main()
