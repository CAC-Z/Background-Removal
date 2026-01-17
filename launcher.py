# 文件名: launcher.py
# === 这是程序的唯一入口点 ===
# 关键：这个文件不导入任何 PyQt5 或 PyTorch，确保子进程干净启动

import sys
import os
import multiprocessing

def main():
    """
    主函数：设置环境后再导入 Qt
    这样可以确保子进程不会在模块级别加载 Qt
    """
    # === 1. 设置 multiprocessing 的启动方式 ===
    multiprocessing.freeze_support()
    
    # Windows 默认就是 spawn，但显式设置更安全
    if sys.platform == 'win32':
        multiprocessing.set_start_method('spawn', force=True)
    
    # === 2. 设置环境变量（在任何库加载之前）===
    os.environ["KMP_DUPLICATE_LIB_OK"] = "TRUE"
    
    # === 3. 现在才导入 Qt 和主程序 ===
    # 因为我们在 if __name__ == '__main__' 里面调用 main()
    # 子进程 spawn 时会重新导入这个文件，但不会执行 main()
    # 所以子进程不会加载 Qt
    from main import run_app
    run_app()

if __name__ == '__main__':
    main()
