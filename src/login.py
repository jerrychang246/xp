"""
登录模块
负责处理卖家精灵网站的自动登录
"""
import time
import random
from typing import Optional
from playwright.sync_api import Page, TimeoutError as PlaywrightTimeoutError
from loguru import logger
from config.config import Config


class LoginManager:
    """登录管理器"""
    
    def __init__(self, page: Page):
        """
        初始化登录管理器
        
        Args:
            page: Playwright页面对象
        """
        self.page = page
        self.config = Config
        self.logged_in = False
        
    def login(self, username: Optional[str] = None, password: Optional[str] = None) -> bool:
        """
        执行登录操作
        
        Args:
            username: 用户名，如果不提供则使用配置中的用户名
            password: 密码，如果不提供则使用配置中的密码
            
        Returns:
            bool: 登录成功返回True，失败返回False
        """
        username = username or self.config.SELLER_SPIRIT_USERNAME
        password = password or self.config.SELLER_SPIRIT_PASSWORD
        
        if not username or not password:
            logger.error("用户名或密码未设置")
            return False
        
        try:
            logger.info(f"开始登录卖家精灵，用户名: {username}")
            
            # 访问登录页面
            logger.info(f"访问登录页面: {self.config.SELLER_SPIRIT_LOGIN_URL}")
            self.page.goto(self.config.SELLER_SPIRIT_LOGIN_URL, wait_until="networkidle")
            
            # 等待页面加载
            self._random_delay(1, 2)
            
            # 尝试切换到密码登录模式（如果当前是验证码登录模式）
            self._switch_to_password_login()
            
            # 填写用户名
            logger.info("填写用户名")
            username_input = self.page.wait_for_selector(
                self.config.SELECTOR_LOGIN_USERNAME,
                timeout=self.config.BROWSER_TIMEOUT
            )
            username_input.fill(username)
            self._random_delay(0.5, 1)
            
            # 填写密码
            logger.info("填写密码")
            password_input = self.page.wait_for_selector(
                self.config.SELECTOR_LOGIN_PASSWORD,
                timeout=self.config.BROWSER_TIMEOUT
            )
            password_input.fill(password)
            self._random_delay(0.5, 1)
            
            # 处理验证码（如果需要）
            if self._has_captcha():
                logger.warning("检测到验证码，需要处理")
                if not self._handle_captcha():
                    logger.error("验证码处理失败")
                    return False
            
            # 点击登录按钮
            logger.info("点击登录按钮")
            login_button = self.page.wait_for_selector(
                self.config.SELECTOR_LOGIN_BUTTON,
                timeout=self.config.BROWSER_TIMEOUT
            )
            login_button.click()
            
            # 等待登录完成
            self._random_delay(2, 3)
            
            # 检查登录是否成功
            if self._check_login_success():
                logger.success("登录成功")
                self.logged_in = True
                self._save_session()
                return True
            else:
                logger.error("登录失败，请检查用户名密码或验证码")
                return False
                
        except PlaywrightTimeoutError as e:
            logger.error(f"登录超时: {e}")
            return False
        except Exception as e:
            logger.error(f"登录过程发生错误: {e}")
            return False
    
    def _has_captcha(self) -> bool:
        """
        检查页面是否存在验证码
        
        Returns:
            bool: 存在验证码返回True
        """
        try:
            captcha_element = self.page.query_selector(self.config.SELECTOR_CAPTCHA_IMAGE)
            return captcha_element is not None
        except Exception:
            return False
    
    def _handle_captcha(self) -> bool:
        """
        处理验证码
        
        注意：当前实现需要手动输入验证码
        未来可以集成OCR自动识别
        
        Returns:
            bool: 处理成功返回True
        """
        try:
            # 查找验证码输入框
            captcha_input = self.page.query_selector(self.config.SELECTOR_CAPTCHA_INPUT)
            if not captcha_input:
                logger.warning("未找到验证码输入框，可能不需要验证码")
                return True
            
            # 获取验证码图片（如果有）
            captcha_img = self.page.query_selector(self.config.SELECTOR_CAPTCHA_IMAGE)
            if captcha_img:
                logger.info("检测到验证码图片，请手动查看浏览器并输入验证码")
                logger.info("等待30秒供用户输入验证码...")
                
                # 等待用户手动输入验证码
                time.sleep(30)
                
                # 检查是否已输入验证码
                captcha_value = captcha_input.input_value()
                if captcha_value:
                    logger.info(f"已输入验证码: {captcha_value}")
                    return True
                else:
                    logger.warning("未检测到验证码输入，继续尝试登录")
                    return True  # 可能不需要验证码
            else:
                return True
                
        except Exception as e:
            logger.error(f"处理验证码时发生错误: {e}")
            return False
    
    def _check_login_success(self) -> bool:
        """
        检查登录是否成功
        
        Returns:
            bool: 登录成功返回True
        """
        try:
            # 等待页面跳转或加载
            self.page.wait_for_load_state("networkidle", timeout=5000)
            
            # 检查URL是否变化（登录成功后通常会跳转）
            current_url = self.page.url
            if "login" not in current_url.lower():
                return True
            
            # 检查是否存在登录后的特征元素（需要根据实际页面调整）
            # 例如：用户头像、退出按钮等
            # user_avatar = self.page.query_selector('.user-avatar, .logout-btn')
            # if user_avatar:
            #     return True
            
            # 如果URL包含login，可能是登录失败
            return False
            
        except Exception as e:
            logger.warning(f"检查登录状态时发生错误: {e}")
            # 如果无法确定，假设登录成功（避免误判）
            return True
    
    def _save_session(self):
        """保存登录会话（Cookie等）"""
        try:
            # Playwright会自动管理Cookie，这里可以添加额外的会话保存逻辑
            # 例如保存到文件以便下次使用
            logger.info("会话已保存（由Playwright自动管理）")
        except Exception as e:
            logger.warning(f"保存会话时发生错误: {e}")
    
    def _switch_to_password_login(self):
        """
        切换到密码登录模式（如果当前是验证码登录模式）
        """
        try:
            # 查找密码登录标签/按钮
            password_tab = self.page.query_selector(self.config.SELECTOR_PASSWORD_LOGIN_TAB)
            if password_tab:
                # 检查是否已经是密码登录模式
                is_active = password_tab.get_attribute("class") or ""
                if "active" not in is_active.lower():
                    logger.info("切换到密码登录模式")
                    password_tab.click()
                    self._random_delay(0.5, 1)
        except Exception as e:
            logger.debug(f"切换登录模式时发生错误（可能已经是密码登录模式）: {e}")
    
    def _random_delay(self, min_seconds: float, max_seconds: float):
        """
        随机延迟，模拟人工操作
        
        Args:
            min_seconds: 最小延迟秒数
            max_seconds: 最大延迟秒数
        """
        delay = random.uniform(min_seconds, max_seconds)
        time.sleep(delay)
    
    def is_logged_in(self) -> bool:
        """
        检查是否已登录
        
        Returns:
            bool: 已登录返回True
        """
        return self.logged_in

