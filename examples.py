#!/usr/bin/env python3
"""
Librarian Intelligence API 使用示例

这个脚本演示了如何使用 API 进行数据提交和查询操作
"""

import requests
import json
import time

# API 配置
BASE_URL = "http://localhost:8000"
API_TOKEN = "your-secret-token-here"  # 如果启用了 token 认证，请修改为正确的 token

class LibrarianClient:
    def __init__(self, base_url=BASE_URL, token=API_TOKEN):
        self.base_url = base_url
        self.token = token
        self.params = {"token": token} if token != "your-secret-token-here" else {}

    def submit_intelligence(self, intel_data):
        """提交情报数据"""
        url = f"{self.base_url}/api/intel"
        try:
            response = requests.post(url, json=intel_data, params=self.params)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"提交失败: {e}")
            return None

    def query_intelligence(self, filters=None):
        """查询情报数据"""
        url = f"{self.base_url}/api/intel"
        params = self.params.copy()

        if filters:
            params.update(filters)

        try:
            response = requests.get(url, params=params)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"查询失败: {e}")
            return None

    def get_summary(self):
        """获取统计摘要"""
        url = f"{self.base_url}/api/summary"
        try:
            response = requests.get(url, params=self.params)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"获取摘要失败: {e}")
            return None

    def health_check(self):
        """健康检查"""
        url = f"{self.base_url}/health"
        try:
            response = requests.get(url)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"健康检查失败: {e}")
            return None

def example_scout_submission():
    """示例：Scout 智能体提交情报数据"""
    print("🤖 Scout 智能体提交示例")
    print("=" * 40)

    client = LibrarianClient()

    # 示例情报数据
    intelligence_data = [
        {
            "date": "2025-10-18",
            "competitor": "CompetitorX",
            "product": "X-Pro",
            "event_type": "price_change",
            "sentiment": "中性",
            "description": "X-Pro降价15%，现售价499元，预计会影响Q4市场份额",
            "source": "https://tech.example.com/news/x-pro-price-cut"
        },
        {
            "date": "2025-10-17",
            "competitor": "TechCorp",
            "product": "SmartDevice 2.0",
            "event_type": "product_launch",
            "sentiment": "负面",
            "description": "SmartDevice 2.0 发布延迟，主要供应链问题导致",
            "source": "https://industry.example.com/techcorp-delay"
        },
        {
            "date": "2025-10-16",
            "competitor": "CompetitorX",
            "product": "X-Basic",
            "event_type": "marketing_campaign",
            "sentiment": "正面",
            "description": "X-Basic 在社交媒体上发起大规模营销活动，预计覆盖用户100万+",
            "source": "https://social.example.com/competitorx-campaign"
        },
        {
            "date": "2025-10-15",
            "competitor": "DataFlow Inc",
            "product": "Analytics Pro",
            "event_type": "feature_update",
            "sentiment": "正面",
            "description": "Analytics Pro 新增AI驱动的预测分析功能，获得用户好评",
            "source": "https://tech.example.com/dataflow-ai-update"
        },
        {
            "date": "2025-10-14",
            "competitor": "TechCorp",
            "product": "CloudService",
            "event_type": "price_change",
            "sentiment": "负面",
            "description": "CloudService 价格上涨20%，企业客户反馈强烈不满",
            "source": "https://business.example.com/techcorp-price-hike"
        }
    ]

    submitted_ids = []
    for i, intel in enumerate(intelligence_data, 1):
        print(f"提交第 {i} 条情报...")
        result = client.submit_intelligence(intel)
        if result:
            print(f"✅ 成功提交，ID: {result['id']}")
            submitted_ids.append(result['id'])
        else:
            print("❌ 提交失败")
        time.sleep(0.5)  # 避免请求过快

    print(f"\n📊 总共提交了 {len(submitted_ids)} 条情报数据")
    print(f"📋 提交的 ID: {submitted_ids}")
    print()

def example_strategist_query():
    """示例：Strategist 智能体查询和分析情报"""
    print("🧠 Strategist 智能体查询示例")
    print("=" * 40)

    client = LibrarianClient()

    # 1. 查询所有情报
    print("1. 查询所有情报数据:")
    result = client.query_intelligence()
    if result:
        print(f"   找到 {result['count']} 条情报记录")
        for record in result['data']:
            print(f"   - {record['date']}: {record['competitor']} - {record['event_type']} ({record['sentiment']})")
    print()

    # 2. 查询特定竞品的情报
    print("2. 查询 CompetitorX 的所有情报:")
    result = client.query_intelligence({"competitor": "CompetitorX"})
    if result:
        print(f"   找到 {result['count']} 条相关记录")
        for record in result['data']:
            print(f"   - {record['date']}: {record['description']}")
    print()

    # 3. 查询负面情绪的情报
    print("3. 查询所有负面情绪的情报:")
    result = client.query_intelligence({"sentiment": "负面"})
    if result:
        print(f"   找到 {result['count']} 条负面记录")
        for record in result['data']:
            print(f"   - {record['date']}: {record['competitor']} - {record['description']}")
    print()

    # 4. 查询特定时间范围的情报
    print("4. 查询最近7天的价格变动情报:")
    result = client.query_intelligence({
        "event_type": "price_change",
        "date_start": "2025-10-14",
        "date_end": "2025-10-18"
    })
    if result:
        print(f"   找到 {result['count']} 条价格变动记录")
        for record in result['data']:
            print(f"   - {record['date']}: {record['competitor']} - {record['description']}")
    print()

def example_summary_analysis():
    """示例：统计分析功能"""
    print("📈 统计分析示例")
    print("=" * 40)

    client = LibrarianClient()

    summary = client.get_summary()
    if summary:
        print(f"📊 总情报数量: {summary['total_records']}")
        print()

        print("🏢 各竞品统计:")
        for competitor_stats in summary['competitors']:
            print(f"   {competitor_stats['competitor']}:")
            print(f"     - 总记录数: {competitor_stats['total_count']}")
            print(f"     - 情绪分布: {competitor_stats['sentiment_distribution']}")
            print(f"     - 事件类型: {competitor_stats['event_type_distribution']}")
        print()

        print("😊 整体情绪分布:")
        for sentiment, count in summary['overall_sentiment_distribution'].items():
            print(f"   {sentiment}: {count}")
        print()

        print("📝 整体事件类型分布:")
        for event_type, count in summary['overall_event_type_distribution'].items():
            print(f"   {event_type}: {count}")
        print()

def example_health_check():
    """示例：健康检查"""
    print("🏥 健康检查示例")
    print("=" * 40)

    client = LibrarianClient()

    health = client.health_check()
    if health:
        print(f"✅ API 状态: {health['status']}")
        print(f"💬 消息: {health['message']}")
    else:
        print("❌ API 健康检查失败")
    print()

def main():
    """主函数：运行所有示例"""
    print("🚀 Librarian Intelligence API 使用示例")
    print("=" * 50)
    print()

    # 首先进行健康检查
    example_health_check()

    # 提交示例数据
    example_scout_submission()

    # 查询示例
    example_strategist_query()

    # 统计分析示例
    example_summary_analysis()

    print("✨ 所有示例运行完成！")
    print()
    print("💡 提示:")
    print("- 确保API服务正在运行 (python main.py 或 ./start.sh)")
    print("- 如果启用了token认证，请修改 examples.py 中的 API_TOKEN")
    print("- 访问 http://localhost:8000/docs 查看完整的API文档")

if __name__ == "__main__":
    main()