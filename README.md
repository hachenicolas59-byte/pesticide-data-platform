# 农药登记数据检索分析平台

55,384 条农药登记数据，支持即时检索、交互式可视化、产品对比、Excel 导入更新。

## 功能

- **数据检索**：关键词搜索 + 多维度筛选（类别/毒性/剂型/企业/日期），支持导出 Excel
- **可视化仪表盘**：7 类图表，支持筛选栏 + 图表点击联动 + 过滤标签
- **产品对比**：单个产品对比 + Excel 批量上传对比
- **数据管理**：上传 Excel 自动识别并导入/更新数据库（合并更新 / 追加导入）

## 一键部署到云端

点击下方按钮，自动部署到 Render.com（免费方案）：

[![Deploy to Render](https://render.com/images/deploy-to-render-button.svg)](https://render.com/deploy?repo=https://github.com/hachenicolas59-byte/pesticide-data-platform)

部署完成后会获得一个公网网址（如 `https://pesticide-data-platform.onrender.com`），任何人都可以访问。

## 本地运行

```bash
pip install -r requirements.txt
python app.py
# 打开 http://localhost:5000
```

## 技术栈

- 后端：Flask + SQLite
- 前端：ECharts 可视化 + jQuery
- 部署：Render.com / 本地桌面应用（PyInstaller + pywebview）

## 数据来源

中国农药信息网（icama.cn）农药登记数据查询系统。
