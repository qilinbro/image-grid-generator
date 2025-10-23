from PIL import Image
import os
from tqdm import tqdm
import logging
import sys
from datetime import datetime
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import ImageReader

# --- 1. 配置日志记录 ---
def setup_logging():
    """配置日志记录器"""
    log_filename = f'image_merge_{datetime.now().strftime("%Y%m%d_%H%M%S")}.log'
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s',
        handlers=[
            logging.StreamHandler(sys.stdout),
            logging.FileHandler(log_filename, encoding='utf-8')
        ]
    )
    return logging.getLogger(__name__)

# --- 2. 定义图片路径和输出设置 ---

# 包含你的九张照片的文件夹路径
image_folder = r'D:\code_repository\images'

# 配置参数
IMAGE_SPACING = 10  # 图片之间的间距（像素）
TARGET_SIZE = (800, 800)  # 每张图片的目标大小
OUTPUT_QUALITY = 95  # 输出图片的质量（1-100）
CROP_RATIO = 0.1  # 两边裁剪比例（0.1表示每边裁剪10%）

def validate_inputs(image_folder, target_size, quality):
    """验证输入参数"""
    if not os.path.exists(image_folder):
        raise ValueError(f"图片文件夹不存在: {image_folder}")
    
    if not isinstance(target_size, tuple) or len(target_size) != 2:
        raise ValueError("目标尺寸必须是一个包含两个整数的元组")
        
    if not 1 <= quality <= 100:
        raise ValueError("图片质量必须在1-100之间")

def crop_center(image, crop_ratio):
    """从图片两边裁剪指定比例"""
    try:
        width, height = image.size
        crop_x = int(width * crop_ratio)
        new_width = width - (2 * crop_x)
        return image.crop((crop_x, 0, crop_x + new_width, height))
    except Exception as e:
        logger.error(f"裁剪图片时出错: {str(e)}")
        raise

def resize_image(image, target_size):
    """调整图片大小，保持纵横比"""
    try:
        # 首先裁剪图片两边
        cropped_image = crop_center(image, CROP_RATIO)
        
        # 然后调整大小
        width, height = cropped_image.size
        ratio = min(target_size[0]/width, target_size[1]/height)
        new_size = (int(width * ratio), int(height * ratio))
        return cropped_image.resize(new_size, Image.Resampling.LANCZOS)
    except Exception as e:
        logger.error(f"调整图片大小时出错: {str(e)}")
        raise

def process_images(image_files, target_size, spacing):
    """处理并合并图片"""
    try:
        # 获取调整后的尺寸
        with Image.open(image_files[0]) as first_image:
            resized_image = resize_image(first_image, target_size)
            img_width, img_height = resized_image.size
            logger.info(f"调整后的单张图片尺寸: {img_width}x{img_height}")

        # 计算总画布大小（包含间距）
        total_width = img_width * 3 + spacing * 2
        total_height = img_height * 3 + spacing * 2
        logger.info(f"最终画布尺寸: {total_width}x{total_height}")

        # 创建画布
        new_image = Image.new('RGB', (total_width, total_height), 'white')

        # 处理每张图片
        for image_index, image_file in enumerate(tqdm(image_files, desc="处理图片")):
            row = image_index // 3
            col = image_index % 3
            
            try:
                with Image.open(image_file) as img:
                    img_resized = resize_image(img, target_size)
                    
                    x_offset = col * (img_width + spacing)
                    y_offset = row * (img_height + spacing)
                    
                    new_image.paste(img_resized, (x_offset, y_offset))
                    logger.debug(f"已处理: {os.path.basename(image_file)}")
            except Exception as e:
                logger.error(f"处理图片 {os.path.basename(image_file)} 时出错: {str(e)}")
                raise

        return new_image
    except Exception as e:
        logger.error("处理图片过程中出现错误")
        raise

def save_as_pdf(image, output_filename):
    """将图片保存为PDF文件"""
    try:
        # 获取图片尺寸
        img_width, img_height = image.size
        
        # 创建临时PNG文件
        temp_png = "temp_for_pdf.png"
        image.save(temp_png, "PNG", quality=OUTPUT_QUALITY)
        
        # 创建PDF文档
        pdf_filename = os.path.splitext(output_filename)[0] + '.pdf'
        c = canvas.Canvas(pdf_filename, pagesize=(img_width, img_height))
        
        # 将图片写入PDF
        c.drawImage(temp_png, 0, 0, img_width, img_height)
        c.save()
        
        # 删除临时文件
        os.remove(temp_png)
        
        logger.info(f"PDF文件已保存为: {pdf_filename}")
    except Exception as e:
        logger.error(f"保存PDF时出错: {str(e)}")
        if os.path.exists("temp_for_pdf.png"):
            os.remove("temp_for_pdf.png")
        raise

def main():
    global logger
    logger = setup_logging()
    
    try:
        logger.info("开始图片合并任务")
        logger.info(f"图片两边将被裁剪 {CROP_RATIO*100}%")
        
        # 验证输入参数
        validate_inputs(image_folder, TARGET_SIZE, OUTPUT_QUALITY)
        
        # 获取图片文件列表
        image_files = sorted([
            os.path.join(image_folder, f) 
            for f in os.listdir(image_folder) 
            if f.lower().endswith(('jpg', 'jpeg', 'png'))
        ])

        # 验证图片数量
        if len(image_files) != 9:
            raise ValueError(f"文件夹中需要正好九张图片，但找到了 {len(image_files)} 张")

        logger.info(f"找到 {len(image_files)} 张图片待处理")
        output_filename = 'merged_image1.png'

        # 处理并合并图片
        merged_image = process_images(image_files, TARGET_SIZE, IMAGE_SPACING)

        # 保存PNG结果
        merged_image.save(output_filename, quality=OUTPUT_QUALITY, optimize=True)
        logger.info(f"合并后的图片已成功保存为 '{output_filename}' (质量: {OUTPUT_QUALITY}%)")

        # 保存PDF结果
        save_as_pdf(merged_image, output_filename)
        
        # 显示结果
        merged_image.show()
        logger.info("任务完成")

    except Exception as e:
        logger.error(f"程序执行出错: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    main()