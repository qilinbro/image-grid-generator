# Image Grid Generator

一个用Python开发的图片网格生成器，可以将9张图片合并成一个3x3的网格布局。

## 功能特点

- 支持自动调整图片大小并保持比例
- 可配置图片间距
- 可调节输出图片质量
- 支持图片两边自动裁剪
- 完整的错误处理和日志记录
- 进度条显示处理进度
- 同时支持PNG和PDF输出格式

## 安装依赖

```bash
pip install -r requirements.txt
```

## 使用说明

1. 将9张需要处理的图片放入images文件夹中
2. 运行程序：
```bash
python images.py
```

## 配置参数

在`images.py`中可以调整以下参数：

- `IMAGE_SPACING`: 图片之间的间距（像素）
- `TARGET_SIZE`: 每张图片的目标大小
- `OUTPUT_QUALITY`: 输出图片的质量（1-100）
- `CROP_RATIO`: 两边裁剪比例（0.1表示每边裁剪10%）

## 输出文件

程序会生成两个文件：
- merged_image1.png - 合并后的图片文件
- merged_image1.pdf - 对应的PDF文件

## 日志记录

程序运行时会自动生成日志文件，记录处理过程中的所有操作和可能出现的错误。

## 依赖库

- Pillow
- tqdm
- reportlab

## 开源协议

MIT License