"""
数据提取模块
负责从页面提取产品数据
"""
import re
from typing import List, Dict, Optional
from playwright.sync_api import Page, ElementHandle
from loguru import logger
from config.config import Config


class DataExtractor:
    """数据提取器"""
    
    def __init__(self, page: Page):
        """
        初始化数据提取器
        
        Args:
            page: Playwright页面对象
        """
        self.page = page
        self.config = Config
        
    def extract_products(self) -> List[Dict]:
        """
        提取产品列表数据
        
        Returns:
            List[Dict]: 产品信息列表，每个产品包含：
                - product_name: 产品名称
                - sales: 月销量
                - price: 价格
                - month: 月份
                - shop_name: 店铺名称
                - 其他字段...
        """
        try:
            logger.info("开始提取产品数据")
            
            # 查找产品列表容器
            product_elements = self.page.query_selector_all(self.config.SELECTOR_PRODUCT_LIST)
            
            if not product_elements:
                logger.warning("未找到产品列表，尝试其他选择器")
                # 尝试其他可能的选择器
                product_elements = self.page.query_selector_all(
                    '.product, .item, tr, .row, [class*="product"], [class*="item"]'
                )
            
            if not product_elements:
                logger.error("无法找到任何产品元素")
                return []
            
            logger.info(f"找到 {len(product_elements)} 个产品元素")
            
            products = []
            for idx, element in enumerate(product_elements):
                try:
                    product_info = self.parse_product_info(element, idx)
                    if product_info:
                        products.append(product_info)
                except Exception as e:
                    logger.warning(f"提取第 {idx+1} 个产品时发生错误: {e}")
                    continue
            
            logger.success(f"成功提取 {len(products)} 个产品数据")
            return products
            
        except Exception as e:
            logger.error(f"提取产品数据时发生错误: {e}")
            return []
    
    def parse_product_info(self, element: ElementHandle, index: int = 0) -> Optional[Dict]:
        """
        解析单个产品信息
        
        Args:
            element: 产品元素
            index: 产品索引
            
        Returns:
            Dict: 产品信息字典，如果解析失败返回None
        """
        try:
            product_info = {
                "index": index + 1,
                "product_name": "",
                "sales": 0,
                "price": 0.0,
                "month": "",
                "shop_name": "",
                "raw_text": ""
            }
            
            # 获取元素的文本内容
            raw_text = element.inner_text()
            product_info["raw_text"] = raw_text.strip()
            
            # 提取产品名称
            product_name = self._extract_product_name(element)
            if product_name:
                product_info["product_name"] = product_name
            
            # 提取销量
            sales = self._extract_sales(element)
            if sales is not None:
                product_info["sales"] = sales
            
            # 提取价格
            price = self._extract_price(element)
            if price is not None:
                product_info["price"] = price
            
            # 提取月份
            month = self._extract_month(element)
            if month:
                product_info["month"] = month
            
            # 提取店铺名称
            shop_name = self._extract_shop_name(element)
            if shop_name:
                product_info["shop_name"] = shop_name
            
            # 如果至少提取到了产品名称，认为提取成功
            if product_info["product_name"]:
                return product_info
            else:
                logger.warning(f"产品 {index+1} 未提取到产品名称，跳过")
                return None
                
        except Exception as e:
            logger.warning(f"解析产品信息时发生错误: {e}")
            return None
    
    def _extract_product_name(self, element: ElementHandle) -> Optional[str]:
        """
        提取产品名称
        
        Args:
            element: 产品元素
            
        Returns:
            str: 产品名称，如果未找到返回None
        """
        try:
            # 尝试使用配置的选择器
            name_element = element.query_selector(self.config.SELECTOR_PRODUCT_NAME)
            if name_element:
                return name_element.inner_text().strip()
            
            # 尝试其他可能的选择器
            for selector in ['.name', '.title', 'h3', 'h4', 'a', '[class*="name"]', '[class*="title"]']:
                name_element = element.query_selector(selector)
                if name_element:
                    text = name_element.inner_text().strip()
                    if text:
                        return text
            
            # 如果都找不到，返回元素的第一行文本
            text = element.inner_text().strip()
            if text:
                lines = text.split('\n')
                if lines:
                    return lines[0].strip()
            
            return None
            
        except Exception as e:
            logger.warning(f"提取产品名称时发生错误: {e}")
            return None
    
    def _extract_sales(self, element: ElementHandle) -> Optional[int]:
        """
        提取月销量
        
        Args:
            element: 产品元素
            
        Returns:
            int: 月销量，如果未找到返回None
        """
        try:
            # 尝试使用配置的选择器
            sales_element = element.query_selector(self.config.SELECTOR_PRODUCT_SALES)
            if sales_element:
                sales_text = sales_element.inner_text().strip()
                return self._parse_number(sales_text)
            
            # 尝试其他可能的选择器
            for selector in ['.sales', '[class*="sales"]', '[class*="销量"]']:
                sales_element = element.query_selector(selector)
                if sales_element:
                    sales_text = sales_element.inner_text().strip()
                    sales = self._parse_number(sales_text)
                    if sales is not None:
                        return sales
            
            # 从整个元素文本中查找数字（可能是销量）
            text = element.inner_text()
            # 查找包含"销量"、"sales"等关键词的数字
            patterns = [
                r'销量[：:]\s*(\d+)',
                r'sales[：:]\s*(\d+)',
                r'月销[：:]\s*(\d+)',
            ]
            for pattern in patterns:
                match = re.search(pattern, text, re.IGNORECASE)
                if match:
                    return int(match.group(1))
            
            return None
            
        except Exception as e:
            logger.warning(f"提取销量时发生错误: {e}")
            return None
    
    def _extract_price(self, element: ElementHandle) -> Optional[float]:
        """
        提取价格
        
        Args:
            element: 产品元素
            
        Returns:
            float: 价格，如果未找到返回None
        """
        try:
            # 尝试使用配置的选择器
            price_element = element.query_selector(self.config.SELECTOR_PRODUCT_PRICE)
            if price_element:
                price_text = price_element.inner_text().strip()
                return self._parse_price(price_text)
            
            # 尝试其他可能的选择器
            for selector in ['.price', '[class*="price"]', '[class*="价格"]']:
                price_element = element.query_selector(selector)
                if price_element:
                    price_text = price_element.inner_text().strip()
                    price = self._parse_price(price_text)
                    if price is not None:
                        return price
            
            # 从整个元素文本中查找价格格式（如 $19.99, ¥100, 100元）
            text = element.inner_text()
            patterns = [
                r'[¥$]\s*(\d+\.?\d*)',
                r'(\d+\.?\d*)\s*元',
                r'价格[：:]\s*(\d+\.?\d*)',
            ]
            for pattern in patterns:
                match = re.search(pattern, text)
                if match:
                    return float(match.group(1))
            
            return None
            
        except Exception as e:
            logger.warning(f"提取价格时发生错误: {e}")
            return None
    
    def _extract_month(self, element: ElementHandle) -> Optional[str]:
        """
        提取月份
        
        Args:
            element: 产品元素
            
        Returns:
            str: 月份，如果未找到返回None
        """
        try:
            text = element.inner_text()
            # 查找月份格式：YYYY-MM, YYYY年MM月等
            patterns = [
                r'(\d{4}-\d{2})',
                r'(\d{4})年(\d{2})月',
            ]
            for pattern in patterns:
                match = re.search(pattern, text)
                if match:
                    if len(match.groups()) == 2:
                        return f"{match.group(1)}-{match.group(2).zfill(2)}"
                    else:
                        return match.group(1)
            return None
            
        except Exception as e:
            logger.warning(f"提取月份时发生错误: {e}")
            return None
    
    def _extract_shop_name(self, element: ElementHandle) -> Optional[str]:
        """
        提取店铺名称
        
        Args:
            element: 产品元素
            
        Returns:
            str: 店铺名称，如果未找到返回None
        """
        try:
            # 尝试查找店铺名称相关的元素
            for selector in ['.shop', '.shop-name', '[class*="shop"]']:
                shop_element = element.query_selector(selector)
                if shop_element:
                    return shop_element.inner_text().strip()
            return None
            
        except Exception as e:
            logger.warning(f"提取店铺名称时发生错误: {e}")
            return None
    
    def _parse_number(self, text: str) -> Optional[int]:
        """
        从文本中解析数字
        
        Args:
            text: 包含数字的文本
            
        Returns:
            int: 解析出的数字，如果失败返回None
        """
        try:
            # 移除所有非数字字符（除了小数点）
            numbers = re.findall(r'\d+', text.replace(',', ''))
            if numbers:
                return int(numbers[0])
            return None
        except Exception:
            return None
    
    def _parse_price(self, text: str) -> Optional[float]:
        """
        从文本中解析价格
        
        Args:
            text: 包含价格的文本
            
        Returns:
            float: 解析出的价格，如果失败返回None
        """
        try:
            # 查找价格格式
            match = re.search(r'(\d+\.?\d*)', text.replace(',', ''))
            if match:
                return float(match.group(1))
            return None
        except Exception:
            return None

