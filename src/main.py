"""
主程序入口
整合所有模块，提供完整的选品功能
"""
import sys
import argparse
from pathlib import Path
from playwright.sync_api import sync_playwright, Browser, Page
from loguru import logger
from config.config import Config
from src.login import LoginManager
from src.search import SearchManager
from src.filter import FilterManager
from src.extractor import DataExtractor
from src.storage import DataStorage


class ProductSelector:
    """产品选择器主类"""
    
    def __init__(self, headless: bool = None):
        """
        初始化产品选择器
        
        Args:
            headless: 是否无头模式，如果不提供则使用配置中的值
        """
        self.config = Config
        self.headless = headless if headless is not None else self.config.BROWSER_HEADLESS
        self.browser: Browser = None
        self.page: Page = None
        self.login_manager: LoginManager = None
        self.search_manager: SearchManager = None
        self.filter_manager: FilterManager = None
        self.extractor: DataExtractor = None
        self.storage: DataStorage = None
        
        # 配置日志
        self._setup_logging()
        
    def _setup_logging(self):
        """配置日志系统"""
        from datetime import datetime
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        log_file = self.config.get_log_dir() / f"app_{timestamp}.log"
        logger.add(
            log_file,
            rotation="10 MB",
            retention="7 days",
            encoding="utf-8",
            level="INFO"
        )
        logger.info("日志系统已初始化")
    
    def start_browser(self):
        """启动浏览器"""
        try:
            logger.info("启动浏览器")
            playwright = sync_playwright().start()
            self.browser = playwright.chromium.launch(
                headless=self.headless,
                args=['--disable-blink-features=AutomationControlled']  # 反检测
            )
            
            # 创建上下文，设置用户代理等反检测措施
            context = self.browser.new_context(
                user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                viewport={'width': 1920, 'height': 1080}
            )
            
            self.page = context.new_page()
            
            # 初始化各个管理器
            self.login_manager = LoginManager(self.page)
            self.search_manager = SearchManager(self.page)
            self.filter_manager = FilterManager(self.page)
            self.extractor = DataExtractor(self.page)
            self.storage = DataStorage()
            
            logger.success("浏览器启动成功")
            
        except Exception as e:
            logger.error(f"启动浏览器时发生错误: {e}")
            raise
    
    def close_browser(self):
        """关闭浏览器"""
        try:
            if self.browser:
                self.browser.close()
                logger.info("浏览器已关闭")
        except Exception as e:
            logger.warning(f"关闭浏览器时发生错误: {e}")
    
    def select_products(self, shop_name: str, target_month: str = None, 
                       min_sales: int = None, max_sales: int = None) -> list:
        """
        执行完整的选品流程
        
        Args:
            shop_name: 店铺名称
            target_month: 目标月份，格式：YYYY-MM
            min_sales: 最小月销量
            max_sales: 最大月销量
            
        Returns:
            list: 筛选后的产品数据列表
        """
        try:
            logger.info("=" * 50)
            logger.info("开始执行选品流程")
            logger.info(f"店铺名称: {shop_name}")
            logger.info(f"目标月份: {target_month}")
            logger.info(f"销量范围: {min_sales} - {max_sales}")
            logger.info("=" * 50)
            
            # 1. 启动浏览器
            if not self.page:
                self.start_browser()
            
            # 2. 登录
            logger.info("步骤1: 登录")
            if not self.login_manager.login():
                logger.error("登录失败，无法继续")
                return []
            
            # 3. 搜索店铺
            logger.info("步骤2: 搜索店铺")
            if not self.search_manager.search_shop(shop_name):
                logger.error("搜索店铺失败，无法继续")
                return []
            
            # 4. 设置筛选条件
            logger.info("步骤3: 设置筛选条件")
            if target_month:
                self.filter_manager.set_month_filter(target_month)
            if min_sales is not None or max_sales is not None:
                self.filter_manager.set_sales_filter(min_sales, max_sales)
            
            # 5. 应用筛选
            logger.info("步骤4: 应用筛选条件")
            self.filter_manager.apply_filters()
            
            # 6. 提取数据
            logger.info("步骤5: 提取产品数据")
            products = self.extractor.extract_products()
            
            if not products:
                logger.warning("未提取到任何产品数据")
                return []
            
            # 7. 二次筛选（确保数据准确性）
            logger.info("步骤6: 二次筛选数据")
            filtered_products = self.storage.filter_data(
                products,
                min_sales=min_sales,
                max_sales=max_sales,
                month=target_month
            )
            
            logger.success(f"选品完成，共找到 {len(filtered_products)} 个符合条件的产品")
            return filtered_products
            
        except Exception as e:
            logger.error(f"选品流程执行失败: {e}")
            return []
    
    def export_results(self, products: list, filename: str = None, format: str = "excel"):
        """
        导出结果
        
        Args:
            products: 产品数据列表
            filename: 文件名
            format: 导出格式（excel, csv, json）
            
        Returns:
            Path: 保存的文件路径
        """
        try:
            if format.lower() == "excel":
                return self.storage.save_to_excel(products, filename)
            elif format.lower() == "csv":
                return self.storage.save_to_csv(products, filename)
            elif format.lower() == "json":
                return self.storage.save_to_json(products, filename)
            else:
                logger.warning(f"不支持的格式: {format}，使用默认格式Excel")
                return self.storage.save_to_excel(products, filename)
        except Exception as e:
            logger.error(f"导出结果时发生错误: {e}")
            raise


def main():
    """主函数，支持命令行参数"""
    parser = argparse.ArgumentParser(description="AI自动选品工具")
    parser.add_argument("--shop", type=str, required=True, help="店铺名称")
    parser.add_argument("--month", type=str, help="目标月份（格式：YYYY-MM）")
    parser.add_argument("--min-sales", type=int, help="最小月销量")
    parser.add_argument("--max-sales", type=int, help="最大月销量")
    parser.add_argument("--format", type=str, default="excel", choices=["excel", "csv", "json"], help="导出格式")
    parser.add_argument("--output", type=str, help="输出文件名")
    parser.add_argument("--headless", action="store_true", help="无头模式（不显示浏览器）")
    
    args = parser.parse_args()
    
    # 验证配置
    is_valid, error_msg = Config.validate()
    if not is_valid:
        logger.error(error_msg)
        print(f"错误: {error_msg}")
        print("请先配置 .env 文件，参考 .env.example")
        sys.exit(1)
    
    # 创建选品工具实例
    selector = ProductSelector(headless=args.headless)
    
    try:
        # 执行选品
        products = selector.select_products(
            shop_name=args.shop,
            target_month=args.month,
            min_sales=args.min_sales,
            max_sales=args.max_sales
        )
        
        if products:
            # 导出结果
            filepath = selector.export_results(products, args.output, args.format)
            print(f"\n成功！数据已导出到: {filepath}")
            print(f"共找到 {len(products)} 个符合条件的产品")
        else:
            print("\n未找到符合条件的产品")
            sys.exit(1)
            
    except KeyboardInterrupt:
        logger.info("用户中断操作")
        print("\n操作已取消")
    except Exception as e:
        logger.error(f"程序执行失败: {e}")
        print(f"\n错误: {e}")
        sys.exit(1)
    finally:
        selector.close_browser()


if __name__ == "__main__":
    main()

