"""
简化版测试脚本 - 只测试基础功能，不需要交互
"""
import sys
from pathlib import Path

# 添加项目根目录到路径
sys.path.insert(0, str(Path(__file__).parent))

def test_all_basic():
    """测试所有基础功能（不需要交互）"""
    print("=" * 60)
    print("AI自动选品工具 - 基础模块测试（非交互模式）")
    print("=" * 60)
    print()
    
    results = []
    
    # 测试1: 配置模块
    print("测试1: 配置模块")
    print("-" * 60)
    try:
        from config.config import Config
        print("[OK] 配置模块导入成功")
        print(f"  - 数据目录: {Config.get_data_dir()}")
        print(f"  - 日志目录: {Config.get_log_dir()}")
        is_valid, error_msg = Config.validate()
        if is_valid:
            print("[OK] 配置验证通过")
        else:
            print(f"[WARN] 配置验证失败: {error_msg}")
        results.append(True)
    except Exception as e:
        print(f"[FAIL] 配置模块测试失败: {e}")
        results.append(False)
    
    print()
    
    # 测试2: 模块导入
    print("测试2: 模块导入")
    print("-" * 60)
    modules = [
        ("登录模块", "src.login", "LoginManager"),
        ("搜索模块", "src.search", "SearchManager"),
        ("筛选模块", "src.filter", "FilterManager"),
        ("数据提取模块", "src.extractor", "DataExtractor"),
        ("数据存储模块", "src.storage", "DataStorage"),
        ("主程序", "src.main", "ProductSelector"),
    ]
    
    all_import_ok = True
    for name, module_path, class_name in modules:
        try:
            module = __import__(module_path, fromlist=[class_name])
            cls = getattr(module, class_name)
            print(f"[OK] {name} 导入成功")
        except Exception as e:
            print(f"[FAIL] {name} 导入失败: {e}")
            all_import_ok = False
    
    results.append(all_import_ok)
    print()
    
    # 测试3: 数据存储模块
    print("测试3: 数据存储模块")
    print("-" * 60)
    try:
        from src.storage import DataStorage
        storage = DataStorage()
        print("[OK] DataStorage 实例化成功")
        
        test_data = [
            {"product_name": "测试产品1", "sales": 500, "price": 29.99, "month": "2024-01"},
            {"product_name": "测试产品2", "sales": 1000, "price": 39.99, "month": "2024-01"},
        ]
        
        json_file = storage.save_to_json(test_data, "test_products.json")
        print(f"[OK] JSON保存成功")
        
        csv_file = storage.save_to_csv(test_data, "test_products.csv")
        print(f"[OK] CSV保存成功")
        
        excel_file = storage.save_to_excel(test_data, "test_products.xlsx")
        print(f"[OK] Excel保存成功")
        
        filtered = storage.filter_data(test_data, min_sales=600)
        print(f"[OK] 数据筛选测试: 原始{len(test_data)}条，筛选后{len(filtered)}条")
        
        results.append(True)
    except Exception as e:
        print(f"[FAIL] 数据存储模块测试失败: {e}")
        import traceback
        traceback.print_exc()
        results.append(False)
    
    print()
    
    # 测试4: 浏览器启动
    print("测试4: 浏览器启动")
    print("-" * 60)
    try:
        from playwright.sync_api import sync_playwright
        print("正在启动浏览器...")
        playwright = sync_playwright().start()
        browser = playwright.chromium.launch(headless=True)  # 使用无头模式
        print("[OK] 浏览器启动成功")
        
        context = browser.new_context()
        page = context.new_page()
        print("[OK] 页面创建成功")
        
        page.goto("https://www.baidu.com", timeout=10000)
        print("[OK] 页面访问成功")
        
        browser.close()
        playwright.stop()
        print("[OK] 浏览器关闭成功")
        
        results.append(True)
    except ImportError:
        print("[FAIL] Playwright未安装")
        results.append(False)
    except Exception as e:
        print(f"[FAIL] 浏览器测试失败: {e}")
        results.append(False)
    
    print()
    
    # 汇总结果
    print("=" * 60)
    print("测试结果汇总")
    print("=" * 60)
    
    test_names = ["配置模块", "模块导入", "数据存储模块", "浏览器启动"]
    passed = sum(results)
    failed = len(results) - passed
    
    for i, (name, result) in enumerate(zip(test_names, results)):
        status = "[PASS]" if result else "[FAIL]"
        print(f"{name}: {status}")
    
    print(f"\n总计: {passed}/{len(results)} 个测试通过")
    
    if failed == 0:
        print("\n[SUCCESS] 所有基础测试通过！")
        return True
    else:
        print(f"\n[WARN] 有 {failed} 个测试失败")
        return False

if __name__ == "__main__":
    try:
        success = test_all_basic()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\n测试被用户中断")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n测试过程发生未预期的错误: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

