# 📈 如意金股（RuyiDailyStockAnalysis）

[![GitHub stars](https://img.shields.io/github/stars/manman-linlin/RuyiDailyStockAnalysis?style=social)](https://github.com/manman-linlin/RuyiDailyStockAnalysis)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)

> AI 驱动的 A股 / 港股 / 美股智能股票分析系统 —— 输入自选股，每天自动出决策报告。

<p align="center">
  <img src="docs/assets/homepage-dashboard.png" alt="Web 工作台首页" width="720">
</p>

<p align="center">
  <img src="docs/assets/homepage-analysis.png" alt="股票分析决策报告" width="720">
</p>

## 这是什么

一个跑在本地的 AI 量化工具。配置好模型和自选股之后，它每天自动拉行情、读新闻、跑大模型分析，然后给你每只股票出一份决策报告——包含操作建议、趋势判断、风险提示和关键价位，最后推送到微信/飞书/Telegram/邮件。

同时带一个 Web 工作台，可以手动搜股、看历史报告、跑策略问股、管理自选池。

## 能做什么

- **每日自动分析**：定时拉取自选股行情 + 新闻，大模型出决策报告
- **多市场覆盖**：A 股、港股、美股、日股、韩股、台股
- **Web 工作台**：手动分析、历史报告、Agent 策略问股、回测、持仓管理
- **多渠道推送**：企业微信、飞书、钉钉、Telegram、Discord、Slack、邮件
- **多种运行方式**：本地 Python、Docker、GitHub Actions（零成本云端定时）

## 快速开始

```bash
# 克隆
git clone https://github.com/manman-linlin/RuyiDailyStockAnalysis.git
cd RuyiDailyStockAnalysis

# 安装依赖
pip install -r requirements.txt

# 配置（填写 LLM API Key + 自选股列表）
cp .env.example .env
vim .env

# 跑一次
python main.py --stocks 600519,000858,AAPL

# 启动 Web 工作台
python main.py --serve-only
# 浏览器打开 http://127.0.0.1:8000
```

详细配置（通知渠道、数据源、Docker、GitHub Actions）见 [完整指南](docs/full-guide.md)。

## 项目结构

```
RuyiDailyStockAnalysis/
├── main.py              # 主入口
├── server.py            # FastAPI 服务
├── src/                 # 核心逻辑：分析编排、报告生成、数据访问
├── data_provider/       # 多数据源适配（AkShare/Tushare/YFinance/...）
├── api/                 # REST API
├── bot/                 # 通知推送（微信/飞书/Telegram/...）
├── apps/dsa-web/        # React Web 前端
├── apps/dsa-desktop/    # Electron 桌面端
├── strategies/          # Agent 策略文件
├── docs/                # 文档
└── tests/               # 测试
```

## 技术栈

| 层 | 技术 |
|---|---|
| 后端 | Python 3.10+ / FastAPI |
| 前端 | React + TypeScript + Tailwind CSS + Vite |
| 桌面 | Electron |
| AI 模型 | OpenAI 兼容 / Gemini / Claude / DeepSeek / 通义千问 / Ollama |
| 数据源 | AkShare / Tushare / Baostock / YFinance / Longbridge / TickFlow |
| 部署 | Docker / GitHub Actions |

## 致谢

本项目基于开源项目 [daily_stock_analysis](https://github.com/ZhuLinsen/daily_stock_analysis) 二次开发，感谢原作者 ZhuLinsen 的杰出工作。

## License

[MIT](LICENSE)

---

> ⚠️ 免责声明：本项目仅供学习研究使用，不构成任何投资建议。股市有风险，投资需谨慎。
