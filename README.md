# AI Matting Studio (背景去除工具)

一款完全本地运行的 AI 自动抠图工具。基于 BiRefNet 模型，无需联网即可实现发丝级精度的背景去除与轮廓提取，支持批量处理，保护图片隐私。

![App Screenshot](assets/screenshot.jpg)

## 主要功能

- **高质量抠图**：利用 BiRefNet 模型实现发丝级精度的背景去除。
- **轮廓提取**：支持生成纯黑背景的白色轮廓图，适用于设计辅助。
- **批量处理**：支持对文件夹内的图片进行批量自动处理。
- **现代化 UI**：暗色科技风界面，支持拖拽上传、实时对比预览（原图/处理后）。
- **隐私安全**：完全本地运行，无需联网，保护图片隐私。

## ⚠️ 重要：模型下载说明

由于 AI 模型文件体积巨大（约数百 MB），本项目**不直接包含模型文件**。您需要手动下载并将其放置在正确的位置才能运行程序。

### 1. 下载 BiRefNet 模型

本项目默认使用 **BiRefNet** 模型。请前往 Hugging Face 下载：

*   **下载地址**: [https://huggingface.co/ZhengPeng7/BiRefNet](https://huggingface.co/ZhengPeng7/BiRefNet)
*   **需要下载的文件**: 
    *   `model.safetensors`
    *   `config.json`
    *   `birefnet.py` (包含模型定义的代码文件)
    *   `preprocessor_config.json` (如果有)
    *   其他相关的 `.py` 或 `.json` 配置文件

### 2. 放置位置

请在项目根目录下创建一个名为 `BiRefNet` 的文件夹，并将下载的所有文件放入其中。

**最终的目录结构必须如下所示：**

```text
Project_Root/
│
├── BiRefNet/                  <---新建此文件夹
│   ├── config.json            <--- 放入下载的文件
│   ├── model.safetensors      <--- 放入下载的文件
│   ├── birefnet.py            <--- 放入下载的文件
│   └── ...
│
├── assets/                    
├── main.py
├── backend.py
├── launcher.py
└── ...
```

> **注意**：程序启动时会检测 `BiRefNet` 文件夹及模型文件，如果缺失会报错。

## 安装与运行

### 1. 环境准备

建议使用 Conda 创建独立的虚拟环境 (Python 3.10+)：

```bash
conda create -n aimatting python=3.10
conda activate aimatting
```

### 2. 安装依赖

```bash
pip install -r requirements.txt
```

### 3. 启动程序

**请务必通过 `launcher.py` 启动程序，不要直接运行 `main.py`**，以确保多进程环境下的兼容性。

```bash
python launcher.py
```

## 使用指南

1.  **单图模式**：点击“上传图片”或直接拖拽图片到右侧预览区。
2.  **选择功能**：在左侧选择“仅去除背景”、“仅提取轮廓”或“两者都做”。
3.  **开始处理**：收到“AI 引擎已就绪”提示后，点击“开始处理”。
4.  **批量模式**：打开左侧“批量模式”开关，选择输入和输出文件夹即可自动运行。

## 开源协议

本项目采用 [MIT License](LICENSE) 开源。
