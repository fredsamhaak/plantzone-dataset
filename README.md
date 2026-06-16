# PlantZone Plant Dataset

PlantZone 的植物筛选数据集。最终使用入口在 `data/final/`，包含植物属性表、展示用 PNG 图片，以及对应的 RGBA 像素矩阵。

## Final Deliverables

- `data/final/plant_attributes.csv`: 最终植物属性表，当前包含 20 种植物。
- `data/final/plant_images/png/`: 前端展示用 PNG 植物图片。
- `data/final/plant_images/pixel/`: 与 PNG 一一对应的 NumPy `.npy` 像素矩阵。

`plant_attributes.csv` 中的 `image_source_type` 用于区分图片来源：

- `original_main_view`: 原始图片已符合主视图要求。
- `generated_near_front_view`: 原始图片偏俯视，已补成偏主视图商品图。
- `generated_new_catalog_image`: 后续新增的植物商品图。

## CSV 字段

核心字段如下：

- `plant_id`: 植物编号。
- `plant_name_cn`: 中文植物名。
- `height_cm`: 植物高度，单位 cm。
- `width_cm`: 植物宽度，单位 cm。
- `image_png_path`: PNG 图片路径。
- `image_pixel_path`: `.npy` 像素矩阵路径。
- `recommended_lighting`: 推荐采光条件。
- `lighting_direct_sun`: 是否适合直射骄阳光。
- `lighting_bright_indirect`: 是否适合明亮散射光。
- `lighting_dark_corner`: 是否适合室内暗角。
- `pet_safe`: 是否适合家有宠物。
- `child_safe`: 是否适合家有儿童。
- `light_reason`: 采光标注原因。
- `safety_reason`: 家庭安全标注原因。
- `evidence_source`: 安全或属性判断参考来源。

## 筛选逻辑

根据用户选择的家庭环境条件，从 `plant_attributes.csv` 中筛选植物。

推荐顺序：

1. 先按采光条件筛选。
2. 再按宠物/儿童安全筛选。
3. 最后按空间尺寸筛选。

采光字段映射：

- 用户选择 `直射骄阳光`：筛选 `lighting_direct_sun == true`
- 用户选择 `明亮散射光`：筛选 `lighting_bright_indirect == true`
- 用户选择 `室内暗角`：筛选 `lighting_dark_corner == true`

家庭安全字段映射：

- 用户选择 `家有宠物`：筛选 `pet_safe == true`
- 用户选择 `家有儿童`：筛选 `child_safe == true`

空间尺寸字段映射：

- 用户设置最大高度：筛选 `height_cm <= max_height`
- 用户设置最大宽度：筛选 `width_cm <= max_width`

## Python 示例

```python
import pandas as pd

plants = pd.read_csv("data/final/plant_attributes.csv")

lighting = "明亮散射光"
has_pet = True
has_child = False
max_height = 60
max_width = 50

result = plants.copy()

if lighting == "直射骄阳光":
    result = result[result["lighting_direct_sun"] == True]
elif lighting == "明亮散射光":
    result = result[result["lighting_bright_indirect"] == True]
elif lighting == "室内暗角":
    result = result[result["lighting_dark_corner"] == True]

if has_pet:
    result = result[result["pet_safe"] == True]

if has_child:
    result = result[result["child_safe"] == True]

result = result[
    (result["height_cm"] <= max_height) &
    (result["width_cm"] <= max_width)
]

print(result[[
    "plant_id",
    "plant_name_cn",
    "height_cm",
    "width_cm",
    "image_png_path",
    "recommended_lighting",
]])
```

## 图片使用

前端展示植物卡片时，直接读取 `image_png_path`。

例如每个植物卡片可以展示：

- 植物图片：`image_png_path`
- 植物名称：`plant_name_cn`
- 高宽：`height_cm` / `width_cm`
- 推荐采光：`recommended_lighting`
- 安全标签：`pet_safe` / `child_safe`

## Pixel / NPY 使用

`.npy` 文件用于图像分析或模型输入。每个 `.npy` 文件都是 RGBA 像素矩阵。

```python
import numpy as np
import pandas as pd

plants = pd.read_csv("data/final/plant_attributes.csv")

row = plants.iloc[0]
pixels = np.load(row["image_pixel_path"])

print(row["plant_name_cn"])
print(pixels.shape)  # height_px, width_px, 4
```

最后一维的 4 个通道分别是：

```text
R, G, B, A
```

## Directory Layout

- `data/final/`: 最终交付数据，推荐业务使用。
- `data/raw/plant_images/`: 原始植物图片留档。
- `data/processed/plant_attribute_labels.csv`: 中间属性标注表。
- `data/processed/plant_image_view_audit.csv`: 图片视角审计表。
- `data/processed/main_view_images/`: 原始图片中通过主视图标准的图片。
- `scripts/convert_images_to_pixels.py`: 重新生成像素矩阵的工具脚本。

## Regenerate Pixel Arrays

如需从 PNG 重新生成 `.npy`：

```bash
python3 scripts/convert_images_to_pixels.py \
  --src data/final/plant_images/png \
  --out data/final/plant_images/pixel
```

如果还需要每个像素的 CSV：

```bash
python3 scripts/convert_images_to_pixels.py \
  --src data/final/plant_images/png \
  --out data/final/plant_images/pixel \
  --csv
```

## Notes

- 日常开发优先使用 `data/final/`。
- `data/raw/` 和 `data/processed/` 主要用于追溯来源和中间判断。
- 家庭安全筛选采用保守逻辑：宠物或儿童场景下，只推荐明确标注为安全的植物。
