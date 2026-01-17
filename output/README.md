# market-risk

## requirements.txt

```text
# 核心依赖（必须安装的）
Flask==2.3.3
flask-cors==4.0.0
requests==2.31.0
streamlit==1.28.1
pandas==2.1.3
plotly==5.18.0
numpy>=1.24.3  # pandas的依赖
# 爬虫相关
beautifulsoup4==4.12.2
lxml>=4.9.3  # 更好的HTML解析器
# 数据处理
python-dotenv>=1.0.0  # 环境变量管理
loguru>=0.7.2  # 更好的日志记录
# 情感分析（真实BERT模型）
jieba>=0.42.1  # 中文分词（如果有中文文本处理）
transformers==4.36.2 # Hugging Face Transformers库，用于加载BERT模型
torch==2.1.1
torchvision==0.16.1
torchaudio==2.1.1
accelerate==0.25.0# PyTorch，BERT模型的深度学习框架
sentencepiece>=0.1.99  # 用于BERT的分词器
# 大模型（模拟即可）
# openai==0.28.1  # 暂时注释掉，不需要真实API
# 开发工具
tqdm>=4.66.1  # 进度条显示
# 系统工具
psutil>=5.9.5  # 系统监控
```

## src/api/app.py

```python
"""
市场舆情风险挖掘系统 - API服务层
提供RESTful接口，协调各模块工作
"""
import os
# 设置HF镜像源 - 必须在导入transformers之前设置！
os.environ["HF_ENDPOINT"] = "https://hf-mirror.com"
import json
import time
from datetime import datetime, timedelta
from flask import Flask, request, jsonify, Response
from flask_cors import CORS
import logging
import sys
# 添加项目根目录到路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
# 导入各模块
from crawler.eastmoney_crawler import EastMoneyUltimateCrawler
# app.py 修改导入部分
try:
    print("🚀 正在初始化BERT情感分析器...")
    print(f"📡 使用镜像源: {os.environ.get('HF_ENDPOINT', '默认')}")
    # 导入使用镜像源的分析器
    from sentiment.bert_sentiment import sentiment_analyzer
    print(f"✅ BERT分析器初始化成功！")
    print(f"   模式: {sentiment_analyzer.status.get('mode', 'unknown')}")
    print(f"   模型: {sentiment_analyzer.status.get('model_name', 'N/A')}")
except ImportError as e:
    print(f"⚠️ 无法导入BERT分析器: {e}")
    print("⚠️ 将使用模拟版本")
    # 模拟版本
    class BertSentimentAnalyzer:
        def __init__(self, use_simple_mode=True):
            self.status = {"mode": "mock", "model_name": "mock"}
            self.use_simple_mode = use_simple_mode
        def analyze(self, text):
            import random
            return {
                "success": True,
                "sentiment_score": random.uniform(-0.8, 0.8),
                "sentiment_label": random.choice(["风险", "正面", "中性"]),
                "confidence": random.uniform(0.6, 0.9),
                "method": "mock",
                "model_mode": "mock"
            }
    sentiment_analyzer = BertSentimentAnalyzer()
    # 创建模拟的BertSentimentAnalyzer
    class BertSentimentAnalyzer:
        def __init__(self, use_simple_mode=True):
            self.status = "mock"
            self.use_simple_mode = use_simple_mode
        def analyze(self, text):
            import random
            return {
                "success": True,
                "sentiment_score": random.uniform(-0.8, 0.8),
                "sentiment_label": random.choice(["风险", "正面", "中性"]),
                "confidence": random.uniform(0.6, 0.9)
            }
try:
    from llm.brief_generator import BriefGenerator
except ImportError:
    print("⚠️ 无法导入BriefGenerator，使用模拟版本")
    # 创建模拟的BriefGenerator
    class BriefGenerator:
        def __init__(self, use_mock=True):
            self.status = "mock"
            self.use_mock = use_mock
        def generate_risk_briefing(self, stock_code, stock_name, risk_articles):
            current_time = datetime.now().strftime("%Y年%m月%d日 %H:%M")
            return f"""《市场风险应对简报》
股票信息：
- 股票代码：{stock_code}
- 股票名称：{stock_name}
- 生成时间：{current_time}
基于监测到的风险舆情，生成以下风险简报：
【主要风险点】
1. 市场情绪转弱
2. 投资者担忧情绪上升
3. 股价波动加剧
【应对建议】
1. 建议投资者控制仓位
2. 关注公司基本面变化
3. 设置合理止损位
【免责声明】
本简报仅供参考，不构成投资建议。"""
# 配置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)
# 初始化Flask应用
app = Flask(__name__)
CORS(app)  # 允许跨域请求
# 初始化各模块
crawler = EastMoneyUltimateCrawler(use_cache=True)
brief_generator = BriefGenerator()
class RiskAnalysisSystem:
    """风险分析系统核心类"""
    def __init__(self):
        # 调整风险阈值（中文文本需要不同阈值）
        self.risk_threshold = -0.4  # 中文判断更严格
        self.positive_threshold = 0.4  # 正面也需要更强信号
        self.confidence_threshold = 0.7  # 保持较高的置信度要求
    def analyze_stock_news(self, stock_code, pages=2, use_real=True):
        """分析股票舆情"""
        try:
            logger.info(f"开始分析股票 {stock_code}，爬取{pages}页")
            # 1. 爬取新闻数据
            logger.info(f"爬取股票 {stock_code} 的新闻数据...")
            articles = crawler.crawl_multiple_pages(
                stock_code=stock_code,
                pages=pages,
                use_real=use_real,
                delay=1
            )
            if not articles:
                return {
                    "success": False,
                    "message": "未获取到新闻数据",
                    "data": None
                }
            # 2. 情感分析（使用BERT增强分析）
            logger.info(f"对 {len(articles)} 篇文章进行情感分析...")
            analyzed_articles = []
            risk_articles = []
            for article in articles:
                try:
                    # 使用BERT进行更精确的情感分析
                    bert_result = sentiment_analyzer.analyze(article['title'])
                    # 结合关键词分析和BERT分析
                    if bert_result['success']:
                        # 如果BERT分析成功，使用其结果（带权重）
                        bert_score = bert_result['sentiment_score']
                        keyword_score = article.get('sentiment_score', 0)
                        # 加权平均（BERT权重更高）
                        final_score = bert_score * 0.7 + keyword_score * 0.3
                        final_label = bert_result['sentiment_label']
                        confidence = bert_result['confidence'] * 0.7 + article.get('confidence', 0.6) * 0.3
                    else:
                        # 如果BERT分析失败，使用关键词分析结果
                        final_score = article.get('sentiment_score', 0)
                        final_label = article.get('sentiment_label', '中性')
                        confidence = article.get('confidence', 0.6)
                    # 更新文章信息
                    article['enhanced_sentiment_score'] = round(final_score, 3)
                    article['enhanced_sentiment_label'] = final_label
                    article['enhanced_confidence'] = round(confidence, 3)
                    article['bert_analysis'] = bert_result
                    analyzed_articles.append(article)
                    # 判断是否为风险文章（使用阈值条件）
                    if (final_score <= self.risk_threshold and
                        confidence >= self.confidence_threshold and
                        bert_result.get('sentiment_label') == '风险'):  # 要求BERT也判断为风险
                        risk_articles.append(article)
                except Exception as e:
                    logger.error(f"分析文章失败: {e}")
                    continue
            # 3. 生成风险简报
            risk_report = None
            if risk_articles:
                logger.info(f"生成风险简报，共 {len(risk_articles)} 篇风险文章")
                risk_report = self.generate_risk_report(stock_code, risk_articles)
            # 4. 统计信息 - 传递真正的风险文章数量
            stats = self.calculate_statistics(analyzed_articles, actual_risk_count=len(risk_articles))
            # 5. 准备返回数据 - 确保数据一致性
            actual_risk_count = len(risk_articles)  # 使用实际数量
            result = {
                "success": True,
                "stock_code": stock_code,
                "stock_name": analyzed_articles[0]['stock_name'] if analyzed_articles else "未知",
                "timestamp": datetime.now().isoformat(),
                "pages": pages,  # 添加爬取页数信息
                "use_real": use_real,  # 添加是否使用真实数据信息
                "statistics": stats,
                "total_articles": len(analyzed_articles),
                "risk_articles_count": actual_risk_count,  # 使用实际数量
                "all_articles": analyzed_articles[:50],
                "risk_articles": risk_articles,  # 返回所有风险文章
                "risk_report": risk_report
            }
            # 验证数据一致性
            if result['risk_articles_count'] != len(result['risk_articles']):
                logger.warning(f"风险文章数量不一致，进行修正")
                result['risk_articles_count'] = len(result['risk_articles'])
            logger.info(f"分析完成: {stock_code}, 风险文章: {result['risk_articles_count']}")
            return result
        except Exception as e:
            logger.error(f"分析过程中出错: {e}")
            return {
                "success": False,
                "message": f"分析失败: {str(e)}",
                "data": None
            }
    def generate_risk_report(self, stock_code, risk_articles):
        try:
            # 直接传递文章字典，而不是构建字符串
            articles_for_briefing = risk_articles[:5]  # 最多5篇
        # 生成简报 - 直接传递文章字典
            stock_name = risk_articles[0]['stock_name'] if risk_articles else "该股票"
            report = brief_generator.generate_risk_briefing(
                stock_code=stock_code,
                stock_name=stock_name,
                risk_articles=articles_for_briefing  # 传递字典列表，而不是字符串
            )
            return {
                "generated_time": datetime.now().isoformat(),
                "content": report,
                "source_articles_count": len(risk_articles)
            }
        except Exception as e:
            logger.error(f"生成风险报告失败: {e}")
            return {
                "generated_time": datetime.now().isoformat(),
                "content": f"自动生成风险报告失败，请人工分析。错误: {str(e)}",
                "source_articles_count": len(risk_articles)
            }
    def calculate_statistics(self, articles, actual_risk_count=None):
        """计算统计信息
        Args:
            articles: 所有文章列表
            actual_risk_count: 真正的风险文章数量（经过阈值筛选的）
        """
        if not articles:
            return {}
        # 统计正面和中性文章
        positive_count = 0
        neutral_count = 0
        for article in articles:
            label = article.get('enhanced_sentiment_label', article.get('sentiment_label', '中性'))
            if label == '正面':
                positive_count += 1
            elif label == '中性':
                neutral_count += 1
        # 使用传递的实际风险文章数量
        final_risk_count = actual_risk_count if actual_risk_count is not None else 0
        stats = {
            "total_count": len(articles),
            "risk_count": final_risk_count,  # 使用真正的风险文章数量
            "positive_count": positive_count,
            "neutral_count": neutral_count,
            "avg_sentiment_score": 0,
            "avg_confidence": 0,
            "top_risk_keywords": [],
            "time_distribution": {}
        }
        # 计算平均分数和置信度
        for article in articles:
            stats['avg_sentiment_score'] += article.get('enhanced_sentiment_score', article.get('sentiment_score', 0))
            stats['avg_confidence'] += article.get('enhanced_confidence', article.get('confidence', 0))
        if articles:
            stats['avg_sentiment_score'] = round(stats['avg_sentiment_score'] / len(articles), 3)
            stats['avg_confidence'] = round(stats['avg_confidence'] / len(articles), 3)
        # 关键词统计
        risk_keywords = {}
        for article in articles:
            # 只统计情感标签为风险的文章
            label = article.get('enhanced_sentiment_label', article.get('sentiment_label', '中性'))
            if label == '风险':
                title = article['title'].lower()
                for keyword in crawler.risk_keywords:
                    if keyword in title:
                        risk_keywords[keyword] = risk_keywords.get(keyword, 0) + 1
        # 取前10个风险关键词
        top_keywords = sorted(risk_keywords.items(), key=lambda x: x[1], reverse=True)[:10]
        stats['top_risk_keywords'] = [{"keyword": k, "count": v} for k, v in top_keywords]
        # 时间分布（按小时）
        for article in articles:
            try:
                publish_time = article['publish_time']
                if 'T' in publish_time:
                    hour = int(publish_time.split('T')[1].split(':')[0])
                    stats['time_distribution'][hour] = stats['time_distribution'].get(hour, 0) + 1
            except:
                pass
        return stats
# 初始化风险分析系统
analysis_system = RiskAnalysisSystem()
@app.route('/')
def index():
    """API首页"""
    return jsonify({
        "name": "市场舆情风险挖掘系统 API",
        "version": "2.0.0",  # 更新版本号
        "description": "自动分析股票新闻舆情，识别风险信号，生成风险简报",
        "endpoints": {
            "/api/health": "健康检查",
            "/api/stocks": "获取股票列表",
            "/api/analyze": "分析股票舆情",
            "/api/briefing": "生成风险简报",
            "/api/statistics": "获取统计数据"
        },
        "stock_count": len(crawler.get_available_stocks())  # 添加股票数量信息
    })
@app.route('/api/health', methods=['GET'])
def health_check():
    """健康检查接口"""
    return jsonify({
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "services": {
            "crawler": "available",
            "sentiment_analyzer": sentiment_analyzer.status,
            "brief_generator": brief_generator.status
        },
        "stocks_supported": len(crawler.get_available_stocks())  # 添加支持的股票数量
    })
@app.route('/api/stocks', methods=['GET'])
def get_stocks():
    """获取股票列表 - 支持搜索和分类"""
    try:
        # 获取所有股票
        stocks = crawler.get_available_stocks()
        stock_list = []
        for code in stocks:
            info = crawler.stock_info.get(code, {})
            stock_list.append({
                "code": code,
                "name": info.get("name", ""),
                "industry": info.get("industry", ""),
                "full_name": info.get("full_name", "")
            })
        # 支持按行业分类
        industries = {}
        for stock in stock_list:
            industry = stock['industry']
            if industry not in industries:
                industries[industry] = []
            industries[industry].append(stock)
        # 支持搜索参数
        search = request.args.get('search', '').strip()
        industry_filter = request.args.get('industry', '').strip()
        if search:
            # 搜索过滤
            filtered_stocks = []
            for stock in stock_list:
                if (search in stock['code'] or
                    search.lower() in stock['name'].lower() or
                    search.lower() in stock['industry'].lower()):
                    filtered_stocks.append(stock)
            stock_list = filtered_stocks
        if industry_filter:
            # 行业过滤
            filtered_stocks = []
            for stock in stock_list:
                if stock['industry'] == industry_filter:
                    filtered_stocks.append(stock)
            stock_list = filtered_stocks
        return jsonify({
            "success": True,
            "count": len(stock_list),
            "total_stocks": len(stocks),  # 总股票数
            "stocks": stock_list,
            "industries": list(industries.keys())  # 返回所有行业分类
        })
    except Exception as e:
        logger.error(f"获取股票列表失败: {e}")
        return jsonify({
            "success": False,
            "message": f"获取股票列表失败: {str(e)}"
        }), 500
@app.route('/api/analyze', methods=['POST'])
def analyze_stock():
    """分析股票舆情"""
    try:
        data = request.json
        stock_code = data.get('stock_code', '600519')
        pages = data.get('pages', 2)
        use_real = data.get('use_real', True)
        refresh_cache = data.get('refresh_cache', False)  # 新增刷新参数
        logger.info(f"收到分析请求: {stock_code}, pages={pages}, use_real={use_real}, refresh={refresh_cache}")
        # 如果要求刷新，清理缓存
        if refresh_cache and hasattr(crawler, 'cache'):
            # 清理该股票的缓存
            keys_to_delete = [k for k in crawler.cache.keys() if k.startswith(stock_code)]
            for key in keys_to_delete:
                del crawler.cache[key]
            logger.info(f"已清理 {len(keys_to_delete)} 条缓存记录")
        # 分析股票舆情
        result = analysis_system.analyze_stock_news(stock_code, pages, use_real)
        # 添加缓存信息
        if hasattr(crawler, 'cache'):
            result['cache_info'] = {
                'cache_size': len(crawler.cache),
                'cache_refreshed': refresh_cache
            }
        return jsonify(result)
    except Exception as e:
        logger.error(f"分析请求失败: {e}")
        return jsonify({
            "success": False,
            "message": f"分析失败: {str(e)}"
        }), 500
@app.route('/api/briefing', methods=['POST'])
def generate_briefing():
    """生成风险简报"""
    try:
        data = request.json
        articles = data.get('articles', [])
        stock_code = data.get('stock_code', '')
        stock_name = data.get('stock_name', '')
        if not articles:
            return jsonify({
                "success": False,
                "message": "未提供文章数据"
            }), 400
        # 生成简报
        articles_text = []
        for i, article in enumerate(articles[:5]):
            articles_text.append(f"""
            文章{i+1}:
            标题: {article.get('title', '')}
            情感: {article.get('sentiment_label', '未知')}
            分数: {article.get('sentiment_score', 0)}
            """)
        report = brief_generator.generate_risk_briefing(
            stock_code=stock_code,
            stock_name=stock_name,
            risk_articles=articles_text
        )
        return jsonify({
            "success": True,
            "briefing": {
                "generated_time": datetime.now().isoformat(),
                "content": report,
                "source_count": len(articles)
            }
        })
    except Exception as e:
        return jsonify({
            "success": False,
            "message": f"生成简报失败: {str(e)}"
        }), 500
@app.route('/api/statistics', methods=['GET'])
def get_statistics():
    """获取统计数据"""
    try:
        # 获取最近的分析统计（这里简化处理，实际应该从数据库获取）
        return jsonify({
            "success": True,
            "statistics": {
                "total_analyses": 0,
                "total_risk_articles": 0,
                "most_analyzed_stock": "N/A",
                "avg_processing_time": "0s",
                "stocks_supported": len(crawler.get_available_stocks())
            }
        })
    except Exception as e:
        return jsonify({
            "success": False,
            "message": f"获取统计数据失败: {str(e)}"
        }), 500
@app.route('/api/crawl', methods=['POST'])
def crawl_articles():
    """爬取文章数据"""
    try:
        data = request.json
        stock_code = data.get('stock_code', '600519')
        pages = data.get('pages', 1)
        use_real = data.get('use_real', True)
        articles = crawler.crawl_multiple_pages(
            stock_code=stock_code,
            pages=pages,
            use_real=use_real,
            delay=1
        )
        return jsonify({
            "success": True,
            "stock_code": stock_code,
            "total_articles": len(articles),
            "articles": articles[:100]  # 限制返回数量
        })
    except Exception as e:
        return jsonify({
            "success": False,
            "message": f"爬取失败: {str(e)}"
        }), 500
@app.route('/api/test', methods=['GET'])
def test():
    """测试接口"""
    return jsonify({
        "success": True,
        "message": "API服务正常运行",
        "timestamp": datetime.now().isoformat(),
        "version": "2.0.0",
        "stocks_supported": len(crawler.get_available_stocks())
    })
if __name__ == '__main__':
    # 启动API服务
    logger.info("启动市场舆情风险挖掘系统API服务...")
    logger.info(f"BERT分析器状态: {sentiment_analyzer.status}")
    logger.info(f"简报生成器状态: {brief_generator.status}")
    # 显示股票信息
    stocks = crawler.get_available_stocks()
    logger.info(f"✅ 支持股票数量: {len(stocks)} 只")
    # 按行业统计
    industry_count = {}
    for code in stocks:
        info = crawler.stock_info.get(code, {})
        industry = info.get('industry', '未知')
        industry_count[industry] = industry_count.get(industry, 0) + 1
    logger.info("📊 股票行业分布:")
    for industry, count in industry_count.items():
        logger.info(f"   {industry}: {count} 只")
    logger.info("API服务运行在 http://localhost:5000")
    app.run(
        host='0.0.0.0',
        port=5000,
        debug=True,
        threaded=True
    )
```

