"""
配置管理模块
负责加载和管理项目配置
"""
import os
from pathlib import Path
from dotenv import load_dotenv
from typing import Optional

# 加载环境变量
load_dotenv()

# 项目根目录
BASE_DIR = Path(__file__).parent.parent

# 数据目录
DATA_DIR = BASE_DIR / os.getenv("DATA_DIR", "data")
LOG_DIR = BASE_DIR / os.getenv("LOG_DIR", "logs")

# 确保目录存在
DATA_DIR.mkdir(exist_ok=True)
LOG_DIR.mkdir(exist_ok=True)


class Config:
    """配置类，管理所有配置项"""
    
    # 卖家精灵账号信息
    SELLER_SPIRIT_USERNAME: str = os.getenv("SELLER_SPIRIT_USERNAME", "")
    SELLER_SPIRIT_PASSWORD: str = os.getenv("SELLER_SPIRIT_PASSWORD", "")
    
    # 卖家精灵网站URL
    SELLER_SPIRIT_BASE_URL: str = "https://www.sellersprite.com"
    SELLER_SPIRIT_LOGIN_URL: str = "https://www.sellersprite.com/cn/w/user/login"
    SELLER_SPIRIT_SEARCH_URL: str = "https://www.sellersprite.com/search"
    
    # 浏览器配置
    BROWSER_HEADLESS: bool = os.getenv("BROWSER_HEADLESS", "False").lower() == "true"
    BROWSER_TIMEOUT: int = int(os.getenv("BROWSER_TIMEOUT", "30000"))
    BROWSER_TYPE: str = "chromium"  # chromium, firefox, webkit
    
    # 反爬虫配置
    REQUEST_DELAY_MIN: int = int(os.getenv("REQUEST_DELAY_MIN", "2"))
    REQUEST_DELAY_MAX: int = int(os.getenv("REQUEST_DELAY_MAX", "5"))
    USE_PROXY: bool = os.getenv("USE_PROXY", "False").lower() == "true"
    
    # 页面元素选择器（根据卖家精灵实际页面结构调整）
    # 登录页面选择器 - 卖家精灵支持多种登录方式（账号登录、验证码登录、密码登录）
    # 账号/手机号输入框
    SELECTOR_LOGIN_USERNAME: str = 'input[placeholder*="手机号"], input[placeholder*="账号"], input[name="username"], input[name="phone"], input[type="text"]'
    # 密码输入框
    SELECTOR_LOGIN_PASSWORD: str = 'input[type="password"], input[name="password"]'
    # 登录按钮（根据页面显示"立即登录"）
    SELECTOR_LOGIN_BUTTON: str = 'button:has-text("立即登录"), button:has-text("登录"), button[type="submit"], .login-btn'
    # 验证码相关
    SELECTOR_CAPTCHA_IMAGE: str = '.captcha-img, img[alt*="验证码"], img[src*="captcha"]'
    SELECTOR_CAPTCHA_INPUT: str = 'input[placeholder*="验证码"], input[name="captcha"], input[name="code"]'
    # 登录方式切换（如果需要切换到密码登录模式）
    SELECTOR_PASSWORD_LOGIN_TAB: str = 'button:has-text("密码登录"), .tab:has-text("密码登录"), [class*="password-login"]'
    
    # 搜索页面选择器
    SELECTOR_SEARCH_INPUT: str = 'input[type="search"], input[placeholder*="搜索"]'
    SELECTOR_SEARCH_BUTTON: str = 'button[type="submit"], .search-btn'
    
    # 筛选器选择器
    SELECTOR_MONTH_FILTER: str = '.month-filter, select[name="month"]'
    SELECTOR_SALES_MIN_INPUT: str = 'input[name="min_sales"], input[placeholder*="最小销量"]'
    SELECTOR_SALES_MAX_INPUT: str = 'input[name="max_sales"], input[placeholder*="最大销量"]'
    SELECTOR_FILTER_BUTTON: str = '.filter-btn, button[type="submit"]'
    
    # 产品列表选择器
    SELECTOR_PRODUCT_LIST: str = '.product-list, .product-item, tr.product-row'
    SELECTOR_PRODUCT_NAME: str = '.product-name, .name'
    SELECTOR_PRODUCT_SALES: str = '.product-sales, .sales'
    SELECTOR_PRODUCT_PRICE: str = '.product-price, .price'
    
    # 数据存储配置
    DEFAULT_EXPORT_FORMAT: str = "excel"  # excel, csv, json
    
    @classmethod
    def validate(cls) -> tuple[bool, Optional[str]]:
        """
        验证配置是否完整
        
        Returns:
            tuple[bool, Optional[str]]: (是否有效, 错误信息)
        """
        if not cls.SELLER_SPIRIT_USERNAME:
            return False, "未设置卖家精灵用户名，请在.env文件中配置SELLER_SPIRIT_USERNAME"
        if not cls.SELLER_SPIRIT_PASSWORD:
            return False, "未设置卖家精灵密码，请在.env文件中配置SELLER_SPIRIT_PASSWORD"
        return True, None
    
    @classmethod
    def get_data_dir(cls) -> Path:
        """获取数据目录路径"""
        return DATA_DIR
    
    @classmethod
    def get_log_dir(cls) -> Path:
        """获取日志目录路径"""
        return LOG_DIR

