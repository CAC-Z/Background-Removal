# 文件名: backend.py
import os
import multiprocessing
import warnings

# 屏蔽 timm 和其他库的警告
warnings.filterwarnings("ignore")

def run_ai_service(input_queue, output_queue, model_dir):
    """
    这是 AI 进程的入口。
    所有的重型库（Torch, CV2）都只在这里导入。
    """
    try:
        # === 1. 核心修复：环境变量设置 ===
        os.environ["KMP_DUPLICATE_LIB_OK"] = "TRUE"
        
        output_queue.put(("log", "正在加载 AI 内核..."))
        
        # === 2. 延迟导入：防止污染主进程 ===
        import torch
        import numpy as np
        import cv2
        from PIL import Image
        from torchvision import transforms as T
        from transformers import AutoModelForImageSegmentation
        import gc

        device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        
        # === 3. 加载模型 ===
        model_path = os.path.join(model_dir, 'BiRefNet')
        # 如果找不到本地模型，提示错误
        if not os.path.exists(model_path):
            output_queue.put(("error", f"缺失模型文件: {model_path}"))
            return

        model = AutoModelForImageSegmentation.from_pretrained(model_path, trust_remote_code=True)
        model.to(device)
        model.eval()

        transform = T.Compose([
            T.Resize((1024, 1024)),
            T.ToTensor(),
            T.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225])
        ])

        output_queue.put(("status", "ready"))

        # === 4. 任务循环 ===
        while True:
            task = input_queue.get()
            if task is None: break # 退出信号
            
            msg_type, data = task
            
            if msg_type == "process":
                file_list, mode, output_folder = data
                total = len(file_list)
                
                for i, img_path in enumerate(file_list):
                    try:
                        base_name = os.path.basename(img_path)
                        name_no_ext = os.path.splitext(base_name)[0]
                        output_queue.put(("log", f"处理中: {base_name}"))
                        
                        out_removed = None
                        out_outline = None
                        
                        # --- 去背景 ---
                        if mode in ['remove', 'both']:
                            save_name = f"{name_no_ext}_removed.png"
                            c = 1
                            while os.path.exists(os.path.join(output_folder, save_name)):
                                save_name = f"{name_no_ext}_removed_{c}.png"
                                c += 1
                            out_removed = os.path.join(output_folder, save_name)
                            
                            img = Image.open(img_path).convert("RGBA")
                            orig_size = img.size
                            img_rgb = img.convert("RGB")
                            input_tensor = transform(img_rgb).unsqueeze(0).to(device)
                            
                            with torch.no_grad():
                                preds = model(input_tensor)[0].sigmoid().cpu()
                            
                            mask = T.ToPILImage()(preds[0].squeeze()).resize(orig_size, Image.Resampling.BILINEAR)
                            img.putalpha(mask)
                            img.save(out_removed, "PNG")

                        # --- 提取轮廓 ---
                        if mode in ['black', 'both']:
                            src_path = out_removed if (mode == 'both' and out_removed) else img_path
                            save_name = f"{name_no_ext}_outline.png"
                            c = 1
                            while os.path.exists(os.path.join(output_folder, save_name)):
                                save_name = f"{name_no_ext}_outline_{c}.png"
                                c += 1
                            out_outline = os.path.join(output_folder, save_name)

                            img_pil = Image.open(src_path).convert('RGBA')
                            img_np = np.array(img_pil)
                            alpha = img_np[:, :, 3]
                            _, binary = cv2.threshold(alpha, 10, 255, cv2.THRESH_BINARY)
                            contours, _ = cv2.findContours(binary, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
                            h, w = alpha.shape
                            outline_img = np.zeros((h, w, 4), dtype=np.uint8)
                            cv2.drawContours(outline_img, contours, -1, (0, 0, 0, 255), 1)
                            Image.fromarray(outline_img).save(out_outline, "PNG")

                        # 发送单张预览
                        if total == 1:
                            output_queue.put(("preview", (out_removed, out_outline)))

                        # 发送进度
                        output_queue.put(("progress", (i + 1, total)))
                        
                        # 内存清理
                        if i % 5 == 0:
                            gc.collect()
                            if torch.cuda.is_available(): torch.cuda.empty_cache()

                    except Exception as e:
                        output_queue.put(("error_log", f"处理出错: {str(e)}"))

                output_queue.put(("finished", None))

    except Exception as e:
        output_queue.put(("fatal_error", str(e)))