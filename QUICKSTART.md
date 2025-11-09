# 快速开始指南

## 第一步：安装依赖

```bash
# 安装Python依赖包
pip install -r requirements.txt

# 安装Playwright浏览器
playwright install chromium
```

## 第二步：配置环境变量

1. 复制环境变量示例文件：
```bash
# Windows PowerShell
Copy-Item .env.example .env

# Linux/Mac
cp .env.example .env
```

2. 编辑 `.env` 文件，填入你的卖家精灵账号信息：
```env
SELLER_SPIRIT_USERNAME=你的用户名
SELLER_SPIRIT_PASSWORD=你的密码
```

## 第三步：运行程序

### 方式1：使用命令行

```bash
python src/main.py --shop "店铺名称" --month "2024-01" --min-sales 100 --max-sales 10000
```

参数说明：
- `--shop`: 店铺名称（必需）
- `--month`: 目标月份，格式：YYYY-MM（可选）
- `--min-sales`: 最小月销量（可选）
- `--max-sales`: 最大月销量（可选）
- `--format`: 导出格式，可选：excel, csv, json（默认：excel）
- `--output`: 输出文件名（可选，默认自动生成）
- `--headless`: 无头模式，不显示浏览器窗口

### 方式2：使用Python脚本

编辑 `example.py` 文件，修改以下参数：
```python
shop_name = "目标店铺名称"
target_month = "2024-01"
min_sales = 100
max_sales = 10000
```

然后运行：
```bash
python example.py
```

## 注意事项

1. **首次运行**：程序会打开浏览器窗口，你可以看到整个操作过程
2. **验证码处理**：如果遇到验证码，程序会等待30秒供你手动输入
3. **页面选择器**：如果页面结构不同，可能需要修改 `config/config.py` 中的选择器
4. **数据导出**：结果会保存在 `data/` 目录下

## 常见问题

### Q: 登录失败怎么办？
A: 检查 `.env` 文件中的用户名和密码是否正确，或者查看 `logs/` 目录下的日志文件了解详细错误。

### Q: 找不到页面元素？
A: 卖家精灵的页面结构可能已经更新，需要：
1. 打开浏览器开发者工具（F12）
2. 找到对应的元素
3. 更新 `config/config.py` 中对应的选择器

### Q: 如何调试？
A: 设置 `headless=False`，这样可以看到浏览器操作过程，便于发现问题。

## 下一步

- 查看 `README.md` 了解详细功能说明
- 查看 `config/config.py` 了解配置选项
- 查看各模块源码了解实现细节

