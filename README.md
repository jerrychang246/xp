# AI自动选品工具

## 项目简介

这是一款基于AI的自动选品工具，能够自动登录卖家精灵网站，搜索指定店铺，并根据月份和月销量要求筛选产品数据。

## 功能特性

1. **自动登录**：支持自动登录卖家精灵网站，可处理验证码
2. **店铺搜索**：根据店铺名称自动搜索目标店铺
3. **智能筛选**：支持按月份和月销量范围筛选产品
4. **数据提取**：自动提取产品信息（产品名、销量、价格等）
5. **数据导出**：支持导出为Excel、CSV等格式

## 技术栈

- **Python 3.9+**
- **Playwright**：浏览器自动化框架
- **pandas**：数据处理和分析
- **openpyxl**：Excel文件操作
- **python-dotenv**：环境变量管理
- **loguru**：日志记录

## 项目结构

```
xp/
├── README.md                 # 项目说明文档
├── requirements.txt          # Python依赖包
├── .gitignore               # Git忽略文件
├── .env.example             # 环境变量示例
├── config/                  # 配置目录
│   └── config.py            # 配置管理模块
├── src/                     # 源代码目录
│   ├── main.py             # 主程序入口
│   ├── login.py            # 登录模块
│   ├── search.py           # 搜索模块
│   ├── filter.py           # 筛选模块
│   ├── extractor.py        # 数据提取模块
│   └── storage.py          # 数据存储模块
├── data/                    # 数据存储目录
└── logs/                    # 日志目录
```

## 安装步骤

### 1. 克隆项目（如果有Git仓库）

```bash
git clone <repository-url>
cd xp
```

### 2. 创建虚拟环境（推荐）

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Linux/Mac
source venv/bin/activate
```

### 3. 安装依赖

```bash
pip install -r requirements.txt
```

### 4. 安装Playwright浏览器

```bash
playwright install chromium
```

### 5. 配置环境变量

复制 `.env.example` 为 `.env`，并填写相关配置：

```bash
cp .env.example .env
```

编辑 `.env` 文件，填入：
- 卖家精灵账号
- 卖家精灵密码
- 其他配置项

## 使用方法

### 基本使用

```python
from src.main import ProductSelector

# 创建选品工具实例
selector = ProductSelector()

# 设置搜索参数
shop_name = "目标店铺名称"
target_month = "2024-01"  # 格式：YYYY-MM
min_sales = 100           # 最小月销量
max_sales = 10000         # 最大月销量

# 执行选品
results = selector.select_products(
    shop_name=shop_name,
    target_month=target_month,
    min_sales=min_sales,
    max_sales=max_sales
)

# 导出数据
selector.export_to_excel(results, "选品结果.xlsx")
```

### 命令行使用

```bash
python src/main.py --shop "店铺名称" --month "2024-01" --min-sales 100 --max-sales 10000
```

## 模块说明

### 1. login.py - 登录模块

**功能**：处理卖家精灵网站的自动登录

**主要方法**：
- `login(username, password)`: 执行登录操作
- `handle_captcha()`: 处理验证码（支持OCR或手动输入）
- `save_session()`: 保存登录会话

**参数说明**：
- `username` (str): 卖家精灵账号
- `password` (str): 卖家精灵密码

**返回值**：
- `bool`: 登录成功返回True，失败返回False

### 2. search.py - 搜索模块

**功能**：在卖家精灵网站搜索指定店铺

**主要方法**：
- `search_shop(shop_name)`: 搜索店铺
- `wait_for_results()`: 等待搜索结果加载

**参数说明**：
- `shop_name` (str): 要搜索的店铺名称

**返回值**：
- `bool`: 搜索成功返回True，失败返回False

### 3. filter.py - 筛选模块

**功能**：根据月份和月销量筛选产品

**主要方法**：
- `set_month_filter(month)`: 设置月份筛选
- `set_sales_filter(min_sales, max_sales)`: 设置销量范围筛选
- `apply_filters()`: 应用所有筛选条件

**参数说明**：
- `month` (str): 目标月份，格式：YYYY-MM
- `min_sales` (int): 最小月销量
- `max_sales` (int): 最大月销量

**返回值**：
- `bool`: 筛选成功返回True，失败返回False

### 4. extractor.py - 数据提取模块

**功能**：从页面提取产品数据

**主要方法**：
- `extract_products()`: 提取产品列表
- `parse_product_info(element)`: 解析单个产品信息

**返回值**：
- `list[dict]`: 产品信息列表，每个产品包含：
  - `product_name` (str): 产品名称
  - `sales` (int): 月销量
  - `price` (float): 价格
  - `month` (str): 月份
  - 其他字段...

### 5. storage.py - 数据存储模块

**功能**：保存和导出产品数据

**主要方法**：
- `save_to_json(data, filename)`: 保存为JSON格式
- `save_to_excel(data, filename)`: 保存为Excel格式
- `save_to_csv(data, filename)`: 保存为CSV格式
- `save_to_database(data)`: 保存到数据库（可选）

**参数说明**：
- `data` (list[dict]): 要保存的产品数据
- `filename` (str): 保存的文件名

## 配置说明

### 环境变量配置（.env文件）

```env
# 卖家精灵账号信息
SELLER_SPIRIT_USERNAME=your_username
SELLER_SPIRIT_PASSWORD=your_password