## src/crawler/eastmoney_crawler.py

```python
import requests
import re
import time
import random
import json
from datetime import datetime, timedelta
from bs4 import BeautifulSoup
import logging
# 配置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)
class EastMoneyUltimateCrawler:
    """东方财富网爬虫 - 支持多股票爬取"""
    def __init__(self, use_cache=True):
        self.base_url = "https://guba.eastmoney.com"
        self.session = requests.Session()
        self.use_cache = use_cache
        self.cache = {}
        # User-Agent列表
        self.user_agents = [
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36',
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:120.0) Gecko/20100101 Firefox/120.0'
        ]
        # 扩展股票信息（支持更多股票）
        self.stock_info = {
            # 白酒消费
            "600519": {"name": "贵州茅台", "industry": "白酒", "full_name": "贵州茅台酒股份有限公司"},
            "000858": {"name": "五粮液", "industry": "白酒", "full_name": "宜宾五粮液股份有限公司"},
            "600809": {"name": "山西汾酒", "industry": "白酒", "full_name": "山西杏花村汾酒厂股份有限公司"},
            "002304": {"name": "洋河股份", "industry": "白酒", "full_name": "江苏洋河酒厂股份有限公司"},
            "000568": {"name": "泸州老窖", "industry": "白酒", "full_name": "泸州老窖股份有限公司"},
            # 新能源
            "300750": {"name": "宁德时代", "industry": "新能源", "full_name": "宁德时代新能源科技股份有限公司"},
            "002594": {"name": "比亚迪", "industry": "新能源车", "full_name": "比亚迪股份有限公司"},
            "002812": {"name": "恩捷股份", "industry": "锂电池", "full_name": "云南恩捷新材料股份有限公司"},
            "300274": {"name": "阳光电源", "industry": "光伏", "full_name": "阳光电源股份有限公司"},
            "601012": {"name": "隆基绿能", "industry": "光伏", "full_name": "隆基绿能科技股份有限公司"},
            # 金融
            "000001": {"name": "平安银行", "industry": "银行", "full_name": "平安银行股份有限公司"},
            "600036": {"name": "招商银行", "industry": "银行", "full_name": "招商银行股份有限公司"},
            "601318": {"name": "中国平安", "industry": "保险", "full_name": "中国平安保险(集团)股份有限公司"},
            "600030": {"name": "中信证券", "industry": "证券", "full_name": "中信证券股份有限公司"},
            "300059": {"name": "东方财富", "industry": "金融科技", "full_name": "东方财富信息股份有限公司"},
            # 科技
            "002415": {"name": "海康威视", "industry": "安防", "full_name": "杭州海康威视数字技术股份有限公司"},
            "002230": {"name": "科大讯飞", "industry": "人工智能", "full_name": "科大讯飞股份有限公司"},
            "000977": {"name": "浪潮信息", "industry": "服务器", "full_name": "浪潮电子信息产业股份有限公司"},
            "603019": {"name": "中科曙光", "industry": "计算机", "full_name": "中科曙光信息产业股份有限公司"},
            "002371": {"name": "北方华创", "industry": "半导体", "full_name": "北方华创科技集团股份有限公司"},
            # 医药
            "600276": {"name": "恒瑞医药", "industry": "医药", "full_name": "江苏恒瑞医药股份有限公司"},
            "000538": {"name": "云南白药", "industry": "医药", "full_name": "云南白药集团股份有限公司"},
            "600436": {"name": "片仔癀", "industry": "医药", "full_name": "漳州片仔癀药业股份有限公司"},
            "300347": {"name": "泰格医药", "industry": "CRO", "full_name": "杭州泰格医药科技股份有限公司"},
            "300759": {"name": "康龙化成", "industry": "CRO", "full_name": "康龙化成(北京)新药技术股份有限公司"},
            # 家电消费
            "000333": {"name": "美的集团", "industry": "家电", "full_name": "美的集团股份有限公司"},
            "000651": {"name": "格力电器", "industry": "家电", "full_name": "珠海格力电器股份有限公司"},
            "603288": {"name": "海天味业", "industry": "食品", "full_name": "佛山市海天调味食品股份有限公司"},
            "600887": {"name": "伊利股份", "industry": "乳制品", "full_name": "内蒙古伊利实业集团股份有限公司"},
            "000895": {"name": "双汇发展", "industry": "食品", "full_name": "河南双汇投资发展股份有限公司"},
            # 其他行业龙头
            "000002": {"name": "万科A", "industry": "房地产", "full_name": "万科企业股份有限公司"},
            "600048": {"name": "保利发展", "industry": "房地产", "full_name": "保利发展控股集团股份有限公司"},
            "601857": {"name": "中国石油", "industry": "石油", "full_name": "中国石油天然气股份有限公司"},
            "601088": {"name": "中国神华", "industry": "煤炭", "full_name": "中国神华能源股份有限公司"},
            "601628": {"name": "中国人寿", "industry": "保险", "full_name": "中国人寿保险股份有限公司"},
            # 创业版
            "300001": {"name": "特锐德", "industry": "充电桩", "full_name": "青岛特锐德电气股份有限公司"},
            "300002": {"name": "神州泰岳", "industry": "软件", "full_name": "北京神州泰岳软件股份有限公司"},
            "300003": {"name": "乐普医疗", "industry": "医疗设备", "full_name": "乐普(北京)医疗器械股份有限公司"},
            "300015": {"name": "爱尔眼科", "industry": "医疗服务", "full_name": "爱尔眼科医院集团股份有限公司"},
            "300124": {"name": "汇川技术", "industry": "工业自动化", "full_name": "深圳市汇川技术股份有限公司"},
        }
        # 风险关键词
        self.risk_keywords = [
            "下跌", "暴跌", "亏损", "下滑", "下降", "预警", "风险", "违规",
            "调查", "诉讼", "处罚", "警告", "退市", "ST", "*ST", "问询",
            "监管", "爆雷", "债务", "违约", "破产", "重组", "裁员", "危机",
            "利空", "跌停", "破发", "破净", "减持", "质押", "冻结", "查封",
            "降价", "松动", "洗牌", "困境", "降价潮", "压力", "回调", "垃圾",
            "割肉", "被套", "跌停板", "一泻千里", "崩盘", "腰斩", "凉凉",
            "完蛋", "危险", "套牢", "割韭菜", "暴雷", "踩雷", "黑天鹅"
        ]
        # 正面关键词
        self.positive_keywords = [
            "上涨", "大涨", "增长", "盈利", "利好", "突破", "创新", "新高",
            "合作", "签约", "中标", "扩产", "增产", "获奖", "表彰", "优秀",
            "领先", "升级", "转型", "复苏", "反弹", "回暖", "改善", "提升",
            "优化", "机会", "涨停", "翻倍", "增持", "回购", "分红", "送转",
            "业绩", "预增", "政策", "支持", "突破", "领先", "优秀", "升级",
            "牛市", "机会", "利好", "大涨", "上涨", "买点", "起来", "涨停",
            "上板", "发财", "空间", "利好", "机会", "突破", "领先", "优秀"
        ]
    def get_headers(self):
        """获取随机请求头"""
        return {
            'User-Agent': random.choice(self.user_agents),
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
            'Accept-Encoding': 'gzip, deflate, br',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
            'Referer': self.base_url
        }
    def fetch_real_articles(self, stock_code, page=1, max_articles=None):
        """获取真实文章 - 支持任何股票代码"""
        logger.info(f"🔄 爬取股票 {stock_code} 第{page}页数据")
        url = f"{self.base_url}/list,{stock_code},f_{page}.html"
        try:
            headers = self.get_headers()
            response = self.session.get(url, headers=headers, timeout=15)
            if response.status_code != 200:
                logger.warning(f"❌ 状态码: {response.status_code}")
                return []
            # 解析页面
            soup = BeautifulSoup(response.text, 'html.parser')
            articles = []
            # 查找文章列表
            table = soup.find('table', class_='default_list')
            if not table:
                logger.warning("❌ 未找到文章列表")
                return []
            # 解析所有文章行
            rows = table.find_all('tr', class_='listitem')
            # 如果没有指定最大数量，获取所有
            if max_articles is None:
                max_articles = len(rows)
            for row in rows[:max_articles]:
                try:
                    article = self._parse_article_row(row, stock_code)
                    if article:
                        articles.append(article)
                except Exception as e:
                    logger.warning(f"解析文章失败: {e}")
                    continue
            logger.info(f"✅ 解析到 {len(articles)} 篇真实文章")
            return articles
        except Exception as e:
            logger.error(f"❌ 爬取失败: {e}")
            return []
    def _parse_article_row(self, row, stock_code):
        """解析文章行"""
        try:
            cells = row.find_all('td')
            if len(cells) < 5:
                return None
            # 阅读量
            read_elem = cells[0].find('div', class_='read')
            read_count = int(read_elem.get_text(strip=True)) if read_elem and read_elem.get_text(strip=True).isdigit() else 0
            # 评论数
            reply_elem = cells[1].find('div', class_='reply')
            reply_count = int(reply_elem.get_text(strip=True)) if reply_elem and reply_elem.get_text(strip=True).isdigit() else 0
            # 标题
            title_elem = cells[2].find('div', class_='title').find('a')
            if not title_elem:
                return None
            title = title_elem.get_text(strip=True)
            href = title_elem.get('href', '')
            # 处理URL
            if href:
                if href.startswith('//'):
                    href = 'https:' + href
                elif href.startswith('/'):
                    href = self.base_url + href
            # 作者
            author_elem = cells[3].find('div', class_='author').find('a')
            author = author_elem.get_text(strip=True) if author_elem else "匿名"
            # 时间
            time_elem = cells[4].find('div', class_='update')
            time_str = time_elem.get_text(strip=True) if time_elem else ""
            # 获取股票名称
            stock_name = self.stock_info.get(stock_code, {}).get('name', f"股票{stock_code}")
            stock_industry = self.stock_info.get(stock_code, {}).get('industry', '未知')
            # 构建文章对象
            article = {
                'title': title,
                'content': title,  # 用标题作为内容（实际项目可获取详情）
                'publish_time': self._parse_time_string(time_str),
                'source': '东方财富',
                'stock_code': stock_code,
                'stock_name': stock_name,
                'stock_industry': stock_industry,
                'url': href,
                'read_count': read_count,
                'reply_count': reply_count,
                'author': author,
                'data_source': 'real'
            }
            # 添加情感分析
            self._add_sentiment_analysis(article)
            return article
        except Exception as e:
            logger.warning(f"解析文章行失败: {e}")
            return None
    def _parse_time_string(self, time_str):
        """解析时间字符串"""
        if not time_str:
            return datetime.now().isoformat()
        time_str = time_str.strip()
        now = datetime.now()
        try:
            # 格式: 01-15 10:24
            if re.match(r'\d{2}-\d{2}\s+\d{2}:\d{2}', time_str):
                time_str_full = f"{now.year}-{time_str}"
                return datetime.strptime(time_str_full, '%Y-%m-%d %H:%M').isoformat()
            # 格式: 今天 14:30
            elif '今天' in time_str:
                time_match = re.search(r'(\d{2}:\d{2})', time_str)
                if time_match:
                    date_str = now.strftime('%Y-%m-%d')
                    return datetime.strptime(f"{date_str} {time_match.group(1)}", '%Y-%m-%d %H:%M').isoformat()
            # 格式: X分钟前
            elif '分钟前' in time_str:
                minutes_match = re.search(r'(\d+)', time_str)
                if minutes_match:
                    minutes = int(minutes_match.group(1))
                    result_time = now - timedelta(minutes=minutes)
                    return result_time.isoformat()
        except Exception as e:
            logger.warning(f"时间解析失败 '{time_str}': {e}")
        return now.isoformat()
    def _add_sentiment_analysis(self, article):
        """添加情感分析"""
        text = article['title'].lower()
        # 统计关键词
        risk_count = sum(1 for word in self.risk_keywords if word in text)
        positive_count = sum(1 for word in self.positive_keywords if word in text)
        # 计算情感分数
        total_keywords = risk_count + positive_count
        if total_keywords > 0:
            base_sentiment = (positive_count - risk_count) / total_keywords
        else:
            base_sentiment = 0.0
        # 添加随机波动
        sentiment = base_sentiment + random.uniform(-0.1, 0.1)
        sentiment = max(-1.0, min(1.0, sentiment))
        # 确定标签
        if sentiment < -0.2:
            label = '风险'
        elif sentiment > 0.2:
            label = '正面'
        else:
            label = '中性'
        # 计算置信度
        if total_keywords > 0:
            confidence = 0.7 + (total_keywords * 0.05)
        else:
            confidence = 0.6
        confidence = min(confidence, 0.95)
        article['sentiment_score'] = round(sentiment, 3)
        article['sentiment_label'] = label
        article['confidence'] = round(confidence, 3)
        article['risk_keyword_count'] = risk_count
        article['positive_keyword_count'] = positive_count
    def crawl_stock_news(self, stock_code="600519", page=1, use_real=True, max_articles=20):
        """
        获取股票新闻 - 主接口
        Args:
            stock_code: 股票代码
            page: 页码
            use_real: 是否使用真实数据
            max_articles: 最大文章数
        Returns:
            文章列表
        """
        cache_key = f"{stock_code}_p{page}"
        # 检查缓存
        if self.use_cache and cache_key in self.cache:
            logger.info(f"📦 使用缓存数据: {cache_key}")
            return self.cache[cache_key]
        if use_real:
            articles = self.fetch_real_articles(stock_code, page, max_articles)
            if not articles:
                logger.warning("⚠️ 真实数据获取失败，使用模拟数据")
                articles = self.generate_mock_data(stock_code, max_articles)
        else:
            articles = self.generate_mock_data(stock_code, max_articles)
        # 缓存结果
        if articles:
            self.cache[cache_key] = articles
        return articles
    def crawl_multiple_pages(self, stock_code="600519", pages=2, use_real=True, delay=2):
        """爬取多页数据"""
        all_articles = []
        for page in range(1, pages + 1):
            print(f"\n📖 正在爬取第 {page}/{pages} 页...")
            articles = self.crawl_stock_news(stock_code, page, use_real, max_articles=40)
            all_articles.extend(articles)
            # 页间延迟
            if page < pages:
                print(f"⏳ 等待 {delay} 秒...")
                time.sleep(delay)
        # 去重
        unique_articles = []
        seen_titles = set()
        for article in all_articles:
            title = article['title']
            if title and title not in seen_titles:
                seen_titles.add(title)
                unique_articles.append(article)
        print(f"\n🎉 爬取完成！总共获取 {len(unique_articles)} 篇不重复文章")
        # 显示统计
        self._show_detailed_statistics(unique_articles)
        return unique_articles
    def crawl_multiple_stocks(self, stock_codes=None, pages=1, use_real=True, delay=1):
        """批量爬取多只股票"""
        if stock_codes is None:
            stock_codes = ["600519", "000858", "300750", "000001"]
        all_articles = []
        for i, stock_code in enumerate(stock_codes):
            print(f"\n{'='*60}")
            print(f"📈 正在爬取第 {i+1}/{len(stock_codes)} 只股票: {stock_code}")
            stock_name = self.stock_info.get(stock_code, {}).get('name', f"股票{stock_code}")
            print(f"股票名称: {stock_name}")
            articles = self.crawl_multiple_pages(
                stock_code=stock_code,
                pages=pages,
                use_real=use_real,
                delay=delay
            )
            all_articles.extend(articles)
            # 股票间延迟
            if i < len(stock_codes) - 1:
                print(f"⏳ 等待 {delay*2} 秒后爬取下一只股票...")
                time.sleep(delay * 2)
        print(f"\n{'='*60}")
        print(f"🎉 批量爬取完成！总共获取 {len(all_articles)} 篇文章")
        print(f"{'='*60}")
        return all_articles
    def _show_detailed_statistics(self, articles):
        """显示详细统计信息"""
        if not articles:
            print("📊 无文章数据")
            return
        total_count = len(articles)
        # 按股票分组
        stocks_data = {}
        for article in articles:
            code = article['stock_code']
            if code not in stocks_data:
                stocks_data[code] = []
            stocks_data[code].append(article)
        print(f"\n{'='*60}")
        print("📊 详细统计信息")
        print(f"{'='*60}")
        print(f"📈 文章总数: {total_count}")
        print(f"📊 涉及股票数: {len(stocks_data)}")
        # 按股票显示
        for code, stock_articles in stocks_data.items():
            stock_name = self.stock_info.get(code, {}).get('name', code)
            print(f"\n📊 {stock_name}({code}): {len(stock_articles)} 篇")
            # 情感分布
            risk_count = sum(1 for a in stock_articles if a.get('sentiment_label') == '风险')
            positive_count = sum(1 for a in stock_articles if a.get('sentiment_label') == '正面')
            neutral_count = sum(1 for a in stock_articles if a.get('sentiment_label') == '中性')
            print(f"   ⚠️  风险文章: {risk_count} 篇 ({risk_count/len(stock_articles)*100:.1f}%)")
            print(f"   ✅ 正面文章: {positive_count} 篇 ({positive_count/len(stock_articles)*100:.1f}%)")
            print(f"   ⚪ 中性文章: {neutral_count} 篇 ({neutral_count/len(stock_articles)*100:.1f}%)")
        # 总体情感分布
        risk_count = sum(1 for a in articles if a.get('sentiment_label') == '风险')
        positive_count = sum(1 for a in articles if a.get('sentiment_label') == '正面')
        neutral_count = sum(1 for a in articles if a.get('sentiment_label') == '中性')
        print(f"\n🎭 总体情感分析:")
        print(f"   ⚠️  风险文章: {risk_count} 篇 ({risk_count/total_count*100:.1f}%)")
        print(f"   ✅ 正面文章: {positive_count} 篇 ({positive_count/total_count*100:.1f}%)")
        print(f"   ⚪ 中性文章: {neutral_count} 篇 ({neutral_count/total_count*100:.1f}%)")
        # 平均置信度
        if articles:
            avg_confidence = sum(a.get('confidence', 0) for a in articles) / len(articles)
            avg_sentiment = sum(a.get('sentiment_score', 0) for a in articles) / len(articles)
            print(f"\n📊 平均指标:")
            print(f"   平均情感分数: {avg_sentiment:.3f}")
            print(f"   平均置信度: {avg_confidence:.1%}")
        print(f"{'='*60}")
    def generate_mock_data(self, stock_code, count=15):
        """生成模拟数据"""
        logger.info(f"🎭 生成模拟数据: {stock_code}")
        articles = []
        stock_name = self.stock_info.get(stock_code, {}).get('name', f"股票{stock_code}")
        stock_industry = self.stock_info.get(stock_code, {}).get('industry', '未知')
        for i in range(count):
            # 随机决定情感
            rand_val = random.random()
            if rand_val < 0.35:  # 35%风险
                risk_word = random.choice(self.risk_keywords)
                title = f"{stock_name}{risk_word}，投资者需谨慎"
                sentiment = -random.uniform(0.3, 0.8)
                label = '风险'
            elif rand_val < 0.65:  # 30%正面
                positive_word = random.choice(self.positive_keywords)
                title = f"{stock_name}{positive_word}，获市场关注"
                sentiment = random.uniform(0.3, 0.8)
                label = '正面'
            else:  # 35%中性
                title = f"{stock_name}市场表现平稳，投资者观望"
                sentiment = random.uniform(-0.2, 0.2)
                label = '中性'
            article = {
                'title': title,
                'content': f"这是关于{stock_name}的新闻报道。{title}分析师建议投资者密切关注市场动态。",
                'publish_time': (datetime.now() - timedelta(
                    days=random.randint(0, 7),
                    hours=random.randint(0, 23)
                )).isoformat(),
                'source': '模拟数据',
                'stock_code': stock_code,
                'stock_name': stock_name,
                'stock_industry': stock_industry,
                'url': f"{self.base_url}/mock_{stock_code}_{i}.html",
                'read_count': random.randint(1000, 50000),
                'reply_count': random.randint(50, 5000),
                'author': random.choice(['财经记者', '投资分析师', '市场研究员', '证券日报']),
                'sentiment_score': round(sentiment, 3),
                'sentiment_label': label,
                'confidence': round(random.uniform(0.75, 0.95), 3),
                'risk_keyword_count': random.randint(0, 3),
                'positive_keyword_count': random.randint(0, 3),
                'data_source': 'simulated'
            }
            articles.append(article)
        return articles
    def get_available_stocks(self):
        """获取可用的股票列表"""
        return list(self.stock_info.keys())
    def get_stock_categories(self):
        """获取股票分类"""
        categories = {}
        for code, info in self.stock_info.items():
            industry = info['industry']
            if industry not in categories:
                categories[industry] = []
            categories[industry].append({
                'code': code,
                'name': info['name']
            })
        return categories
    def search_stocks(self, keyword):
        """搜索股票"""
        results = []
        keyword = keyword.lower()
        for code, info in self.stock_info.items():
            if (keyword in code or
                keyword in info['name'].lower() or
                keyword in info['industry'].lower()):
                results.append({
                    'code': code,
                    'name': info['name'],
                    'industry': info['industry']
                })
        return results
    def save_to_json(self, articles, filename=None):
        """保存到JSON文件"""
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            stock_codes = list(set(a['stock_code'] for a in articles))
            filename = f"articles_{'_'.join(stock_codes)}_{timestamp}.json"
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(articles, f, ensure_ascii=False, indent=2)
            print(f"💾 文章已保存到: {filename}")
            return filename
        except Exception as e:
            print(f"❌ 保存失败: {e}")
            return None
    def load_from_json(self, filename):
        """从JSON文件加载"""
        try:
            with open(filename, 'r', encoding='utf-8') as f:
                articles = json.load(f)
            print(f"📂 从 {filename} 加载了 {len(articles)} 篇文章")
            return articles
        except Exception as e:
            print(f"❌ 加载失败: {e}")
            return []
# 全局函数（保持兼容性）
def get_stock_news(stock_code="600519", page=1, use_real_data=True, max_articles=20):
    """
    获取股票新闻 - 兼容旧接口
    """
    crawler = EastMoneyUltimateCrawler()
    return crawler.crawl_stock_news(stock_code, page, use_real_data, max_articles)
def generate_simulated_data(stock_code="600519", count=20):
    """
    生成模拟数据 - 兼容旧接口
    """
    crawler = EastMoneyUltimateCrawler()
    return crawler.generate_mock_data(stock_code, count)
def demo():
    """演示函数 - 交互式选择股票"""
    print("🚀 东方财富网股票新闻爬虫演示")
    print("=" * 60)
    crawler = EastMoneyUltimateCrawler()
    # 显示可用股票
    print("📈 可用股票列表 (按行业分类):")
    categories = crawler.get_stock_categories()
    for industry, stocks in categories.items():
        print(f"\n📊 {industry}类:")
        for i, stock in enumerate(stocks[:5], 1):
            print(f"  {stock['code']} - {stock['name']}")
        if len(stocks) > 5:
            print(f"  等{len(stocks)}只股票...")
    print(f"\n{'='*60}")
    # 让用户选择股票
    while True:
        stock_input = input("\n请输入股票代码（直接回车使用600519，输入'multi'批量爬取）: ").strip()
        if not stock_input:
            stock_code = "600519"
            break
        elif stock_input.lower() == 'multi':
            # 批量爬取
            print("\n🔄 批量爬取模式")
            default_stocks = ["600519", "000858", "300750", "000001"]
            stock_input = input(f"请输入股票代码（用逗号分隔，直接回车使用默认: {', '.join(default_stocks)}）: ").strip()
            if stock_input:
                stock_codes = [code.strip() for code in stock_input.split(',')]
            else:
                stock_codes = default_stocks
            print(f"\n📈 即将批量爬取: {', '.join(stock_codes)}")
            # 批量爬取
            articles = crawler.crawl_multiple_stocks(
                stock_codes=stock_codes,
                pages=1,
                use_real=True,
                delay=1
            )
            if articles:
                filename = crawler.save_to_json(articles)
                print(f"\n✅ 批量爬取完成！")
                print(f"   获取文章: {len(articles)} 篇")
                print(f"   保存文件: {filename}")
            return
        elif stock_input in crawler.get_available_stocks():
            stock_code = stock_input
            break
        else:
            # 尝试搜索
            results = crawler.search_stocks(stock_input)
            if results:
                print(f"\n🔍 搜索结果:")
                for i, stock in enumerate(results[:5], 1):
                    print(f"  {i}. {stock['code']} - {stock['name']} ({stock['industry']})")
                if len(results) > 5:
                    print(f"  等{len(results)}个结果...")
                choice = input("请输入选择的结果编号（或重新输入股票代码）: ").strip()
                if choice.isdigit() and 1 <= int(choice) <= len(results):
                    stock_code = results[int(choice)-1]['code']
                    break
            else:
                print(f"❌ 股票代码 {stock_input} 不在支持列表中")
                print("💡 提示：输入股票代码或部分名称进行搜索")
    # 爬取选择股票的数据
    stock_name = crawler.stock_info[stock_code]['name']
    print(f"\n🎯 开始爬取 {stock_code} - {stock_name} 的数据")
    print(f"{'='*60}")
    # 获取页数
    while True:
        pages_input = input("请输入要爬取的页数（1-5，默认2）: ").strip()
        if not pages_input:
            pages = 2
            break
        elif pages_input.isdigit() and 1 <= int(pages_input) <= 5:
            pages = int(pages_input)
            break
        else:
            print("❌ 请输入1-5之间的数字")
    # 爬取真实数据
    articles = crawler.crawl_multiple_pages(
        stock_code=stock_code,
        pages=pages,
        use_real=True,
        delay=1
    )
    if articles:
        # 保存数据
        filename = crawler.save_to_json(articles)
        print(f"\n✅ 演示完成！")
        print(f"   获取文章: {len(articles)} 篇")
        print(f"   保存文件: {filename}")
    else:
        print("❌ 演示失败，未获取到数据")
if __name__ == "__main__":
    # 运行演示
    demo()
```

