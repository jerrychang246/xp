"""
搜索模块
负责在卖家精灵网站搜索指定店铺
"""
import time
import random
from typing import Optional
from playwright.sync_api import Page, TimeoutError as PlaywrightTimeoutError
from loguru import logger
from config.config import Config


class SearchManager:
    """搜索管理器"""
    
    def __init__(self, page: Page):
        """
        初始化搜索管理器
        
        Args:
            page: Playwright页面对象
        """
        self.page = page
        self.config = Config
        
    def search_shop(self, shop_name: str) -> bool:
        """
        搜索指定店铺
        
        Args:
            shop_name: 店铺名称
            
        Returns:
            bool: 搜索成功返回True，失败返回False
        """
        if not shop_name:
            logger.error("店铺名称不能为空")
            return False
        
        try:
            logger.info(f"开始搜索店铺: {shop_name}")
            
            # 查找搜索输入框
            logger.info("查找搜索输入框")
            search_input = self.page.wait_for_selector(
                self.config.SELECTOR_SEARCH_INPUT,
                timeout=self.config.BROWSER_TIMEOUT
            )
            
            # 清空输入框并输入店铺名称
            search_input.clear()
            self._random_delay(0.3, 0.5)
            search_input.fill(shop_name)
            self._random_delay(0.5, 1)
            
            # 点击搜索按钮或按回车
            search_button = self.page.query_selector(self.config.SELECTOR_SEARCH_BUTTON)
            if search_button:
                logger.info("点击搜索按钮")
                search_button.click()
            else:
                logger.info("按回车键搜索")
                search_input.press("Enter")
            
            # 等待搜索结果加载
            logger.info("等待搜索结果加载")
            self._random_delay(2, 3)
            
            # 检查搜索结果是否加载成功
            if self._wait_for_results():
                logger.success(f"成功搜索到店铺: {shop_name}")
                return True
            else:
                logger.warning(f"未找到店铺或搜索结果未加载: {shop_name}")
                return False
                
        except PlaywrightTimeoutError as e:
            logger.error(f"搜索超时: {e}")
            return False
        except Exception as e:
            logger.error(f"搜索过程发生错误: {e}")
            return False
    
    def _wait_for_results(self, timeout: int = 10000) -> bool:
        """
        等待搜索结果加载完成
        
        Args:
            timeout: 超时时间（毫秒）
            
        Returns:
            bool: 结果加载成功返回True
        """
        try:
            # 等待页面加载完成
            self.page.wait_for_load_state("networkidle", timeout=timeout)
            
            # 检查是否存在产品列表或搜索结果
            # 这里需要根据实际页面结构调整选择器
            product_list = self.page.query_selector(self.config.SELECTOR_PRODUCT_LIST)
            if product_list:
                logger.info("检测到产品列表，搜索结果已加载")
                return True
            
            # 如果没有找到产品列表，可能还在加载或没有结果
            logger.warning("未检测到产品列表，可能还在加载或没有搜索结果")
            return False
            
        except Exception as e:
            logger.warning(f"等待搜索结果时发生错误: {e}")
            return False
    
    def _random_delay(self, min_seconds: float, max_seconds: float):
        """
        随机延迟，模拟人工操作
        
        Args:
            min_seconds: 最小延迟秒数
            max_seconds: 最大延迟秒数
        """
        delay = random.uniform(min_seconds, max_seconds)
        time.sleep(delay)
    
    def navigate_to_shop_page(self, shop_name: str) -> bool:
        """
        导航到店铺页面（如果搜索结果中有店铺链接）
        
        Args:
            shop_name: 店铺名称
            
        Returns:
            bool: 导航成功返回True
        """
        try:
            # 查找店铺链接（需要根据实际页面结构调整）
            shop_link_selector = f'a:has-text("{shop_name}"), .shop-link:has-text("{shop_name}")'
            shop_link = self.page.query_selector(shop_link_selector)
            
            if shop_link:
                logger.info(f"点击店铺链接: {shop_name}")
                shop_link.click()
                self._random_delay(2, 3)
                self.page.wait_for_load_state("networkidle")
                return True
            else:
                logger.warning(f"未找到店铺链接: {shop_name}")
                return False
                
        except Exception as e:
            logger.error(f"导航到店铺页面时发生错误: {e}")
            return False

