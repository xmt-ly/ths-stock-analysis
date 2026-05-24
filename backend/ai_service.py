"""
AI智能分析服务模块
结合AI大模型对股票/板块进行智能分析
"""
from typing import Optional, Dict, Any
from datetime import datetime
import os

# 加载环境变量
from dotenv import load_dotenv

# 引入日志模块
from logging_config import logger, log_dev_task

# 加载 .env 文件
load_dotenv()

# 简单的分析模板（当LLM不可用时使用）
ANALYSIS_TEMPLATES = {
    "sector": {
        "positive": "【{sector}】板块今日表现强势，主要受益于行业政策利好和资金持续流入。建议关注板块内龙头股和业绩预增的标的。风险提示：注意短期回调风险，建议逢低布局。",
        "negative": "【{sector}】板块今日表现较弱，主要受市场整体调整和行业周期影响。建议关注板块止跌信号后再考虑布局。风险提示：注意控制仓位，等待市场明朗。",
        "neutral": "【{sector}】板块今日整体平稳，涨跌幅有限。建议保持观望，关注板块后续催化剂。风险提示：市场风格切换可能导致波动加大。"
    },
    "stock": {
        "positive": "【{stock}】该股近期走势强劲，技术面呈现突破形态，MACD金叉，成交量放大。建议关注上方压力位表现，若能有效突破可考虑适度参与。风险提示：市场风格切换可能导致波动加大。",
        "negative": "【{stock}】该股近期走势较弱，MACD死叉，短线仍有调整压力。建议等待止跌信号后再考虑介入。风险提示：注意设置止损位，控制风险。",
        "neutral": "【{stock}】该股近期走势平稳，暂无明显方向。建议保持观望等待明确信号。风险提示：注意市场整体风险。"
    }
}