## src/frontend/streamlit_app.py

```python
"""
市场舆情风险挖掘系统 - Streamlit前端界面
用户交互界面，展示分析结果，提供操作入口
"""
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import requests
import json
import time
from datetime import datetime, timedelta
import sys
import os
# 页面配置
st.set_page_config(
    page_title="市场舆情风险挖掘系统",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded"
)
# 添加项目根目录到路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
# 导入本地爬虫（用于演示）
from crawler.eastmoney_crawler import EastMoneyUltimateCrawler
# API配置
API_BASE_URL = "http://localhost:5000/api"
# 初始化本地爬虫（用于演示）
crawler = EastMoneyUltimateCrawler()
def init_session_state():
    """初始化会话状态"""
    if 'analysis_results' not in st.session_state:
        st.session_state.analysis_results = None
    if 'risk_report' not in st.session_state:
        st.session_state.risk_report = None
    if 'selected_stock' not in st.session_state:
        st.session_state.selected_stock = None
    if 'api_status' not in st.session_state:
        st.session_state.api_status = None
    if 'expanded_articles' not in st.session_state:
        st.session_state.expanded_articles = {}
    if 'last_pages' not in st.session_state:
        st.session_state.last_pages = 2
    if 'last_use_real' not in st.session_state:
        st.session_state.last_use_real = True
    if 'all_stocks' not in st.session_state:
        st.session_state.all_stocks = []
def check_api_health():
    """检查API健康状况"""
    try:
        response = requests.get(f"{API_BASE_URL}/health", timeout=5)
        if response.status_code == 200:
            return True, response.json()
        else:
            return False, None
    except:
        return False, None
def get_stock_list():
    """获取股票列表"""
    try:
        response = requests.get(f"{API_BASE_URL}/stocks", timeout=10)
        if response.status_code == 200:
            data = response.json()
            if data['success']:
                stocks = data['stocks']
                st.session_state.all_stocks = stocks
                return stocks
    except Exception as e:
        print(f"❌ API调用失败: {e}")
        pass
    # 如果API不可用，使用本地数据
    stocks = crawler.get_available_stocks()
    stock_list = []
    for code in stocks:
        info = crawler.stock_info.get(code, {})
        stock_list.append({
            "code": code,
            "name": info.get("name", ""),
            "industry": info.get("industry", ""),
            "full_name": info.get("full_name", "")
        })
    st.session_state.all_stocks = stock_list
    return stock_list
def analyze_stock(stock_code, pages=2, use_real=True):
    """分析股票舆情"""
    try:
        payload = {
            "stock_code": stock_code,
            "pages": pages,
            "use_real": use_real
        }
        response = requests.post(
            f"{API_BASE_URL}/analyze",
            json=payload,
            timeout=30
        )
        if response.status_code == 200:
            return response.json()
    except Exception as e:
        st.error(f"API调用失败: {e}")
    return None
def display_sidebar():
    """显示侧边栏"""
    with st.sidebar:
        st.title("📈 市场舆情风险挖掘系统")
        st.markdown("---")
        # API状态
        api_healthy, api_info = check_api_health()
        if api_healthy:
            st.success("✅ API服务正常")
            if api_info:
                st.caption(f"服务状态: {api_info.get('timestamp', '')}")
        else:
            st.error("❌ API服务不可用")
            st.info("将使用本地模式（部分功能受限）")
        st.markdown("---")
        # 股票选择
        st.subheader("📊 选择股票")
        stocks = get_stock_list()
        if stocks:
            # 显示股票数量
            st.caption(f"📈 当前支持 {len(stocks)} 只股票")
            # 添加搜索框
            search_term = st.text_input("🔍 搜索股票", placeholder="输入代码、名称或行业")
            if search_term:
                # 筛选股票
                filtered_stocks = []
                for s in stocks:
                    if (search_term in s['code'] or
                        search_term in s['name'] or
                        search_term.lower() in s['industry'].lower()):
                        filtered_stocks.append(s)
                stocks = filtered_stocks
            if stocks:
                # 按行业分组
                industries = {}
                for stock in stocks:
                    industry = stock['industry']
                    if industry not in industries:
                        industries[industry] = []
                    industries[industry].append(stock)
                # 创建选择器
                stock_options = []
                stock_dict = {}
                # 添加行业分组
                for industry, industry_stocks in industries.items():
                    stock_options.append(f"--- {industry} ({len(industry_stocks)}) ---")
                    stock_dict[f"--- {industry} ({len(industry_stocks)}) ---"] = None
                    for stock in industry_stocks:
                        option = f"{stock['code']} - {stock['name']}"
                        stock_options.append(f"    {option}")
                        stock_dict[f"    {option}"] = stock
                selected_option = st.selectbox(
                    "选择要分析的股票:",
                    options=stock_options,
                    index=0
                )
                selected_stock = stock_dict.get(selected_option)
                st.session_state.selected_stock = selected_stock
                if selected_stock:
                    with st.expander("📋 股票详情", expanded=True):
                        st.write(f"**股票代码:** {selected_stock['code']}")
                        st.write(f"**股票名称:** {selected_stock['name']}")
                        st.write(f"**所属行业:** {selected_stock['industry']}")
                        st.write(f"**公司全称:** {selected_stock.get('full_name', 'N/A')}")
        st.markdown("---")
        # 分析设置
        st.subheader("⚙️ 分析设置")
        # 使用上次的设置作为默认值
        pages = st.slider("爬取页数", 1, 5, st.session_state.last_pages)
        use_real = st.checkbox("使用真实数据", value=st.session_state.last_use_real)
        # 添加刷新选项
        refresh_data = st.checkbox("刷新缓存数据", value=True,
                                  help="勾选后每次分析都会获取最新数据，不勾选则使用缓存加快速度")
        if st.button("🚀 开始分析", type="primary", use_container_width=True):
            if st.session_state.selected_stock:
                with st.spinner("正在分析中，请稍候..."):
                    # 保存当前设置到session state
                    st.session_state.last_pages = pages
                    st.session_state.last_use_real = use_real
                    st.session_state.refresh_data = refresh_data
                    stock_code = st.session_state.selected_stock['code']
                    results = analyze_stock(stock_code, pages, use_real)
                    st.session_state.analysis_results = results
                    if results and results.get('success'):
                        st.success(f"✅ 分析完成！发现 {results.get('risk_articles_count', 0)} 篇风险文章")
                        st.rerun()
                    else:
                        st.error("❌ 分析失败，请检查API服务或网络连接")
        # 刷新按钮
        if st.button("🔄 强制刷新数据", use_container_width=True):
            # 清理缓存
            if 'analysis_results' in st.session_state:
                del st.session_state.analysis_results
            if 'risk_report' in st.session_state:
                del st.session_state.risk_report
            st.success("✅ 缓存已清除，下次分析将获取新数据")
            st.rerun()
        st.markdown("---")
        # 系统信息
        st.subheader("ℹ️ 系统信息")
        # 显示当前数据状态
        if st.session_state.get('analysis_results'):
            result = st.session_state.analysis_results
            data_time = result.get('timestamp', '')
            if data_time:
                try:
                    dt = datetime.fromisoformat(data_time.replace('Z', '+00:00'))
                    st.caption(f"📅 数据时间: {dt.strftime('%Y-%m-%d %H:%M:%S')}")
                except:
                    pass
        st.write("📱 版本: 2.0.0")
        st.write("📅 最后更新: 2026-01-16")
        st.write("👨‍💻 开发者: 市场舆情分析团队")
def display_welcome_screen():
    """显示欢迎屏幕"""
    stocks = get_stock_list()
    stock_count = len(stocks) if stocks else 0
    # 统计行业分类
    industry_stats = {}
    if stocks:
        for stock in stocks:
            industry = stock.get('industry', '其他')
            if industry not in industry_stats:
                industry_stats[industry] = []
            industry_stats[industry].append(stock['name'])
    st.markdown(f"""
    # 🎯 欢迎使用市场舆情风险挖掘系统
    本系统专为金融从业人员设计，通过自动化分析市场新闻舆情，识别潜在风险信号，并提供智能化的风险简报。
    ### 🚀 快速开始
    1. **选择股票** - 在左侧边栏选择要分析的股票
    2. **配置参数** - 设置爬取页数等参数
    3. **开始分析** - 点击"开始分析"按钮
    4. **查看结果** - 系统将自动分析并展示结果
    ### ✨ 核心功能
    - 📰 **智能爬虫**：自动从东方财富网抓取最新新闻
    - 🧠 **情感分析**：基于BERT模型的情感倾向分析
    - ⚠️ **风险识别**：自动识别负面风险信号
    - 📋 **智能简报**：自动生成风险应对简报
    - 📊 **数据可视化**：多维度数据展示与分析
    ### 💡 使用建议
    - 对于实时监控，建议设置"使用真实数据"
    - 对于演示测试，可以使用"生成示例报告"功能
    - 分析结果可以导出为JSON格式
    ### 📈 支持的股票
    系统支持 **{stock_count}** 只热门股票，覆盖 **{len(industry_stats)}** 个行业：
    """)
    # 主要行业代表股票 - 简化版
    if industry_stats:
        # 创建表格展示行业统计
        st.markdown("#### 📊 行业分布统计")
        # 创建行业统计表格
        industry_table = []
        for industry, stocks_list in sorted(industry_stats.items()):
            # 取前3只代表性股票
            representative = stocks_list[:3]
            stock_text = "、".join(representative)
            if len(stocks_list) > 3:
                stock_text += f" 等{len(stocks_list)}只"
            industry_table.append({
                "行业": industry,
                "股票数量": len(stocks_list),
                "代表股票": stock_text
            })
        # 显示为DataFrame
        df_industry = pd.DataFrame(industry_table)
        st.dataframe(
            df_industry,
            use_container_width=True,
            hide_index=True,
            column_config={
                "行业": st.column_config.TextColumn(width="medium"),
                "股票数量": st.column_config.NumberColumn(width="small"),
                "代表股票": st.column_config.TextColumn(width="large")
            }
        )
    # 使用折叠器显示完整股票列表
    with st.expander("📋 查看完整股票列表", expanded=False):
        # 创建紧凑的表格
        if stocks:
            # 按行业分组并排序
            table_data = []
            for industry, stock_names in sorted(industry_stats.items()):
                # 每个行业一行
                table_data.append({
                    "行业": f"**{industry}** ({len(stock_names)}只)",
                    "代表股票": "、".join(stock_names[:5]),  # 每行最多显示5只
                    "总数量": len(stock_names)
                })
            df = pd.DataFrame(table_data)
            # 使用CSS使表格更紧凑
            st.markdown("""
            <style>
            .compact-table {
                font-size: 13px;
            }
            .compact-table th {
                padding: 8px 12px;
            }
            .compact-table td {
                padding: 6px 12px;
            }
            </style>
            """, unsafe_allow_html=True)
            # 使用紧凑样式
            st.dataframe(
                df,
                use_container_width=True,
                hide_index=True,
                height=min(400, len(df) * 35),  # 根据行数调整高度
            )
    # 注意：删除了"快速开始示例"部分
def display_dashboard():
    """显示主仪表板"""
    st.title("📊 市场舆情风险挖掘系统")
    st.markdown("实时监控市场舆情，自动识别风险信号，生成风险简报")
    # 检查是否有分析结果
    if not st.session_state.analysis_results:
        display_welcome_screen()
        return
    results = st.session_state.analysis_results
    if not results.get('success'):
        st.error(f"❌ 分析失败: {results.get('message', '未知错误')}")
        return
    # 显示概览信息
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric(
            label="📈 分析股票",
            value=results.get('stock_name', 'N/A'),
            delta=f"代码: {results.get('stock_code', 'N/A')}"
        )
    with col2:
        pages = results.get('pages', st.session_state.last_pages)
        use_real = results.get('use_real', st.session_state.last_use_real)
        data_source = "📡 真实数据" if use_real else "🎭 模拟数据"
        st.metric(
            label="📰 总文章数",
            value=results.get('total_articles', 0),
            delta=f"爬取页数: {pages}"
        )
        st.caption(f"{data_source}")
    with col3:
        risk_count = results.get('risk_articles_count', 0)
        total_articles = results.get('total_articles', 1)
        risk_percentage = risk_count/total_articles*100 if total_articles > 0 else 0
        st.metric(
            label="⚠️ 风险文章",
            value=risk_count,
            delta=f"占比: {risk_percentage:.1f}%",
            delta_color="inverse"
        )
    with col4:
        stats = results.get('statistics', {})
        avg_score = stats.get('avg_sentiment_score', 0)
        sentiment_icon = "🔴" if avg_score < -0.2 else "🟢" if avg_score > 0.2 else "🟡"
        st.metric(
            label="📊 平均情感分数",
            value=f"{sentiment_icon} {avg_score:.3f}",
            delta=f"置信度: {stats.get('avg_confidence', 0):.1%}"
        )
    st.markdown("---")
    # 创建标签页
    tab1, tab2, tab3, tab4 = st.tabs(["📈 风险分析", "📋 风险文章", "📄 风险简报", "📊 详细统计"])
    with tab1:
        display_risk_analysis(results)
    with tab2:
        display_risk_articles(results)
    with tab3:
        display_risk_report(results)
    with tab4:
        display_detailed_statistics(results)
def display_risk_analysis(results):
    """显示风险分析"""
    st.subheader("📈 风险分析概览")
    # 获取统计数据
    stats = results.get('statistics', {})
    # 创建两列布局
    col1, col2 = st.columns(2)
    with col1:
        # 情感分布饼图
        labels = ['风险', '正面', '中性']
        values = [
            stats.get('risk_count', 0),
            stats.get('positive_count', 0),
            stats.get('neutral_count', 0)
        ]
        if sum(values) > 0:
            fig1 = px.pie(
                names=labels,
                values=values,
                title="情感分布",
                color=labels,
                color_discrete_map={'风险':'red', '正面':'green', '中性':'gray'}
            )
            st.plotly_chart(fig1, use_container_width=True)
        else:
            st.info("暂无情感分布数据")
    with col2:
        # 风险关键词词云数据
        top_keywords = stats.get('top_risk_keywords', [])
        if top_keywords:
            df_keywords = pd.DataFrame(top_keywords)
            fig2 = px.bar(
                df_keywords,
                x='keyword',
                y='count',
                title="风险关键词频率",
                color='count',
                color_continuous_scale='Reds'
            )
            fig2.update_layout(xaxis_title="关键词", yaxis_title="出现次数")
            st.plotly_chart(fig2, use_container_width=True)
        else:
            st.info("暂无风险关键词数据")
    # 时间分布
    st.subheader("📅 文章发布时间分布")
    time_dist = stats.get('time_distribution', {})
    if time_dist:
        df_time = pd.DataFrame(list(time_dist.items()), columns=['小时', '文章数'])
        df_time = df_time.sort_values('小时')
        fig3 = px.line(
            df_time,
            x='小时',
            y='文章数',
            title="24小时文章发布趋势",
            markers=True
        )
        fig3.update_layout(xaxis_title="小时 (0-23)", yaxis_title="文章数量")
        st.plotly_chart(fig3, use_container_width=True)
    else:
        st.info("暂无时间分布数据")
def display_risk_articles(results):
    """显示风险文章 - 修复版本"""
    st.subheader("⚠️ 风险文章列表")
    # 获取风险文章数据
    risk_articles = results.get('risk_articles', [])
    risk_count = results.get('risk_articles_count', 0)
    # 确保数据一致性
    if len(risk_articles) != risk_count:
        risk_count = min(len(risk_articles), risk_count)
        risk_articles = risk_articles[:risk_count]
    if not risk_articles:
        st.success("🎉 未发现显著风险文章")
        return
    # 显示风险文章数量
    st.write(f"共发现 **{risk_count}** 篇风险文章")
    # 创建表格和展开器结合的显示方式
    st.markdown("---")
    # 方法1：使用展开器列表（可直接点击查看详情）
    st.subheader("📄 文章详情（点击展开查看）")
    for i, article in enumerate(risk_articles):
        # 创建唯一的key
        article_key = f"article_{i}"
        # 使用展开器显示每篇文章
        with st.expander(f"**文章{i+1}: {article.get('title', '')[:60]}...**", expanded=st.session_state.expanded_articles.get(article_key, False)):
            # 显示文章详情
            display_article_details(article)
            # 添加控制按钮
            col_btn1, col_btn2, col_btn3 = st.columns(3)
            with col_btn1:
                if st.button(f"📋 复制标题", key=f"copy_title_{i}"):
                    st.write("标题已复制到剪贴板")
            with col_btn2:
                if article.get('url'):
                    st.markdown(f"[🔗 查看原文]({article['url']})")
    # 方法2：同时提供一个简化的表格视图
    st.markdown("---")
    st.subheader("📊 快速概览表格")
    # 创建表格数据
    table_data = []
    for i, article in enumerate(risk_articles):
        table_data.append({
            "序号": i + 1,
            "标题": article.get('title', '')[:50] + "...",
            "情感分数": article.get('enhanced_sentiment_score', article.get('sentiment_score', 0)),
            "置信度": f"{article.get('enhanced_confidence', article.get('confidence', 0)):.1%}",
            "阅读量": article.get('read_count', 0),
            "评论数": article.get('reply_count', 0),
            "发布时间": article.get('publish_time', '')[:16],
            "来源": article.get('source', '')
        })
    if table_data:
        df = pd.DataFrame(table_data)
        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True,
            column_config={
                "情感分数": st.column_config.NumberColumn(format="%.3f"),
                "置信度": st.column_config.TextColumn(),
                "阅读量": st.column_config.NumberColumn(),
                "评论数": st.column_config.NumberColumn()
            }
        )
def display_article_details(article):
    """显示文章详情"""
    # 基本信息
    col1, col2 = st.columns(2)
    with col1:
        st.write(f"**标题:** {article.get('title', '')}")
        st.write(f"**来源:** {article.get('source', '')}")
        st.write(f"**作者:** {article.get('author', '')}")
        st.write(f"**发布时间:** {article.get('publish_time', '')}")
    with col2:
        # 情感分析结果
        sentiment_score = article.get('enhanced_sentiment_score', article.get('sentiment_score', 0))
        sentiment_label = article.get('enhanced_sentiment_label', article.get('sentiment_label', ''))
        confidence = article.get('enhanced_confidence', article.get('confidence', 0))
        # 根据情感分数显示不同的图标
        if sentiment_score < -0.3:
            sentiment_icon = "🔴"
        elif sentiment_score > 0.3:
            sentiment_icon = "🟢"
        else:
            sentiment_icon = "🟡"
        st.write(f"**情感分析:** {sentiment_icon} {sentiment_label}")
        st.write(f"**情感分数:** `{sentiment_score:.3f}`")
        st.write(f"**置信度:** `{confidence:.1%}`")
        st.write(f"**阅读量:** `{article.get('read_count', 0)}`")
        st.write(f"**评论数:** `{article.get('reply_count', 0)}`")
    # 分隔线
    st.markdown("---")
    # 内容摘要
    with st.container( ):
        st.write("**内容摘要:**")
        content = article.get('content', article.get('title', ''))
        if len(content) > 300:
            st.write(content[:300] + "...")
        else:
            st.write(content)
    # 分隔线
    st.markdown("---")
    # 关键词统计
    st.write("**关键词统计:**")
    col_kw1, col_kw2, col_kw3 = st.columns(3)
    with col_kw1:
        risk_count = article.get('risk_keyword_count', 0)
        st.metric("风险关键词", risk_count)
    with col_kw2:
        positive_count = article.get('positive_keyword_count', 0)
        st.metric("正面关键词", positive_count)
    with col_kw3:
        total_kw = risk_count + positive_count
        st.metric("总关键词数", total_kw)
    # BERT分析结果（如果有）
    bert_analysis = article.get('bert_analysis', {})
    if bert_analysis and bert_analysis.get('success'):
        st.markdown("---")
        st.write("**BERT深度分析:**")
        col_bert1, col_bert2 = st.columns(2)
        with col_bert1:
            st.metric("BERT情感分数", f"{bert_analysis.get('sentiment_score', 0):.3f}")
        with col_bert2:
            st.metric("BERT置信度", f"{bert_analysis.get('confidence', 0):.1%}")
def display_risk_report(results):
    """显示风险简报"""
    st.subheader("📋 风险应对简报")
    risk_report = results.get('risk_report')
    if not risk_report:
        st.warning("暂无风险简报")
        return
    # 简报头部信息
    col1, col2 = st.columns([3, 1])
    with col1:
        st.write(f"**生成时间:** {risk_report.get('generated_time', '')}")
        st.write(f"**基于文章:** {risk_report.get('source_articles_count', 0)} 篇风险文章")
    with col2:
        if st.button("🔄 重新生成", use_container_width=True):
            with st.spinner("重新生成简报中..."):
                st.info("重新生成功能开发中...")
    st.markdown("---")
    # 显示简报内容
    report_content = risk_report.get('content', '')
    # 使用容器显示简报
    with st.container():
        if isinstance(report_content, dict):
            # 如果简报是字典格式，按部分显示
            for section, content in report_content.items():
                st.subheader(section)
                st.write(content)
                st.markdown("---")
        else:
            # 如果简报是文本格式，直接显示
            st.markdown(report_content)
    # 简报操作
    st.markdown("---")
    col_op1, col_op2, col_op3 = st.columns(3)
    with col_op1:
        if st.button("📥 下载简报", use_container_width=True):
            # 创建下载文件
            report_text = f"""市场舆情风险简报
================================
股票: {results.get('stock_name', '')} ({results.get('stock_code', '')})
生成时间: {risk_report.get('generated_time', '')}
基于文章: {risk_report.get('source_articles_count', 0)} 篇
{report_content}
            """
            st.download_button(
                label="确认下载",
                data=report_text,
                file_name=f"风险简报_{results.get('stock_code', '')}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt",
                mime="text/plain",
                use_container_width=True
            )
    with col_op2:
        if st.button("📧 发送邮件", use_container_width=True):
            st.info("邮件发送功能开发中...")
    with col_op3:
        if st.button("📊 导出数据", use_container_width=True):
            # 导出JSON数据
            export_data = {
                "stock_info": {
                    "code": results.get('stock_code'),
                    "name": results.get('stock_name')
                },
                "analysis_time": datetime.now().isoformat(),
                "risk_report": risk_report,
                "risk_articles_count": results.get('risk_articles_count', 0)
            }
            st.download_button(
                label="确认导出",
                data=json.dumps(export_data, ensure_ascii=False, indent=2),
                file_name=f"风险分析_{results.get('stock_code', '')}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                mime="application/json",
                use_container_width=True
            )
def display_detailed_statistics(results):
    """显示详细统计"""
    st.subheader("📊 详细统计数据")
    stats = results.get('statistics', {})
    if not stats:
        st.info("暂无详细统计数据")
        return
    # 创建三列布局
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("总文章数", stats.get('total_count', 0))
    with col2:
        st.metric("风险文章数", stats.get('risk_count', 0))
    with col3:
        st.metric("正面文章数", stats.get('positive_count', 0))
    # 详细数据表格
    st.subheader("📈 关键指标")
    metrics_data = {
        "指标": ["平均情感分数", "平均置信度", "风险文章占比", "正面文章占比", "中性文章占比"],
        "数值": [
            f"{stats.get('avg_sentiment_score', 0):.3f}",
            f"{stats.get('avg_confidence', 0):.1%}",
            f"{stats.get('risk_count', 0)/stats.get('total_count', 1)*100:.1f}%",
            f"{stats.get('positive_count', 0)/stats.get('total_count', 1)*100:.1f}%",
            f"{stats.get('neutral_count', 0)/stats.get('total_count', 1)*100:.1f}%"
        ],
        "说明": [
            "负值表示负面，正值表示正面",
            "分析结果的置信程度",
            "风险文章占总文章比例",
            "正面文章占总文章比例",
            "中性文章占总文章比例"
        ]
    }
    df_metrics = pd.DataFrame(metrics_data)
    st.dataframe(df_metrics, use_container_width=True, hide_index=True)
    # 风险关键词详细统计
    st.subheader("🔍 风险关键词分析")
    top_keywords = stats.get('top_risk_keywords', [])
    if top_keywords:
        # 创建关键词分析图表
        df_keywords = pd.DataFrame(top_keywords)
        fig = px.treemap(
            df_keywords,
            path=['keyword'],
            values='count',
            title="风险关键词分布",
            color='count',
            color_continuous_scale='Reds'
        )
        st.plotly_chart(fig, use_container_width=True)
        # 显示关键词表格
        st.dataframe(
            df_keywords,
            use_container_width=True,
            hide_index=True,
            column_config={
                "keyword": "风险关键词",
                "count": "出现次数"
            }
        )
    # 数据导出选项
    st.subheader("💾 数据导出")
    if st.button("导出完整分析数据", use_container_width=True):
        # 导出完整JSON数据
        export_data = {
            "analysis_results": results,
            "export_time": datetime.now().isoformat(),
            "export_format": "full_analysis"
        }
        st.download_button(
            label="下载完整数据",
            data=json.dumps(export_data, ensure_ascii=False, indent=2),
            file_name=f"完整分析_{results.get('stock_code', '')}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
            mime="application/json",
            use_container_width=True
        )
def main():
    """主函数"""
    # 初始化会话状态
    init_session_state()
    # 显示侧边栏
    display_sidebar()
    # 显示主内容
    display_dashboard()
    # 页脚信息
    st.markdown("---")
    col_footer1, col_footer2, col_footer3 = st.columns(3)
    with col_footer1:
        st.caption("📞 技术支持: tech@market-risk.com")
    with col_footer2:
        st.caption("🔒 数据安全: 所有数据仅在本地处理")
    with col_footer3:
        st.caption(f"🕒 当前时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
if __name__ == "__main__":
    main()
```

