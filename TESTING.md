# 模块测试指南

本指南将帮助你逐个测试各个模块，确保它们能正常运行。

## 快速测试（推荐）

运行简化版测试脚本，自动测试所有基础功能：

```bash
python test_simple.py
```

这个脚本会测试：
- ✅ 配置模块
- ✅ 所有模块的导入
- ✅ 数据存储模块（JSON/CSV/Excel导出）
- ✅ 浏览器启动

## 详细测试

如果你想进行更详细的测试（包括交互式测试），可以运行：

```bash
python test_modules.py
```

这个脚本会测试：
1. 配置模块
2. 模块导入
3. 数据存储模块
4. 浏览器启动
5. 模块初始化（需要交互确认）
6. 主类测试（需要交互确认）

## 手动测试各个模块

### 1. 测试配置模块

```python
from config.config import Config

# 检查配置
print(f"数据目录: {Config.get_data_dir()}")
print(f"日志目录: {Config.get_log_dir()}")

# 验证配置
is_valid, error_msg = Config.validate()
if is_valid:
    print("配置验证通过")
else:
    print(f"配置错误: {error_msg}")
```

### 2. 测试数据存储模块

```python
from src.storage import DataStorage

storage = DataStorage()

# 测试数据
test_data = [
    {"product_name": "测试产品1", "sales": 500, "price": 29.99},
    {"product_name": "测试产品2", "sales": 1000, "price": 39.99},
]

# 测试保存
storage.save_to_json(test_data, "test.json")
storage.save_to_csv(test_data, "test.csv")
storage.save_to_excel(test_data, "test.xlsx")

# 测试筛选
filtered = storage.filter_data(test_data, min_sales=600)
print(f"筛选结果: {len(filtered)} 条")
```

### 3. 测试浏览器启动

```python
from playwright.sync_api import sync_playwright

playwright = sync_playwright().start()
browser = playwright.chromium.launch(headless=False)
page = browser.new_page()
page.goto("https://www.baidu.com")
print("浏览器测试成功！")
browser.close()
playwright.stop()
```

### 4. 测试登录模块

```python
from playwright.sync_api import sync_playwright
from src.login import LoginManager

playwright = sync_playwright().start()
browser = playwright.chromium.launch(headless=False)
page = browser.new_page()

# 创建登录管理器
login_manager = LoginManager(page)

# 测试登录（需要先配置.env文件）
# login_manager.login()

browser.close()
playwright.stop()
```

### 5. 测试搜索模块

```python
from playwright.sync_api import sync_playwright
from src.search import SearchManager

playwright = sync_playwright().start()
browser = playwright.chromium.launch(headless=False)
page = browser.new_page()

# 创建搜索管理器
search_manager = SearchManager(page)

# 测试搜索（需要先登录并访问搜索页面）
# search_manager.search_shop("店铺名称")

browser.close()
playwright.stop()
```

### 6. 测试筛选模块

```python
from playwright.sync_api import sync_playwright
from src.filter import FilterManager

playwright = sync_playwright().start()
browser = playwright.chromium.launch(headless=False)
page = browser.new_page()

# 创建筛选管理器
filter_manager = FilterManager(page)

# 测试筛选（需要先访问产品列表页面）
# filter_manager.set_month_filter("2024-01")
# filter_manager.set_sales_filter(min_sales=100, max_sales=1000)
# filter_manager.apply_filters()

browser.close()
playwright.stop()
```

### 7. 测试数据提取模块

```python
from playwright.sync_api import sync_playwright
from src.extractor import DataExtractor

playwright = sync_playwright().start()
browser = playwright.chromium.launch(headless=False)
page = browser.new_page()

# 创建提取器
extractor = DataExtractor(page)

# 访问包含产品列表的页面
# page.goto("产品列表页面URL")

# 提取产品数据
# products = extractor.extract_products()
# print(f"提取到 {len(products)} 个产品")

browser.close()
playwright.stop()
```

### 8. 测试完整流程

```python
from src.main import ProductSelector

# 创建选品工具
selector = ProductSelector(headless=False)

try:
    # 执行选品（需要先配置.env文件）
    # products = selector.select_products(
    #     shop_name="店铺名称",
    #     target_month="2024-01",
    #     min_sales=100,
    #     max_sales=10000
    # )
    
    # 导出结果
    # selector.export_results(products, "结果.xlsx")
    pass
finally:
    selector.close_browser()
```

## 测试检查清单

在测试之前，确保：

- [ ] 已安装所有依赖：`pip install -r requirements.txt`
- [ ] 已安装Playwright浏览器：`playwright install chromium`
- [ ] 已创建`.env`文件并配置账号信息（参考`.env.example`）
- [ ] 已检查`config/config.py`中的页面选择器是否正确

## 常见问题

### Q: 测试时提示"未设置卖家精灵用户名"
A: 需要在`.env`文件中配置`SELLER_SPIRIT_USERNAME`和`SELLER_SPIRIT_PASSWORD`

### Q: 浏览器启动失败
A: 确保已运行`playwright install chromium`安装浏览器

### Q: 模块导入失败
A: 检查Python路径，确保在项目根目录运行测试

### Q: 数据保存失败
A: 检查`data/`目录是否存在且有写入权限

## 测试结果说明

- `[OK]` 或 `[PASS]`: 测试通过
- `[WARN]`: 警告，功能可用但可能有配置问题
- `[FAIL]`: 测试失败，需要检查错误信息

## 下一步

测试通过后，你可以：

1. 配置`.env`文件，填入真实的卖家精灵账号
2. 根据实际页面结构调整`config/config.py`中的选择器
3. 运行`example.py`进行实际测试
4. 查看`logs/`目录下的日志文件了解运行详情

