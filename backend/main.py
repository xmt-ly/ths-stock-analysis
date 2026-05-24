from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional, List
import uvicorn

# 引入日志模块
from logging_config import logger, log_dev_task

# 引入数据源模块
from data_source import get_market_stocks, get_sectors, get_stock_rankings, get_money_flow

# 引入AI服务模块
from ai_service import analyze_sector, analyze_stock, generate_market_report

app = FastAPI(title="同花顺股票热点分析API", version="1.0.0")

class StockQuery(BaseModel):
    stock_code: Optional[str] = None
    market: Optional[str] = None

class Stock(BaseModel):
    code: str
    name: str
    price: float
    change: float
    change_percent: float
    volume: int
    amount: float
    turnover: float
    high: float
    low: float
    open: float
    pre_close: float

class Sector(BaseModel):
    name: str
    change_percent: float
    volume: int
    amount: float
    up_count: int
    down_count: int
    leader: str
    leader_change: float

class AIAnalysisRequest(BaseModel):
    sector: Optional[str] = None
    stock_code: Optional[str] = None

@app.get("/")
async def root():
    return {"message": "同花顺股票热点分析API", "version": "1.0.0"}

@app.get("/api/sectors")
async def get_sectors_api():
    sectors = get_sectors()
    return {"code": 0, "data": sectors}

@app.get("/api/stocks")
async def get_stocks(market: Optional[str] = None, limit: int = 20):
    stocks = get_market_stocks(market or "sh", limit)
    return {"code": 0, "data": stocks}

@app.get("/api/stock/{code}")
async def get_stock_detail(code: str):
    stocks = {
        "688256": {"code": "688256", "name": "寒武纪", "price": 285.6, "change": 32.5, "change_percent": 12.85, "volume": 12500000, "amount": 3570000000, "turnover": 8.5, "high": 292.0, "low": 252.0, "open": 253.1, "pre_close": 253.1, "sector": "人工智能", "pe": 180.5, "market_cap": 120000000000, "description": "AI芯片龙头，受益于人工智能行业发展"},
        "688981": {"code": "688981", "name": "中芯国际", "price": 52.8, "change": 3.85, "change_percent": 7.86, "volume": 45000000, "amount": 2376000000, "turnover": 6.2, "high": 54.2, "low": 48.9, "open": 49.0, "pre_close": 48.95, "sector": "半导体", "pe": 45.2, "market_cap": 420000000000, "description": "国内芯片制造领军企业"},
    }
    if code in stocks:
        return {"code": 0, "data": stocks[code]}
    raise HTTPException(status_code=404, detail="股票不存在")

@app.get("/api/money-flow")
async def get_money_flow_api():
    data = get_money_flow()
    return {"code": 0, "data": data}

@app.post("/api/ai-analysis")
async def ai_analysis(request: AIAnalysisRequest):
    if request.sector:
        # 分析板块
        result = analyze_sector(request.sector)
        return result
    elif request.stock_code:
        # 分析股票
        result = analyze_stock(request.stock_code)
        return result
    return {"code": 0, "data": {"analysis": "请输入板块名称或股票代码进行分析"}}

@app.get("/api/market-report")
async def get_market_report():
    """获取市场综合报告"""
    sectors = get_sectors()
    stocks = get_stock_rankings("up", 5)
    return generate_market_report(sectors, stocks)

@app.get("/api/rankings")
async def get_rankings(type: str = "up", limit: int = 10):
    data = get_stock_rankings(type, limit)
    return {"code": 0, "data": data}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)