## src/llm/brief_generator.py

```python
"""
LLM简报生成器模块
使用大语言模型生成风险简报
"""
import os
import logging
import json
from typing import Dict, List, Optional, Any
from datetime import datetime
logger = logging.getLogger(__name__)
class BriefGenerator:
    """简报生成器"""
    def __init__(self, use_mock: bool = True):
        """
        初始化简报生成器
        Args:
            use_mock: 是否使用模拟模式（不使用真实LLM API）
        """
        self.use_mock = use_mock
        self.api_key = None
        self.model_name = "gpt-3.5-turbo" if not use_mock else "mock"
        if not use_mock:
            self._setup_llm_api()
        # 状态信息
        self.status = {
            "use_mock": use_mock,
            "model_name": self.model_name,
            "generated_count": 0,
            "last_generated": None
        }
    def _setup_llm_api(self):
        """设置LLM API"""
        try:
            # 在实际项目中，这里会设置OpenAI API或其他LLM API
            # 从环境变量获取API密钥
            self.api_key = os.getenv("OPENAI_API_KEY")
            if not self.api_key:
                logger.warning("未找到OPENAI_API_KEY环境变量，使用模拟模式")
                self.use_mock = True
                self.model_name = "mock"
            else:
                logger.info("✅ LLM API设置成功")
        except Exception as e:
            logger.error(f"LLM API设置失败: {e}")
            self.use_mock = True
            self.model_name = "mock"
    def generate_risk_briefing(self,
                              stock_code: str,
                              stock_name: str,
                              risk_articles: List[str],
                              additional_context: str = "") -> str:
        """
        生成风险简报
        Args:
            stock_code: 股票代码
            stock_name: 股票名称
            risk_articles: 风险文章列表
            additional_context: 额外上下文信息
        Returns:
            生成的风险简报
        """
        try:
            # 准备输入
            input_text = self._prepare_input(stock_code, stock_name, risk_articles, additional_context)
            if self.use_mock:
                # 模拟模式：生成模拟简报
                briefing = self._generate_mock_briefing(stock_code, stock_name, risk_articles)
            else:
                # 真实模式：调用LLM API
                briefing = self._call_llm_api(input_text)
            # 更新状态
            self.status["generated_count"] += 1
            self.status["last_generated"] = datetime.now().isoformat()
            return briefing
        except Exception as e:
            logger.error(f"生成风险简报失败: {e}")
            return self._generate_error_briefing(stock_code, stock_name, str(e))
    def _prepare_input(self,
                       stock_code: str,
                       stock_name: str,
                       risk_articles: List[str],
                       additional_context: str) -> str:
        """准备输入文本"""
        current_time = datetime.now().strftime("%Y年%m月%d日 %H:%M")
        prompt = f"""你是一个专业的金融风险分析师。请根据以下信息生成一份《市场风险应对简报》。
股票信息：
- 股票代码：{stock_code}
- 股票名称：{stock_name}
- 分析时间：{current_time}
风险文章摘要（共 {len(risk_articles)} 篇）：
"""
        for i, article in enumerate(risk_articles[:5], 1):  # 最多5篇
            prompt += f"{i}. {article}\n\n"
        if additional_context:
            prompt += f"额外信息：{additional_context}\n\n"
        prompt += """请按照以下格式生成简报：
《市场风险应对简报》
一、风险概览
- 总结主要风险点
- 风险等级评估
- 影响范围分析
二、具体风险分析
1. 风险点1：描述、原因、影响
2. 风险点2：描述、原因、影响
3. ...（根据实际情况列出）
三、市场影响预测
- 短期影响（1-3天）
- 中期影响（1-2周）
- 长期影响（1个月以上）
四、应对建议
1. 投资者建议
2. 公司应对策略建议
3. 监管关注点
五、监控要点
- 需要重点关注的事件
- 关键时间节点
- 风险解除信号
要求：
1. 使用专业、客观的金融语言
2. 数据准确，分析有理有据
3. 建议具体可行
4. 字数控制在800-1000字
请现在生成简报："""
        return prompt
    def _generate_mock_briefing(self,
                               stock_code: str,
                               stock_name: str,
                               risk_articles: List[str]) -> str:
        """生成模拟简报"""
        current_time = datetime.now().strftime("%Y年%m月%d日 %H:%M")
        article_count = len(risk_articles)
        # 根据风险文章数量确定风险等级
        if article_count >= 5:
            risk_level = "高"
            impact = "显著"
        elif article_count >= 3:
            risk_level = "中"
            impact = "中等"
        else:
            risk_level = "低"
            impact = "有限"
        mock_briefing = f"""《市场风险应对简报》
生成时间：{current_time}
一、风险概览
股票名称：{stock_name}（{stock_code}）
风险等级：{risk_level}
监测到风险文章：{article_count}篇
影响评估：{impact}影响
二、具体风险分析
基于监测到的{article_count}篇风险相关文章，识别出以下主要风险点：
1. 市场情绪风险
   - 描述：市场对该股票关注度上升，负面情绪积累
   - 原因：投资者对近期表现担忧，风险偏好下降
   - 影响：可能导致股价短期承压
2. 流动性风险
   - 描述：交易活跃度异常变化
   - 原因：大额资金进出，市场分歧加大
   - 影响：股价波动可能加剧
3. 基本面担忧
   - 描述：市场对公司基本面存在疑虑
   - 原因：行业竞争加剧，盈利预期调整
   - 影响：中长期估值可能受到影响
三、市场影响预测
短期影响（1-3天）：
- 股价可能出现震荡调整
- 交易量可能放大
- 市场关注度持续上升
中期影响（1-2周）：
- 风险因素可能逐步消化
- 需要关注公司公告和行业动态
- 市场情绪可能趋于稳定
长期影响（1个月以上）：
- 基本面因素将起决定性作用
- 行业趋势影响公司长期价值
- 风险与机会并存
四、应对建议
1. 投资者建议：
   - 短期投资者：控制仓位，设置止损
   - 中长期投资者：关注基本面，逢低布局
   - 建议仓位：不超过总资产的10%
2. 公司应对策略建议：
   - 及时发布澄清公告
   - 加强与投资者沟通
   - 展示公司经营亮点
3. 监管关注点：
   - 关注异常交易行为
   - 监测市场传闻传播
   - 维护市场稳定
五、监控要点
需要重点关注：
1. 公司官方公告
2. 行业政策变化
3. 主力资金流向
4. 技术面关键位
5. 市场情绪指标
风险解除信号：
- 公司发布积极公告
- 资金开始净流入
- 技术面出现企稳信号
- 市场负面情绪缓解
【免责声明】
本简报基于公开信息分析，不构成投资建议。市场有风险，投资需谨慎。
分析员：AI风险分析系统
联系方式：risk@market-analysis.com"""
        return mock_briefing
    def _call_llm_api(self, prompt: str) -> str:
        """调用LLM API（模拟版本）"""
        # 在实际项目中，这里会调用真正的LLM API
        # 为了简化，返回模拟简报
        return self._generate_mock_briefing("000001", "示例股票", ["示例风险文章"])
    def _generate_error_briefing(self, stock_code: str, stock_name: str, error_msg: str) -> str:
        """生成错误简报"""
        current_time = datetime.now().strftime("%Y年%m月%d日 %H:%M")
        return f"""《风险简报生成失败通知》
股票信息：
- 代码：{stock_code}
- 名称：{stock_name}
- 时间：{current_time}
抱歉，简报生成过程中出现错误：
错误信息：{error_msg}
可能原因：
1. 网络连接问题
2. AI服务暂时不可用
3. 输入数据格式错误
建议操作：
1. 稍后重试
2. 检查网络连接
3. 联系技术支持
技术支持：tech@market-analysis.com
服务热线：400-123-4567
【系统自动生成】"""
    def generate_market_report(self,
                              risk_data: List[Dict],
                              market_context: str = "") -> str:
        """
        生成市场风险速报
        Args:
            risk_data: 风险数据列表
            market_context: 市场上下文
        Returns:
            市场风险速报
        """
        try:
            # 统计风险分布
            risk_summary = self._summarize_risk_data(risk_data)
            if self.use_mock:
                report = self._generate_mock_market_report(risk_summary, market_context)
            else:
                report = self._generate_llm_market_report(risk_summary, market_context)
            return report
        except Exception as e:
            logger.error(f"生成市场速报失败: {e}")
            return f"市场速报生成失败：{str(e)}"
    def _summarize_risk_data(self, risk_data: List[Dict]) -> Dict:
        """汇总风险数据"""
        if not risk_data:
            return {"total": 0, "high_risk": 0, "medium_risk": 0, "low_risk": 0}
        summary = {
            "total": len(risk_data),
            "high_risk": 0,
            "medium_risk": 0,
            "low_risk": 0,
            "stocks": set(),
            "industries": set()
        }
        for item in risk_data:
            # 统计风险等级（根据情感分数）
            score = item.get("sentiment_score", 0)
            if score < -0.5:
                summary["high_risk"] += 1
            elif score < -0.2:
                summary["medium_risk"] += 1
            else:
                summary["low_risk"] += 1
            # 统计股票和行业
            if "stock_code" in item:
                summary["stocks"].add(item["stock_code"])
            if "stock_industry" in item:
                summary["industries"].add(item["stock_industry"])
        summary["stocks"] = list(summary["stocks"])
        summary["industries"] = list(summary["industries"])
        return summary
    def _generate_mock_market_report(self, risk_summary: Dict, market_context: str) -> str:
        """生成模拟市场速报"""
        current_time = datetime.now().strftime("%Y年%m月%d日 %H:%M")
        return f"""《市场风险速报》
生成时间：{current_time}
一、市场风险概览
监测时间窗口：最近24小时
发现风险事件：{risk_summary['total']}起
涉及股票数量：{len(risk_summary['stocks'])}只
涉及行业：{len(risk_summary['industries'])}个
风险等级分布：
- 高风险：{risk_summary['high_risk']}起
- 中风险：{risk_summary['medium_risk']}起
- 低风险：{risk_summary['low_risk']}起
二、主要风险点
1. 市场情绪转弱
   - 投资者风险偏好下降
   - 避险情绪上升
2. 行业轮动加速
   - 资金在行业间快速流动
   - 部分行业面临调整压力
3. 监管关注升温
   - 监管政策预期加强
   - 合规要求提高
三、重点关注
1. 高风险股票：建议密切关注
2. 政策敏感行业：注意政策变化
3. 流动性状况：监测资金流向
四、操作建议
1. 风险控制：适当降低仓位
2. 分散投资：均衡行业配置
3. 关注基本面：精选优质标的
【风险提示】
本报告仅供参考，不构成投资建议。
分析系统：AI市场风险监测平台"""
    def _generate_llm_market_report(self, risk_summary: Dict, market_context: str) -> str:
        """生成LLM市场速报（模拟）"""
        return self._generate_mock_market_report(risk_summary, market_context)
    def get_status(self) -> Dict:
        """获取生成器状态"""
        return self.status.copy()
# 创建全局实例
brief_generator = BriefGenerator(use_mock=True)
# 兼容函数
def generate_risk_brief(stock_code: str, stock_name: str, articles: List[str]) -> str:
    """
    生成风险简报（兼容函数）
    """
    return brief_generator.generate_risk_briefing(stock_code, stock_name, articles)
def generate_market_summary(risk_data: List[Dict]) -> str:
    """
    生成市场风险速报（兼容函数）
    """
    return brief_generator.generate_market_report(risk_data)
if __name__ == "__main__":
    # 测试简报生成器
    print("🧪 测试简报生成器")
    generator = BriefGenerator(use_mock=True)
    # 测试数据
    test_articles = [
        "贵州茅台股价出现大幅回调，投资者担忧情绪上升",
        "某科技公司被曝财务数据异常，监管部门已介入调查",
        "市场传闻多家上市公司面临债务压力"
    ]
    print(f"\n生成风险简报...")
    briefing = generator.generate_risk_briefing(
        stock_code="600519",
        stock_name="贵州茅台",
        risk_articles=test_articles
    )
    print(f"\n生成的简报：")
    print("=" * 60)
    print(briefing[:500] + "..." if len(briefing) > 500 else briefing)
    print("=" * 60)
    print(f"\n生成器状态：{generator.get_status()}")
```

