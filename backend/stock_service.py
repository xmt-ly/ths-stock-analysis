"""
股票服务模块
提供标准化的股票数据接口，包括数据缓存、格式化、错误处理等业务逻辑
"""
from typing import Optional, List, Dict, Any
from datetime import datetime, timedelta
import time

# 引入日志模块
from logging_config import logger, log_dev_task

# 内存缓存（简单实现，生产环境可使用Redis）
_cache = {}
_CACHE_EXPIRE = 60  # 缓存60秒

def get_cached_data(key: str, expire: int = _CACHE_EXPIRE) -> Optional[Any]:
    """获取缓存数据"""
    if key in _cache:
        data, timestamp = _cache[key]
        if time.time() - timestamp < expire:
            logger.debug(f"缓存命中: {key}")
            return data
        else:
            del _cache[key]
    return None

def set_cached_data(key: str, data: Any):
    """设置缓存数据"""
    _cache[key] = (data, time.time())
    logger.debug(f"数据缓存: {key}")

class StockService:
    """股票服务类"""

    def __init__(self):
        self.data_source = None
        # 延迟导入避免循环依赖
        try:
            from data_source import get_market_stocks, get_sectors, get_stock_rankings, get_money_flow
            self.get_market_stocks = get_market_stocks
            self.get_sectors = get_sectors
            self.get_stock_rankings = get_stock_rankings
            self.get_money_flow = get_money_flow
            logger.info("股票服务初始化成功")
        except ImportError as e:
            logger.warning(f"数据源模块未加载: {e}")

    def format_stock_data(self, stocks: List[Dict]) -> List[Dict]:
        """格式化股票数据"""
        formatted = []
        for stock in stocks:
            formatted_stock = {
                "code": stock.get("code", ""),
                "name": stock.get("name", ""),
                "price": round(float(stock.get("price", 0)), 2),
                "change": round(float(stock.get("change", 0)), 2),
                "change_percent": round(float(stock.get("change_percent", 0)), 2),
                "volume": self._format_volume(stock.get("volume", 0)),
                "amount": self._format_amount(stock.get("amount", 0)),
                "turnover": round(float(stock.get("turnover", 0)), 2),
                "high": round(float(stock.get("high", 0)), 2),
                "low": round(float(stock.get("low", 0)), 2),
                "open": round(float(stock.get("open", 0)), 2),
                "pre_close": round(float(stock.get("pre_close", 0)), 2),
            }
            # 涨跌幅颜色标识
            if formatted_stock["change_percent"] > 0:
                formatted_stock["change_type"] = "up"
            elif formatted_stock["change_percent"] < 0:
                formatted_stock["change_type"] = "down"
            else:
                formatted_stock["change_type"] = "flat"

            formatted.append(formatted_stock)
        return formatted

    def format_sector_data(self, sectors: List[Dict]) -> List[Dict]:
        """格式化板块数据"""
        formatted = []
        for sector in sectors:
            formatted_sector = {
                "name": sector.get("name", ""),
                "change_percent": round(float(sector.get("change_percent", 0)), 2),
                "volume": self._format_volume(sector.get("volume", 0)),
                "amount": self._format_amount(sector.get("amount", 0)),
                "up_count": sector.get("up_count", 0),
                "down_count": sector.get("down_count", 0),
                "leader": sector.get("leader", ""),
                "leader_change": round(float(sector.get("leader_change", 0)), 2),
            }
            # 涨跌标识
            if formatted_sector["change_percent"] > 0:
                formatted_sector["change_type"] = "up"
            elif formatted_sector["change_percent"] < 0:
                formatted_sector["change_type"] = "down"
            else:
                formatted_sector["change_type"] = "flat"

            formatted.append(formatted_sector)
        return formatted

    @staticmethod
    def _format_volume(volume: int) -> str:
        """格式化成交量"""
        if volume >= 100000000:
            return f"{volume/100000000:.2f}亿"
        elif volume >= 10000:
            return f"{volume/10000:.2f}万"
        return str(volume)

    @staticmethod
    def _format_amount(amount: float) -> str:
        """格式化成交额"""
        if amount >= 100000000:
            return f"{amount/100000000:.2f}亿"
        elif amount >= 10000:
            return f"{amount/10000:.2f}万"
        return f"{amount:.2f}"

