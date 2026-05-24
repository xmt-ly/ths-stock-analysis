"""
日志配置模块
用于统一管理的项目日志系统
"""
import logging
import os
from datetime import datetime

# 确保日志目录存在
LOG_DIR = os.path.join(os.path.dirname(__file__), "logs")
os.makedirs(LOG_DIR, exist_ok=True)

# 开发日志文件路径
DEV_LOG_FILE = os.path.join(LOG_DIR, "development.log")

# 配置日志格式
LOG_FORMAT = "%(asctime)s | %(levelname)-8s | %(message)s"
DATE_FORMAT = "%Y-%m-%d %H:%M:%S"

def setup_logger(name: str = "stock_analysis") -> logging.Logger:
    """配置并返回日志记录器"""
    logger = logging.getLogger(name)
    logger.setLevel(logging.DEBUG)

    # 避免重复添加handler
    if logger.handlers:
        return logger

    # 控制台Handler
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    console_format = logging.Formatter(LOG_FORMAT, DATE_FORMAT)
    console_handler.setFormatter(console_format)

    # 文件Handler - 记录所有日志到文件
    file_handler = logging.FileHandler(DEV_LOG_FILE, encoding="utf-8")
    file_handler.setLevel(logging.DEBUG)
    file_format = logging.Formatter(LOG_FORMAT, DATE_FORMAT)
    file_handler.setFormatter(file_format)

    logger.addHandler(console_handler)
    logger.addHandler(file_handler)

    return logger

# 创建全局日志记录器
logger = setup_logger()

def log_dev_task(task_name: str, status: str, message: str = ""):
    """记录开发任务日志
    Args:
        task_name: 任务名称
        status: 任务状态 (started/completed/error)
        message: 附加消息
    """
    status_emoji = {
        "started": "▶️ 开始",
        "completed": "✅ 完成",
        "error": "❌ 错误"
    }
    emoji = status_emoji.get(status, "")
    log_msg = f"[任务: {task_name}] {emoji} {message}"
    logger.info(log_msg)

# 项目初始化时记录启动日志
logger.info("=" * 60)
logger.info("项目启动 - 同花顺股票分析系统")
logger.info(f"日志文件: {DEV_LOG_FILE}")
logger.info("=" * 60)