## src/sentiment/bert_sentiment.py

```python
# bert_sentiment_hf_mirror.py
"""
使用HF镜像源的BERT情感分析器 - 中文优化版
"""
import os
import sys
import logging
from typing import Dict, List, Any
import time
# 设置HF镜像源 - 这行很重要！
os.environ["HF_ENDPOINT"] = "https://hf-mirror.com"
logger = logging.getLogger(__name__)
class HFMirrorSentimentAnalyzer:
    """使用HF镜像源的BERT中文情感分析器"""
    def __init__(self, use_small_model: bool = True):
        """
        初始化分析器
        Args:
            use_small_model: 是否使用小模型（推荐True，下载快）
        """
        print("🧠 正在初始化BERT中文情感分析器（使用镜像源）...")
        print(f"🎯 HF镜像源: {os.environ.get('HF_ENDPOINT', '默认')}")
        # 状态信息
        self.status = {
            "model_loaded": False,
            "model_name": None,
            "analyzed_count": 0,
            "mode": "initializing",
            "language": "chinese"  # 添加语言标记
        }
        # 中文关键词库（扩展版）
        self.risk_keywords = [
            "下跌", "暴跌", "亏损", "下滑", "下降", "预警", "风险", "违规",
            "调查", "诉讼", "处罚", "警告", "退市", "ST", "*ST", "问询",
            "监管", "爆雷", "债务", "违约", "破产", "重组", "裁员", "危机",
            "利空", "跌停", "破发", "破净", "减持", "质押", "冻结", "查封",
            "降价", "松动", "洗牌", "困境", "降价潮", "压力", "回调", "垃圾",
            "割肉", "被套", "跌停板", "一泻千里", "崩盘", "腰斩", "凉凉",
            "完蛋", "危险", "套牢", "割韭菜", "暴雷", "踩雷", "黑天鹅"
        ]
        self.positive_keywords = [
            "上涨", "大涨", "增长", "盈利", "利好", "突破", "创新", "新高",
            "合作", "签约", "中标", "扩产", "增产", "获奖", "表彰", "优秀",
            "领先", "升级", "转型", "复苏", "反弹", "回暖", "改善", "提升",
            "优化", "机会", "涨停", "翻倍", "增持", "回购", "分红", "送转",
            "业绩", "预增", "政策", "支持", "突破", "领先", "优秀", "升级",
            "牛市", "机会", "利好", "大涨", "上涨", "买点", "起来", "涨停",
            "上板", "发财", "空间", "利好", "机会", "突破", "领先", "优秀"
        ]
        # 中性词库（避免过度判断）
        self.neutral_keywords = [
            "平稳", "稳定", "持稳", "震荡", "盘整", "横盘", "观望", "中性",
            "关注", "观察", "分析", "研究", "报告", "公告", "公告", "通知",
            "披露", "公布", "发布", "召开", "会议", "交流", "调研", "访谈"
        ]
        # 尝试加载模型
        self._load_model(use_small_model)
        print(f"✅ BERT中文分析器初始化完成: {self.status}")
    def _load_model(self, use_small_model: bool):
        """加载BERT中文模型"""
        try:
            # 根据参数选择中文模型
            if use_small_model:
                # 方案A：轻量级中文情感分析模型
                model_name = "uer/roberta-base-finetuned-dianping-chinese"
                # 这是一个在大众点评中文评论上微调的RoBERTa模型，适合中文情感分析
                model_size = "~450MB"
            else:
                # 方案B：更准确的中文模型
                model_name = "hfl/chinese-bert-wwm-ext"
                # 或使用： "bert-base-chinese"
                model_size = "~420MB"
            print(f"📥 正在从镜像源下载中文模型: {model_name}")
            print(f"📦 预估大小: {model_size}，请耐心等待...")
            print("ℹ️  注意：这是中文专用模型，对中文文本分析更准确")
            # 导入transformers
            from transformers import AutoTokenizer, AutoModelForSequenceClassification
            import torch
            # 下载模型和tokenizer
            start_time = time.time()
            try:
                self.tokenizer = AutoTokenizer.from_pretrained(model_name)
                # 尝试加载情感分析分类模型，如果失败则加载基础模型
                try:
                    self.model = AutoModelForSequenceClassification.from_pretrained(model_name)
                    model_type = "sentiment_classification"
                except:
                    # 如果是基础模型，需要自己添加分类头
                    print("⚠️  模型不是分类模型，加载基础版本...")
                    self.model = AutoModelForSequenceClassification.from_pretrained(
                        model_name,
                        num_labels=3  # 风险/中性/正面 三类
                    )
                    model_type = "base_with_classifier"
            except Exception as e:
                print(f"⚠️ 模型加载失败，使用备用方案: {e}")
                # 备用方案：使用通用的中文BERT
                model_name = "bert-base-chinese"
                self.tokenizer = AutoTokenizer.from_pretrained(model_name)
                self.model = AutoModelForSequenceClassification.from_pretrained(
                    model_name,
                    num_labels=3
                )
                model_type = "bert_base_chinese"
            # 设置为评估模式
            self.model.eval()
            download_time = time.time() - start_time
            print(f"🚀 中文模型下载完成！耗时: {download_time:.1f}秒")
            print(f"📚 模型类型: {model_type}")
            # 更新状态
            self.status.update({
                "model_loaded": True,
                "model_name": model_name,
                "mode": "chinese_bert",
                "download_time": f"{download_time:.1f}s",
                "model_type": model_type
            })
        except Exception as e:
            print(f"⚠️ 中文BERT模型加载失败: {e}")
            print("🔧 将使用中文关键词增强模式")
            self.status.update({
                "model_loaded": False,
                "model_name": None,
                "mode": "chinese_keyword_enhanced",
                "error": str(e)
            })
    def analyze(self, text: str, title: str = "") -> Dict[str, Any]:
        """
        分析中文文本情感
        Args:
            text: 文本内容
            title: 标题（可选）
        Returns:
            情感分析结果
        """
        if not text:
            return self._create_result(0, "中性", 0.5, "empty")
        try:
            # 中文处理：优先使用标题，标题通常包含关键信息
            if title:
                full_text = title  # 只使用标题进行分析
            else:
                full_text = text[:200]  # 限制文本长度
            # 如果是中文文本，进行预处理
            full_text = self._preprocess_chinese_text(full_text)
            if self.status["model_loaded"] and self.status.get("model_type") != "base_with_classifier":
                # 使用中文BERT模型分析
                bert_result = self._analyze_with_chinese_bert(full_text)
            else:
                # 使用中文关键词分析
                bert_result = self._analyze_chinese_keywords(full_text)
            # 中文关键词分析（总是执行）
            keyword_result = self._analyze_chinese_keywords(full_text)
            # 融合结果（调整权重，关键词更重要）
            final_result = self._fuse_chinese_results(bert_result, keyword_result)
            # 中文特殊处理：考虑文本长度和标点
            final_result = self._apply_chinese_heuristics(full_text, final_result)
            # 更新统计
            self.status["analyzed_count"] += 1
            return final_result
        except Exception as e:
            logger.error(f"中文分析失败: {e}")
            return self._create_result(0, "中性", 0.5, f"error: {str(e)}")
    def _preprocess_chinese_text(self, text: str) -> str:
        """预处理中文文本"""
        if not text:
            return ""
        # 简单清理
        text = text.strip()
        text = text.replace('\n', ' ').replace('\r', ' ')
        text = ' '.join(text.split())  # 去除多余空格
        # 截断过长的文本（BERT有长度限制）
        if len(text) > 500:
            text = text[:500]
        return text
    def _analyze_with_chinese_bert(self, text: str) -> Dict[str, Any]:
        """使用中文BERT模型分析"""
        try:
            import torch
            # 中文文本编码
            inputs = self.tokenizer(
                text,
                return_tensors="pt",
                truncation=True,
                max_length=128,  # 中文文本可以短一些
                padding=True
            )
            # 推理
            with torch.no_grad():
                outputs = self.model(**inputs)
                predictions = torch.nn.functional.softmax(outputs.logits, dim=-1)
            # 获取概率
            probs = predictions[0].numpy()
            # 根据模型输出维度处理
            if len(probs) >= 3:
                # 假设是三类：[负面, 中性, 正面]
                negative_prob = probs[0]
                neutral_prob = probs[1]
                positive_prob = probs[2]
                # 计算情感分数（-1到1）
                bert_score = positive_prob - negative_prob
                confidence = max(negative_prob, neutral_prob, positive_prob)
                # 中文情感标签
                if bert_score < -0.3:
                    label = "风险"
                elif bert_score > 0.3:
                    label = "正面"
                else:
                    label = "中性"
            elif len(probs) >= 2:
                # 二分类模型
                prob_0 = probs[0]
                prob_1 = probs[1]
                # 假设第一个是负面，第二个是正面
                bert_score = prob_1 - prob_0
                confidence = max(prob_0, prob_1)
                if bert_score < -0.3:
                    label = "风险"
                elif bert_score > 0.3:
                    label = "正面"
                else:
                    label = "中性"
            else:
                bert_score = 0
                label = "中性"
                confidence = 0.5
            return {
                "score": float(bert_score),
                "label": label,
                "confidence": float(confidence),
                "method": "chinese_bert",
                "probabilities": probs.tolist()
            }
        except Exception as e:
            logger.error(f"中文BERT分析失败: {e}")
            # 回退到关键词分析
            return self._analyze_chinese_keywords(text)
    def _analyze_chinese_keywords(self, text: str) -> Dict[str, Any]:
        """使用中文关键词分析"""
        text_lower = text
        # 统计中文关键词
        risk_count = sum(1 for word in self.risk_keywords if word in text_lower)
        positive_count = sum(1 for word in self.positive_keywords if word in text_lower)
        neutral_count = sum(1 for word in self.neutral_keywords if word in text_lower)
        total = risk_count + positive_count
        if total > 0:
            # 计算分数（风险词的权重更高）
            score = (positive_count - risk_count * 1.5) / total
            score = max(-1.0, min(1.0, score))
            # 如果有中性词，降低情感强度
            if neutral_count > 0:
                score *= 0.7
            if score < -0.4:  # 中文判断更严格
                label = "风险"
            elif score > 0.4:
                label = "正面"
            else:
                label = "中性"
            # 置信度计算
            confidence = 0.6 + min(total * 0.05, 0.3)  # 降低关键词权重
        else:
            # 没有关键词，默认为中性
            score = 0
            label = "中性"
            confidence = 0.5
        return {
            "score": score,
            "label": label,
            "confidence": confidence,
            "method": "chinese_keyword",
            "risk_count": risk_count,
            "positive_count": positive_count,
            "neutral_count": neutral_count
        }
    def _fuse_chinese_results(self, bert_result: Dict, keyword_result: Dict) -> Dict[str, Any]:
        """融合中文BERT和关键词结果"""
        bert_score = bert_result.get("score", 0)
        bert_conf = bert_result.get("confidence", 0.5)
        bert_label = bert_result.get("label", "中性")
        keyword_score = keyword_result.get("score", 0)
        keyword_conf = keyword_result.get("confidence", 0.5)
        keyword_label = keyword_result.get("label", "中性")
        # 中文处理：关键词更重要
        if keyword_result.get("risk_count", 0) > 0 or keyword_result.get("positive_count", 0) > 0:
            # 关键词权重60%，BERT权重40%（中文关键词更可靠）
            final_score = keyword_score * 0.6 + bert_score * 0.4
            final_conf = keyword_conf * 0.6 + bert_conf * 0.4
            # 优先使用关键词判断
            if keyword_result.get("risk_count", 0) >= 2:  # 有多个风险词
                final_label = "风险"
                final_score = max(-0.8, final_score - 0.2)
            elif keyword_result.get("positive_count", 0) >= 2:
                final_label = "正面"
                final_score = min(0.8, final_score + 0.2)
            elif bert_label != keyword_label:
                # 不一致时，降低置信度，倾向于中性
                final_conf *= 0.7
                if abs(bert_score) < 0.3 and abs(keyword_score) < 0.3:
                    final_label = "中性"
                else:
                    final_label = keyword_label  # 优先关键词
            else:
                final_label = bert_label
        else:
            # 没有关键词，使用BERT结果，但保守一点
            final_score = bert_score * 0.8  # 降低强度
            final_conf = bert_conf * 0.8
            final_label = bert_label
        # 确保分数在合理范围
        final_score = max(-1.0, min(1.0, final_score))
        return self._create_result(
            final_score,
            final_label,
            final_conf,
            f"chinese_{bert_result.get('method', 'unknown')}+{keyword_result.get('method', 'unknown')}"
        )
    def _apply_chinese_heuristics(self, text: str, result: Dict) -> Dict:
        """应用中文启发式规则"""
        score = result["sentiment_score"]
        label = result["sentiment_label"]
        confidence = result["confidence"]
        # 规则1：短文本倾向于中性
        if len(text) < 10:
            score = score * 0.5
            label = "中性" if abs(score) < 0.3 else label
        # 规则2：包含疑问句倾向于中性
        if "？" in text or "?" in text or "吗" in text or "如何" in text:
            score = score * 0.7
            confidence = confidence * 0.9
        # 规则3：避免极端判断
        if abs(score) > 0.8:
            score = score * 0.8
            confidence = confidence * 0.9
        result["sentiment_score"] = round(score, 3)
        result["sentiment_label"] = label
        result["confidence"] = round(confidence, 3)
        return result
    def _create_result(self, score: float, label: str, confidence: float, method: str) -> Dict[str, Any]:
        """创建标准化结果"""
        return {
            "success": True,
            "sentiment_score": round(score, 3),
            "sentiment_label": label,
            "confidence": round(confidence, 3),
            "method": method,
            "model_mode": self.status["mode"],
            "language": "chinese",
            "timestamp": time.time()
        }
    def analyze_batch(self, texts: List[str]) -> List[Dict[str, Any]]:
        """批量分析"""
        return [self.analyze(text) for text in texts]
    def get_status(self) -> Dict[str, Any]:
        """获取状态"""
        return self.status.copy()
# 全局实例 - 使用小模型（推荐）
sentiment_analyzer = HFMirrorSentimentAnalyzer(use_small_model=True)
```
