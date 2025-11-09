# Git 使用指南

## 当前状态

✅ Git仓库已初始化
✅ 初始提交已完成（20个文件，2865行代码）

## 常用Git命令

### 查看状态
```bash
git status          # 查看工作区状态
git log             # 查看提交历史
git log --oneline   # 简洁版提交历史
```

### 添加和提交
```bash
git add .                    # 添加所有更改
git add <文件名>            # 添加特定文件
git commit -m "提交说明"     # 提交更改
```

### 分支操作
```bash
git branch                  # 查看所有分支
git branch <分支名>         # 创建新分支
git checkout <分支名>       # 切换到分支
git checkout -b <分支名>    # 创建并切换到新分支
```

### 远程仓库（如果需要推送到GitHub等）

#### 1. 添加远程仓库
```bash
git remote add origin <仓库URL>
# 例如: git remote add origin https://github.com/username/ai-product-selector.git
```

#### 2. 推送到远程
```bash
git push -u origin master    # 首次推送
git push                     # 后续推送
```

#### 3. 从远程拉取
```bash
git pull origin master       # 拉取最新代码
```

## 注意事项

### 已忽略的文件
以下文件/目录不会被Git跟踪（已在`.gitignore`中配置）：
- `.env` - 环境变量文件（包含敏感信息）
- `__pycache__/` - Python缓存文件
- `data/*.xlsx`, `data/*.csv`, `data/*.json` - 数据文件
- `logs/*.log` - 日志文件
- `venv/` - 虚拟环境

### 提交前检查清单
- [ ] 确保`.env`文件没有被提交（包含账号密码）
- [ ] 确保测试数据文件没有被提交
- [ ] 确保日志文件没有被提交
- [ ] 检查提交的文件是否包含敏感信息

### 提交信息规范
建议使用清晰的提交信息：
- `feat: 添加新功能`
- `fix: 修复bug`
- `docs: 更新文档`
- `refactor: 代码重构`
- `test: 添加测试`

## 示例工作流程

### 日常开发
```bash
# 1. 查看当前状态
git status

# 2. 添加更改
git add .

# 3. 提交更改
git commit -m "feat: 添加登录功能优化"

# 4. 推送到远程（如果有）
git push
```

### 创建功能分支
```bash
# 1. 创建并切换到新分支
git checkout -b feature/new-feature

# 2. 进行开发...

# 3. 提交更改
git add .
git commit -m "feat: 新功能实现"

# 4. 切换回主分支
git checkout master

# 5. 合并分支
git merge feature/new-feature
```

## 如果遇到问题

### 撤销更改
```bash
git checkout -- <文件名>    # 撤销工作区的更改
git reset HEAD <文件名>      # 取消暂存
```

### 查看差异
```bash
git diff                    # 查看工作区差异
git diff --staged           # 查看暂存区差异
```

## 下一步

如果你有GitHub/GitLab等远程仓库，可以：

1. **创建远程仓库**（在GitHub/GitLab上）
2. **添加远程地址**：
   ```bash
   git remote add origin <你的仓库URL>
   ```
3. **推送代码**：
   ```bash
   git push -u origin master
   ```

## 安全提示

⚠️ **重要**：确保以下内容不会被提交到Git：
- 账号密码（`.env`文件）
- API密钥
- 个人敏感信息
- 测试数据中的真实信息

如果意外提交了敏感信息，需要：
1. 立即修改密码/密钥
2. 从Git历史中删除敏感文件（使用`git filter-branch`或`BFG Repo-Cleaner`）