class AIService:
    """AI分析服务类"""

    def __init__(self):
        self.llm = None
        self.chain = None
        self._init_llm()

    def _init_llm(self):
        """初始化LLM（如果可用）"""
        try:
            # 尝试导入langchain
            from langchain_openai import ChatOpenAI
            from langchain.prompts import PromptTemplate

            # 检查是否有OPENAI API KEY
            import os
            api_key = os.environ.get("OPENAI_API_KEY")

            if api_key:
                self.llm = ChatOpenAI(
                    model="gpt-3.5-turbo",
                    temperature=0.7,
                    openai_api_key=api_key
                )
                logger.info("AI服务初始化成功 (OpenAI)")
            else:
                logger.info("未设置OPENAI_API_KEY，使用模板分析")
        except ImportError as e:
            logger.warning(f"LangChain未正确安装: {e}")
            logger.info("使用模板分析模式")
        except Exception as e:
            logger.warning(f"LLM初始化失败: {e}")
            logger.info("使用模板分析模式")

    def analyze_sector(self, sector_name: str, sector_data: Optional[Dict] = None) -> Dict[str, Any]:
        """分析板块

        Args:
            sector_name: 板块名称
            sector_data: 板块数据（可选）

        Returns:
            分析结果
        """
        log_dev_task("ai_service智能分析", "started", f"分析板块: {sector_name}")

        try:
            if self.llm and self.chain:
                # 使用LLM分析
                result = self._analyze_with_llm(sector_name, "sector", sector_data)
            else:
                # 使用模板分析
                result = self._analyze_with_template(sector_name, sector_data, "sector")

            log_dev_task("ai_service智能分析", "completed", f"板块分析完成: {sector_name}")
            return {
                "code": 0,
                "data": {
                    "sector": sector_name,
                    "analysis": result["analysis"],
                    "sentiment": result["sentiment"],
                    "risk_level": result["risk_level"],
                    "suggestion": result["suggestion"],
                    "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                }
            }
        except Exception as e:
            logger.error(f"板块分析失败: {e}")
            log_dev_task("ai_service智能分析", "error", str(e))
            return {
                "code": 1,
                "data": {},
                "error": str(e)
            }

    def analyze_stock(self, stock_code: str, stock_name: str = "", stock_data: Optional[Dict] = None) -> Dict[str, Any]:
        """分析股票

        Args:
            stock_code: 股票代码
            stock_name: 股票名称（可选）
            stock_data: 股票数据（可选）

        Returns:
            分析结果
        """
        log_dev_task("ai_service智能分析", "started", f"分析股票: {stock_code}")

        try:
            stock_name = stock_name or stock_code

            if self.llm and self.chain:
                # 使用LLM分析
                result = self._analyze_with_llm(stock_name, "stock", stock_data)
            else:
                # 使用模板分析
                result = self._analyze_with_template(stock_name, stock_data, "stock")

            log_dev_task("ai_service智能分析", "completed", f"股票分析完成: {stock_code}")
            return {
                "code": 0,
                "data": {
                    "stock_code": stock_code,
                    "stock_name": stock_name,
                    "analysis": result["analysis"],
                    "sentiment": result["sentiment"],
                    "risk_level": result["risk_level"],
                    "suggestion": result["suggestion"],
                    "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                }
            }
        except Exception as e:
            logger.error(f"股票分析失败: {e}")
            log_dev_task("ai_service智能分析", "error", str(e))
            return {
                "code": 1,
                "data": {},
                "error": str(e)
            }

    def _analyze_with_template(self, target: str, data: Optional[Dict], target_type: str) -> Dict[str, Any]:
        """使用模板进行分析"""
        # 根据数据判断情绪
        change_percent = 0
        if data:
            change_percent = data.get("change_percent", 0)

        if target_type == "sector":
            templates = ANALYSIS_TEMPLATES["sector"]
        else:
            templates = ANALYSIS_TEMPLATES["stock"]

        if change_percent > 2:
            sentiment = "positive"
            risk_level = "中等"
        elif change_percent < -2:
            sentiment = "negative"
            risk_level = "较高"
        else:
            sentiment = "neutral"
            risk_level = "中等"

        analysis = templates[sentiment].format(sector=target, stock=target)

        # 生成建议
        if sentiment == "positive":
            suggestion = "建议关注，可适度参与反弹行情"
        elif sentiment == "negative":
            suggestion = "建议观望，等待止跌信号"
        else:
            suggestion = "建议保持谨慎，关注后续走势"

        return {
            "analysis": analysis,
            "sentiment": sentiment,
            "risk_level": risk_level,
            "suggestion": suggestion
        }

    def _analyze_with_llm(self, target: str, target_type: str, data: Optional[Dict]) -> Dict[str, Any]:
        """使用LLM进行分析（需要配置API Key）"""
        # 构建提示词
        if target_type == "sector":
            prompt = f"""请分析{sector_name}板块的走势和投资机会。

            股票数据：{stock_data}

            请给出：
            1. 板块今日表现分析
            2. 资金流向分析
            3. 后市展望
            4. 投资建议
            5. 风险提示

            请用中文回答，简洁明了。"""
        else:
            prompt = f"""请分析{stock_name}（{stock_code}）股票的投资价值。

            股票数据：{stock_data}

            请给出：
            1. 股票今日走势分析
            2. 技术面分析
            3. 基本面要点
            4. 后市展望
            5. 投资建议
            6. 风险提示

            请用中文回答，简洁明了。"""

        # 调用LLM
        try:
            response = self.llm.invoke(prompt)
            analysis_text = response.content if hasattr(response, 'content') else str(response)

            return {
                "analysis": analysis_text,
                "sentiment": "neutral",
                "risk_level": "中等",
                "suggestion": "以上为AI分析建议，仅供参考"
            }
        except Exception as e:
            logger.warning(f"LLM调用失败: {e}，回退到模板分析")
            return self._analyze_with_template(target, data, target_type)

    def generate_market_report(self, sectors: list, stocks: list) -> Dict[str, Any]:
        """生成市场综合报告"""
        log_dev_task("ai_service智能分析", "started", "生成市场综合报告")

        try:
            # 简单的市场报告生成
            up_sectors = [s for s in sectors if s.get("change_percent", 0) > 0]
            down_sectors = [s for s in sectors if s.get("change_percent", 0) < 0]

            report = f"""## 今日市场综述

### 板块表现
- 上涨板块: {len(up_sectors)}个
- 下跌板块: {len(down_sectors)}个

### 热点板块
{', '.join([s.get('name', '') for s in sectors[:3]])}

### 重点关注
{', '.join([s.get('name', '') for s in stocks[:5]])}

### 投资建议
今日市场整体{'偏强' if len(up_sectors) > len(down_sectors) else '偏弱'}，建议关注热点板块和龙头股，注意控制仓位。

---
*本报告由AI智能分析生成，仅供参考*"""

            log_dev_task("ai_service智能分析", "completed", "市场报告生成完成")
            return {
                "code": 0,
                "data": {
                    "report": report,
                    "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                }
            }
        except Exception as e:
            logger.error(f"生成市场报告失败: {e}")
            return {
                "code": 1,
                "error": str(e)
            }

# 创建全局服务实例
ai_service = AIService()

def analyze_sector(sector_name: str, sector_data: Optional[Dict] = None) -> Dict:
    """分析板块（快捷函数）"""
    return ai_service.analyze_sector(sector_name, sector_data)

def analyze_stock(stock_code: str, stock_name: str = "", stock_data: Optional[Dict] = None) -> Dict:
    """分析股票（快捷函数）"""
    return ai_service.analyze_stock(stock_code, stock_name, stock_data)

def generate_market_report(sectors: list, stocks: list) -> Dict:
    """生成市场报告（快捷函数）"""
    return ai_service.generate_market_report(sectors, stocks)