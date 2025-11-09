"""
模块测试脚本
逐个测试各个模块是否能正常运行
"""
import sys
from pathlib import Path

# 添加项目根目录到路径
sys.path.insert(0, str(Path(__file__).parent))

def test_config_module():
    """测试配置模块"""
    print("=" * 60)
    print("测试1: 配置模块 (config/config.py)")
    print("=" * 60)
    try:
        from config.config import Config
        
        print("[OK] 配置模块导入成功")
        print(f"  - 数据目录: {Config.get_data_dir()}")
        print(f"  - 日志目录: {Config.get_log_dir()}")
        print(f"  - 浏览器类型: {Config.BROWSER_TYPE}")
        print(f"  - 无头模式: {Config.BROWSER_HEADLESS}")
        
        # 验证配置
        is_valid, error_msg = Config.validate()
        if is_valid:
            print("[OK] 配置验证通过")
        else:
            print(f"[WARN] 配置验证失败: {error_msg}")
            print("  提示: 请在 .env 文件中配置账号信息")
        
        return True
    except Exception as e:
        print(f"[FAIL] 配置模块测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_imports():
    """测试所有模块的导入"""
    print("\n" + "=" * 60)
    print("测试2: 模块导入测试")
    print("=" * 60)
    
    modules = [
        ("登录模块", "src.login", "LoginManager"),
        ("搜索模块", "src.search", "SearchManager"),
        ("筛选模块", "src.filter", "FilterManager"),
        ("数据提取模块", "src.extractor", "DataExtractor"),
        ("数据存储模块", "src.storage", "DataStorage"),
        ("主程序", "src.main", "ProductSelector"),
    ]
    
    all_passed = True
    for name, module_path, class_name in modules:
        try:
            module = __import__(module_path, fromlist=[class_name])
            cls = getattr(module, class_name)
            print(f"[OK] {name} ({class_name}) 导入成功")
        except Exception as e:
            print(f"[FAIL] {name} ({class_name}) 导入失败: {e}")
            all_passed = False
    
    return all_passed

def test_storage_module():
    """测试数据存储模块（不需要浏览器）"""
    print("\n" + "=" * 60)
    print("测试3: 数据存储模块 (storage.py)")
    print("=" * 60)
    try:
        from src.storage import DataStorage
        
        storage = DataStorage()
        print("[OK] DataStorage 实例化成功")
        
        # 测试数据
        test_data = [
            {
                "product_name": "测试产品1",
                "sales": 500,
                "price": 29.99,
                "month": "2024-01",
                "shop_name": "测试店铺"
            },
            {
                "product_name": "测试产品2",
                "sales": 1000,
                "price": 39.99,
                "month": "2024-01",
                "shop_name": "测试店铺"
            }
        ]
        
        # 测试JSON保存
        try:
            json_file = storage.save_to_json(test_data, "test_products.json")
            print(f"[OK] JSON保存成功: {json_file}")
        except Exception as e:
            print(f"[FAIL] JSON保存失败: {e}")
            return False
        
        # 测试CSV保存
        try:
            csv_file = storage.save_to_csv(test_data, "test_products.csv")
            print(f"[OK] CSV保存成功: {csv_file}")
        except Exception as e:
            print(f"[FAIL] CSV保存失败: {e}")
            return False
        
        # 测试Excel保存
        try:
            excel_file = storage.save_to_excel(test_data, "test_products.xlsx")
            print(f"[OK] Excel保存成功: {excel_file}")
        except Exception as e:
            print(f"[FAIL] Excel保存失败: {e}")
            return False
        
        # 测试数据筛选
        filtered = storage.filter_data(test_data, min_sales=600, max_sales=1500)
        print(f"[OK] 数据筛选测试: 原始{len(test_data)}条，筛选后{len(filtered)}条")
        
        return True
    except Exception as e:
        print(f"[FAIL] 数据存储模块测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_browser_launch():
    """测试浏览器启动（需要Playwright）"""
    print("\n" + "=" * 60)
    print("测试4: 浏览器启动测试")
    print("=" * 60)
    try:
        from playwright.sync_api import sync_playwright
        
        print("正在启动浏览器（这可能需要几秒钟）...")
        playwright = sync_playwright().start()
        
        try:
            browser = playwright.chromium.launch(headless=False)
            print("[OK] 浏览器启动成功")
            
            # 创建页面
            context = browser.new_context()
            page = context.new_page()
            print("[OK] 页面创建成功")
            
            # 测试访问一个简单页面
            print("正在测试页面访问...")
            page.goto("https://www.baidu.com", timeout=10000)
            print("[OK] 页面访问成功")
            
            # 关闭浏览器
            browser.close()
            playwright.stop()
            print("[OK] 浏览器关闭成功")
            
            return True
        except Exception as e:
            print(f"[FAIL] 浏览器操作失败: {e}")
            try:
                browser.close()
                playwright.stop()
            except:
                pass
            return False
            
    except ImportError:
        print("[FAIL] Playwright未安装，请运行: pip install playwright")
        print("  然后运行: playwright install chromium")
        return False
    except Exception as e:
        print(f"[FAIL] 浏览器启动测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_module_initialization(skip_interactive=False):
    """测试各个模块的初始化（需要浏览器）"""
    print("\n" + "=" * 60)
    print("测试5: 模块初始化测试（需要浏览器）")
    print("=" * 60)
    
    if not skip_interactive:
        try:
            user_input = input("是否进行浏览器初始化测试？这需要启动浏览器 (y/n): ").strip().lower()
            if user_input != 'y':
                print("跳过浏览器初始化测试")
                return True
        except (EOFError, KeyboardInterrupt):
            print("跳过浏览器初始化测试（非交互模式）")
            return True
    else:
        print("自动跳过交互式测试")
        return True
    
    try:
        from playwright.sync_api import sync_playwright
        from src.login import LoginManager
        from src.search import SearchManager
        from src.filter import FilterManager
        from src.extractor import DataExtractor
        
        print("正在启动浏览器...")
        playwright = sync_playwright().start()
        browser = playwright.chromium.launch(headless=False)
        context = browser.new_context()
        page = context.new_page()
        
        try:
            # 测试登录管理器
            print("测试登录管理器...")
            login_manager = LoginManager(page)
            print("[OK] LoginManager 初始化成功")
            
            # 测试搜索管理器
            print("测试搜索管理器...")
            search_manager = SearchManager(page)
            print("[OK] SearchManager 初始化成功")
            
            # 测试筛选管理器
            print("测试筛选管理器...")
            filter_manager = FilterManager(page)
            print("[OK] FilterManager 初始化成功")
            
            # 测试数据提取器
            print("测试数据提取器...")
            extractor = DataExtractor(page)
            print("[OK] DataExtractor 初始化成功")
            
            browser.close()
            playwright.stop()
            print("[OK] 所有模块初始化成功")
            return True
            
        except Exception as e:
            print(f"[FAIL] 模块初始化失败: {e}")
            import traceback
            traceback.print_exc()
            try:
                browser.close()
                playwright.stop()
            except:
                pass
            return False
            
    except Exception as e:
        print(f"✗ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_main_class(skip_interactive=False):
    """测试主类ProductSelector"""
    print("\n" + "=" * 60)
    print("测试6: 主类ProductSelector测试")
    print("=" * 60)
    
    if not skip_interactive:
        try:
            user_input = input("是否测试ProductSelector类？这需要启动浏览器 (y/n): ").strip().lower()
            if user_input != 'y':
                print("跳过ProductSelector测试")
                return True
        except (EOFError, KeyboardInterrupt):
            print("跳过ProductSelector测试（非交互模式）")
            return True
    else:
        print("自动跳过交互式测试")
        return True
    
    try:
        from src.main import ProductSelector
        
        print("正在创建ProductSelector实例...")
        selector = ProductSelector(headless=False)
        print("[OK] ProductSelector 实例创建成功")
        
        print("正在测试浏览器启动...")
        selector.start_browser()
        print("[OK] 浏览器启动成功")
        
        print("正在关闭浏览器...")
        selector.close_browser()
        print("[OK] 浏览器关闭成功")
        
        return True
        
    except Exception as e:
        print(f"[FAIL] ProductSelector测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def main(skip_interactive=False):
    """主测试函数"""
    print("\n" + "=" * 60)
    print("AI自动选品工具 - 模块测试")
    print("=" * 60)
    print("\n将逐个测试各个模块...\n")
    
    results = []
    
    # 测试1: 配置模块
    results.append(("配置模块", test_config_module()))
    
    # 测试2: 模块导入
    results.append(("模块导入", test_imports()))
    
    # 测试3: 数据存储模块（不需要浏览器）
    results.append(("数据存储模块", test_storage_module()))
    
    # 测试4: 浏览器启动
    results.append(("浏览器启动", test_browser_launch()))
    
    # 测试5: 模块初始化（可选）
    results.append(("模块初始化", test_module_initialization(skip_interactive)))
    
    # 测试6: 主类测试（可选）
    results.append(("主类测试", test_main_class(skip_interactive)))
    
    # 输出测试结果汇总
    print("\n" + "=" * 60)
    print("测试结果汇总")
    print("=" * 60)
    
    passed = 0
    failed = 0
    
    for name, result in results:
        status = "[PASS] 通过" if result else "[FAIL] 失败"
        print(f"{name}: {status}")
        if result:
            passed += 1
        else:
            failed += 1
    
    print(f"\n总计: {passed} 个通过, {failed} 个失败")
    
    if failed == 0:
        print("\n[SUCCESS] 所有测试通过！")
    else:
        print(f"\n[WARN] 有 {failed} 个测试失败，请检查上面的错误信息")
    
    return failed == 0

if __name__ == "__main__":
    import sys
    # 检查是否在非交互模式下运行（例如通过管道或重定向）
    skip_interactive = not sys.stdin.isatty()
    
    try:
        success = main(skip_interactive=skip_interactive)
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\n测试被用户中断")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n测试过程发生未预期的错误: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

