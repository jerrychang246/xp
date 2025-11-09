"""
筛选模块
负责根据月份和月销量筛选产品
"""
import time
import random
from typing import Optional
from playwright.sync_api import Page, TimeoutError as PlaywrightTimeoutError
from loguru import logger
from config.config import Config


class FilterManager:
    """筛选管理器"""
    
    def __init__(self, page: Page):
        """
        初始化筛选管理器
        
        Args:
            page: Playwright页面对象
        """
        self.page = page
        self.config = Config
        self.current_month: Optional[str] = None
        self.min_sales: Optional[int] = None
        self.max_sales: Optional[int] = None
        
    def set_month_filter(self, month: str) -> bool:
        """
        设置月份筛选
        
        Args:
            month: 目标月份，格式：YYYY-MM 或 YYYY年MM月
            
        Returns:
            bool: 设置成功返回True
        """
        try:
            logger.info(f"设置月份筛选: {month}")
            
            # 查找月份选择器
            month_filter = self.page.query_selector(self.config.SELECTOR_MONTH_FILTER)
            if not month_filter:
                logger.warning("未找到月份筛选器，可能页面结构不同")
                # 尝试其他可能的选择器
                month_filter = self.page.query_selector('select, .month-select, [name*="month"]')
            
            if month_filter:
                # 如果是select下拉框
                if month_filter.tag_name.lower() == 'select':
                    # 格式化月份值（根据实际页面格式调整）
                    month_value = self._format_month_for_select(month)
                    month_filter.select_option(month_value)
                    logger.info(f"已选择月份: {month_value}")
                else:
                    # 如果是其他类型的输入框
                    month_filter.fill(month)
                    logger.info(f"已输入月份: {month}")
                
                self.current_month = month
                self._random_delay(0.5, 1)
                return True
            else:
                logger.error("无法找到月份筛选器")
                return False
                
        except Exception as e:
            logger.error(f"设置月份筛选时发生错误: {e}")
            return False
    
    def set_sales_filter(self, min_sales: Optional[int] = None, max_sales: Optional[int] = None) -> bool:
        """
        设置销量范围筛选
        
        Args:
            min_sales: 最小月销量
            max_sales: 最大月销量
            
        Returns:
            bool: 设置成功返回True
        """
        try:
            logger.info(f"设置销量筛选: 最小={min_sales}, 最大={max_sales}")
            
            success = True
            
            # 设置最小销量
            if min_sales is not None:
                min_input = self.page.query_selector(self.config.SELECTOR_SALES_MIN_INPUT)
                if not min_input:
                    # 尝试其他可能的选择器
                    min_input = self.page.query_selector('input[placeholder*="最小"], input[placeholder*="销量"]')
                
                if min_input:
                    min_input.clear()
                    min_input.fill(str(min_sales))
                    self.min_sales = min_sales
                    self._random_delay(0.3, 0.5)
                    logger.info(f"已设置最小销量: {min_sales}")
                else:
                    logger.warning("未找到最小销量输入框")
                    success = False
            
            # 设置最大销量
            if max_sales is not None:
                max_input = self.page.query_selector(self.config.SELECTOR_SALES_MAX_INPUT)
                if not max_input:
                    # 尝试其他可能的选择器
                    max_input = self.page.query_selector('input[placeholder*="最大"], input[placeholder*="销量"]')
                
                if max_input:
                    max_input.clear()
                    max_input.fill(str(max_sales))
                    self.max_sales = max_sales
                    self._random_delay(0.3, 0.5)
                    logger.info(f"已设置最大销量: {max_sales}")
                else:
                    logger.warning("未找到最大销量输入框")
                    success = False
            
            return success
                
        except Exception as e:
            logger.error(f"设置销量筛选时发生错误: {e}")
            return False
    
    def apply_filters(self) -> bool:
        """
        应用所有筛选条件
        
        Returns:
            bool: 应用成功返回True
        """
        try:
            logger.info("应用筛选条件")
            
            # 查找筛选按钮
            filter_button = self.page.query_selector(self.config.SELECTOR_FILTER_BUTTON)
            if not filter_button:
                # 尝试其他可能的选择器
                filter_button = self.page.query_selector(
                    'button:has-text("筛选"), button:has-text("搜索"), button:has-text("查询"), button[type="submit"]'
                )
            
            if filter_button:
                filter_button.click()
                logger.info("已点击筛选按钮")
                self._random_delay(2, 3)
                
                # 等待筛选结果加载
                self.page.wait_for_load_state("networkidle", timeout=self.config.BROWSER_TIMEOUT)
                logger.success("筛选条件已应用")
                return True
            else:
                logger.warning("未找到筛选按钮，可能筛选条件会自动应用")
                # 如果没有筛选按钮，可能筛选是自动应用的
                self._random_delay(1, 2)
                return True
                
        except Exception as e:
            logger.error(f"应用筛选条件时发生错误: {e}")
            return False
    
    def _format_month_for_select(self, month: str) -> str:
        """
        格式化月份值，用于select下拉框
        
        Args:
            month: 月份字符串，格式：YYYY-MM
            
        Returns:
            str: 格式化后的月份值
        """
        # 根据实际页面的月份格式调整
        # 例如：可能是 "2024-01", "2024年01月", "202401" 等
        if "-" in month:
            year, month_num = month.split("-")
            # 返回可能的格式
            return month  # 默认返回原格式，可根据实际情况调整
        return month
    
    def _random_delay(self, min_seconds: float, max_seconds: float):
        """
        随机延迟，模拟人工操作
        
        Args:
            min_seconds: 最小延迟秒数
            max_seconds: 最大延迟秒数
        """
        delay = random.uniform(min_seconds, max_seconds)
        time.sleep(delay)
    
    def get_current_filters(self) -> dict:
        """
        获取当前筛选条件
        
        Returns:
            dict: 包含当前筛选条件的字典
        """
        return {
            "month": self.current_month,
            "min_sales": self.min_sales,
            "max_sales": self.max_sales
        }