# 创建全局服务实例
stock_service = StockService()

def get_hot_stocks(limit: int = 10) -> List[Dict]:
    """获取热门股票（涨幅前10）"""
    log_dev_task("stock_service业务层", "started", f"获取热门股票，limit={limit}")

    cache_key = f"hot_stocks_{limit}"
    cached = get_cached_data(cache_key)
    if cached:
        return cached

    try:
        data = stock_service.get_stock_rankings("up", limit)
        result = stock_service.format_stock_data(data)

        set_cached_data(cache_key, result)
        log_dev_task("stock_service业务层", "completed", f"成功获取{len(result)}只热门股票")
        return result
    except Exception as e:
        logger.error(f"获取热门股票失败: {e}")
        log_dev_task("stock_service业务层", "error", str(e))
        return []

def get_decline_stocks(limit: int = 10) -> List[Dict]:
    """获取跌幅股票"""
    log_dev_task("stock_service业务层", "started", f"获取跌幅股票，limit={limit}")

    cache_key = f"decline_stocks_{limit}"
    cached = get_cached_data(cache_key)
    if cached:
        return cached

    try:
        data = stock_service.get_stock_rankings("down", limit)
        result = stock_service.format_stock_data(data)

        set_cached_data(cache_key, result)
        log_dev_task("stock_service业务层", "completed", f"成功获取{len(result)}只跌幅股票")
        return result
    except Exception as e:
        logger.error(f"获取跌幅股票失败: {e}")
        log_dev_task("stock_service业务层", "error", str(e))
        return []

def get_sector_list() -> List[Dict]:
    """获取板块列表"""
    log_dev_task("stock_service业务层", "started", "获取板块列表")

    cache_key = "sector_list"
    cached = get_cached_data(cache_key)
    if cached:
        return cached

    try:
        data = stock_service.get_sectors()
        result = stock_service.format_sector_data(data)

        set_cached_data(cache_key, result)
        log_dev_task("stock_service业务层", "completed", f"成功获取{len(result)}个板块")
        return result
    except Exception as e:
        logger.error(f"获取板块列表失败: {e}")
        log_dev_task("stock_service业务层", "error", str(e))
        return []

def get_market_summary() -> Dict:
    """获取市场概况"""
    log_dev_task("stock_service业务层", "started", "获取市场概况")

    cache_key = "market_summary"
    cached = get_cached_data(cache_key)
    if cached:
        return cached

    try:
        sectors = stock_service.get_sectors()
        money_flow = stock_service.get_money_flow()

        # 计算市场总体情况
        up_count = sum(1 for s in sectors if s.get("change_percent", 0) > 0)
        down_count = sum(1 for s in sectors if s.get("change_percent", 0) < 0)

        result = {
            "total_sectors": len(sectors),
            "up_count": up_count,
            "down_count": down_count,
            "total_amount": sum(s.get("amount", 0) for s in sectors),
            "hot_sectors": [s.get("name") for s in sectors[:3] if s.get("change_percent", 0) > 0],
            "money_flow": money_flow,
            "update_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }

        set_cached_data(cache_key, result)
        log_dev_task("stock_service业务层", "completed", "市场概况获取成功")
        return result
    except Exception as e:
        logger.error(f"获取市场概况失败: {e}")
        log_dev_task("stock_service业务层", "error", str(e))
        return {}

def clear_cache():
    """清理所有缓存"""
    global _cache
    _cache.clear()
    logger.info("缓存已清理")
    return {"message": "缓存已清理"}