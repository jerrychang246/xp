"""
使用示例
演示如何使用AI自动选品工具
"""
from src.main import ProductSelector
from config.config import Config

# 验证配置
is_valid, error_msg = Config.validate()
if not is_valid:
    print(f"配置错误: {error_msg}")
    print("请先配置 .env 文件")
    exit(1)

# 创建选品工具实例
selector = ProductSelector(headless=False)  # headless=False 显示浏览器窗口，便于调试

try:
    # 设置搜索参数
    shop_name = "目标店铺名称"  # 替换为实际的店铺名称
    target_month = "2024-01"   # 格式：YYYY-MM
    min_sales = 100            # 最小月销量
    max_sales = 10000          # 最大月销量
    
    # 执行选品
    print("开始执行选品...")
    results = selector.select_products(
        shop_name=shop_name,
        target_month=target_month,
        min_sales=min_sales,
        max_sales=max_sales
    )
    
    if results:
        print(f"\n成功找到 {len(results)} 个符合条件的产品")
        
        # 显示前5个产品
        print("\n前5个产品信息:")
        for i, product in enumerate(results[:5], 1):
            print(f"\n{i}. {product.get('product_name', '未知')}")
            print(f"   销量: {product.get('sales', 0)}")
            print(f"   价格: {product.get('price', 0)}")
            print(f"   月份: {product.get('month', '未知')}")
        
        # 导出数据
        print("\n正在导出数据...")
        filepath = selector.export_results(results, "选品结果.xlsx", "excel")
        print(f"数据已导出到: {filepath}")
    else:
        print("未找到符合条件的产品")
        
except Exception as e:
    print(f"发生错误: {e}")
finally:
    selector.close_browser()