# 浏览器配置
BROWSER_HEADLESS=False          # 是否无头模式（False显示浏览器窗口）
BROWSER_TIMEOUT=30000          # 页面加载超时时间（毫秒）

# 反爬虫配置
REQUEST_DELAY_MIN=2            # 请求最小延迟（秒）
REQUEST_DELAY_MAX=5            # 请求最大延迟（秒）
USE_PROXY=False                # 是否使用代理

# 数据存储配置
DATA_DIR=./data                # 数据存储目录
LOG_DIR=./logs                 # 日志存储目录
```

### 代码配置（config/config.py）

可以在 `config/config.py` 中修改：
- 选择器路径（如果页面结构变化）
- 默认筛选条件
- 数据提取规则

## 注意事项

1. **反爬虫机制**：
   - 工具已内置反检测机制，但仍需合理控制使用频率
   - 建议设置适当的请求延迟
   - 如遇验证码，可能需要手动处理或使用OCR服务

2. **页面结构变化**：
   - 如果卖家精灵网站更新页面结构，可能需要更新选择器
   - 建议定期检查工具是否正常工作

3. **法律合规**：
   - 请遵守卖家精灵网站的服务条款
   - 不要过度频繁地请求数据
   - 仅用于个人学习和研究目的

4. **错误处理**：
   - 工具已内置完善的错误处理和日志记录
   - 遇到问题时查看 `logs/` 目录下的日志文件

## 常见问题

### Q1: 登录失败怎么办？
A: 检查账号密码是否正确，可能需要处理验证码。查看日志文件了解详细错误信息。

### Q2: 无法找到店铺？
A: 确认店铺名称是否正确，可能需要等待页面加载完成。

### Q3: 数据提取不完整？
A: 可能是页面结构变化，需要更新选择器。查看日志了解具体错误。

### Q4: 运行速度慢？
A: 这是正常的，工具会模拟人工操作速度以避免被封。可以通过调整延迟参数来平衡速度和安全性。

## 测试

### 快速测试

运行简化版测试脚本，自动测试所有基础功能：

```bash
python test_simple.py
```

### 详细测试

运行完整测试脚本（包含交互式测试）：

```bash
python test_modules.py
```

### 测试指南

详细测试说明请查看 [TESTING.md](TESTING.md)

## 开发计划

- [x] 项目框架搭建
- [x] 登录模块开发
- [x] 搜索模块开发
- [x] 筛选模块开发
- [x] 数据提取模块开发
- [x] 数据存储模块开发
- [x] 模块测试脚本
- [ ] 验证码自动识别（OCR集成）
- [ ] 代理池支持
- [ ] 批量店铺处理
- [ ] Web界面开发（可选）

## 更新日志

### v1.0.0 (2024-01-XX)
- 初始版本发布
- 实现基本的登录、搜索、筛选、提取功能
- 支持Excel和CSV导出

## 许可证

本项目仅供学习研究使用，请遵守相关法律法规和网站服务条款。

## 联系方式

如有问题或建议，请提交Issue或联系开发者。

