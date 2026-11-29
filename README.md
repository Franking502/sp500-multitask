# 项目说明
## 各部分说明
- 0_DataPreprocessing 数据预处理
- 1_TimeSerialAnalyze 时间序列分析
- 2_RiseFallForecast 涨跌预测
- 3_TradingStrategy_Backtesting 交易策略与回测
- 4_Long-termBenefits 长期收益
- 5_VolatilityModelingAndForecasting 波动率建模与预测


## 一、仓库与环境搭建

**仓库结构**：

```
sp500-multitask/
├─main.py
├─data
├─reports
│  ├─0_DataPreprocessing
│  ├─1_TimeSerialAnalyze
│  ├─2_RiseFallForecast
│  ├─3_TradingStrategy_Backtesting
|  ├─4_Long-termBenefits
│  └─5_VolatilityModelingAndForecasting
└─src
    ├─0_DataPreprocessing
    ├─1_TimeSerialAnalyze
    ├─2_RiseFallForecast
    ├─3_TradingStrategy_Backtesting
    ├─4_Long-termBenefits
    └─5_VolatilityModelingAndForecasting
```

### 环境准备

```powershell
uv sync
```

首次运行会创建 `.venv`、准备 Python 3.13 并安装全部依赖。之后可以：

- 直接使用 `uv run python ...`（推荐，不需要激活环境）；
- 或先激活虚拟环境：

```powershell
.\.venv\Scripts\Activate.ps1
python ...
```

### 一键运行（推荐）

根目录的 `main.py` 会按顺序调用 1–5 模块，并汇总结果：

```powershell
# 运行全部模块（约 3 分钟，模块 4 的 RL 训练最慢）
uv run python main.py

# 跳过模块 4
uv run python main.py --skip-heavy

# 只运行指定模块
uv run python main.py --modules 1 2 3

# 模块 1 评估 20 日
uv run python main.py --modules 1 --horizon 20

# 显示子进程完整输出
uv run python main.py --modules 4 --verbose
```

- 模块 3 依赖模块 2 的 `reports/2_RiseFallForecast/signals/test_signals.csv`，缺失时会自动补跑模块 2；
- 模块 4 包含 Q-Learning / PPO 训练，结果有随机性，耗时约 2 分钟；
- 运行汇总写入 `reports/run_summary.md`。

### 模块 0：数据预处理与特征工程

```powershell
# 清洗、划分、生成 5 张 EDA 图并导出 sp500_clean.csv
uv run python src/0_DataPreprocessing/DataPreprocessing.py

# 只做清洗和划分，不画图、不导出
uv run python src/0_DataPreprocessing/DataPreprocessing.py --no-eda --no-export

# 自定义输入、图片目录、清洗数据目录
uv run python src/0_DataPreprocessing/DataPreprocessing.py --csv data/SP500_daily.csv --outcome src/0_DataPreprocessing/Outcome --processed data/processed

# 生成特征表 sp500_features.csv
uv run python src/0_DataPreprocessing/DataDescription.py

# 只打印特征，不写文件
uv run python src/0_DataPreprocessing/DataDescription.py --no-save
```

输出：

- `data/processed/sp500_clean.csv`
- `data/processed/sp500_features.csv`
- `src/0_DataPreprocessing/Outcome/*.png`

### 模块 1：时间序列分析

```powershell
# 5 日、测试集：写 metrics.json
uv run python src/1_TimeSerialAnalyze/EvaluateForecastMetrics.py --horizon 5 --split test --output reports/1_TimeSerialAnalyze/metrics.json

# 20 日（较慢）
uv run python src/1_TimeSerialAnalyze/EvaluateForecastMetrics.py --horizon 20 --split test --output reports/1_TimeSerialAnalyze/metrics_20d.json

# 验证集
uv run python src/1_TimeSerialAnalyze/EvaluateForecastMetrics.py --horizon 5 --split val --output reports/1_TimeSerialAnalyze/metrics_val.json

# Naive / LSTM 的百分比误差
uv run python src/1_TimeSerialAnalyze/EvaluatePercentageErrors.py

# 课堂指定窗口预测：截止日 开始日 结束日
uv run python src/1_TimeSerialAnalyze/ClassroomForecast.py 2026-11-13 2026-11-16 2026-11-20

# 日期对齐回归测试
uv run python -m unittest discover -s src/1_TimeSerialAnalyze/tests -v
```

输出：

- `reports/1_TimeSerialAnalyze/metrics*.json`
- `reports/1_TimeSerialAnalyze/test_percentage_errors.json`
- `reports/1_TimeSerialAnalyze/forecast_window.csv`

Notebook：

```powershell
uv run jupyter lab src/1_TimeSerialAnalyze/TimeSeriesAnalysis.ipynb
```

### 模块 2：涨跌预测

```powershell
# 默认读取 data/processed/sp500_features.csv，写入 reports/2_RiseFallForecast/
uv run python src/2_RiseFallForecast/RiseFallForecast.py

# 自定义输入和输出目录
uv run python src/2_RiseFallForecast/RiseFallForecast.py --input data/processed/sp500_features.csv --output-dir reports/2_RiseFallForecast
```

输出：

- `reports/2_RiseFallForecast/metrics/test_metrics.csv`
- `reports/2_RiseFallForecast/signals/test_signals.csv`
- `reports/2_RiseFallForecast/figures/`

Notebook 使用相对路径，需要从模块目录启动：

```powershell
cd src/2_RiseFallForecast
uv run jupyter lab rise_fall_forecast.ipynb
cd ..\..
```

### 模块 3：交易策略回测

先运行模块 2，确保信号文件存在。

```powershell
# 指标、持仓、交易明细
uv run python src/3_TradingStrategy_Backtesting/EvaluateStrategyMetrics.py

# 回测配图
uv run python src/3_TradingStrategy_Backtesting/PlotPresentationFigures.py

# 自定义输出目录
uv run python src/3_TradingStrategy_Backtesting/EvaluateStrategyMetrics.py --output-dir reports/3_TradingStrategy_Backtesting
uv run python src/3_TradingStrategy_Backtesting/PlotPresentationFigures.py --output-dir reports/3_TradingStrategy_Backtesting
```

输出：

- `reports/3_TradingStrategy_Backtesting/metrics/test_metrics.json`
- `reports/3_TradingStrategy_Backtesting/positions/*.csv`
- `reports/3_TradingStrategy_Backtesting/*.png`

### 模块 4：长期收益（Q-Learning + PPO）

推荐直接用统一入口，它会自动进入模块目录，避免相对路径问题：

```powershell
uv run python main.py --modules 4
```

也可以手动进入模块目录运行：

```powershell
Push-Location src/4_Long_termBenefits
uv run python run.py
Pop-Location
```

`run.py` 的 `OUT_DIR` 是相对路径 `../../reports/4_Long-termBenefits`，所以不要在项目根目录直接执行该脚本。

输出：

- `reports/4_Long-termBenefits/test_metrics.csv`
- `reports/4_Long-termBenefits/best_ppo.zip`
- `reports/4_Long-termBenefits/*.png`

注意：PPO 训练有随机性，不同次运行的累计收益/夏普可能不同；Q-Learning 与 Buy & Hold 基本稳定。

### 模块 5：波动率建模与预测

```powershell
# 完整流程：GARCH/EGARCH/GJR-GARCH + 滚动预测 + 回测 + 图
uv run python src/5_VolatilityModelingAndForecasting/run_analysis.py

# 更频繁地重估参数
uv run python src/5_VolatilityModelingAndForecasting/run_analysis.py --refit-every 5

# 只建模和预测，不跑回测、不画图
uv run python src/5_VolatilityModelingAndForecasting/run_analysis.py --no-backtest --no-plots

# 自定义数据与输出目录
uv run python src/5_VolatilityModelingAndForecasting/run_analysis.py --csv data/processed/sp500_clean.csv --outcome src/5_VolatilityModelingAndForecasting/Outcome
```

输出：

- `src/5_VolatilityModelingAndForecasting/Outcome/summary.md`
- `src/5_VolatilityModelingAndForecasting/Outcome/forecast_metrics.csv`
- `src/5_VolatilityModelingAndForecasting/Outcome/*.png`

---

## 二、任务模块拆分与分工

### 模块 A：数据工程 + EDA + 可视化

**产出**：清洗后的日频数据（`data/processed/sp500_clean.csv`）、EDA 报告 notebook、特征工程函数库（`src/features.py`）。

**具体内容**：
- 数据加载与清洗：处理缺失值、对齐交易日、计算对数收益率。
- EDA：价格与成交量时序图、收益率分布、滚动波动率、年度收益热力图、最大回撤曲线。
- 特征工程：MA、EMA、RSI、MACD、布林带、滚动波动率、滞后收益率等，输出为统一函数供其他成员调用。
- 划分训练/验证/测试集（时间序列划分，严禁随机打乱）。

**交付给其他成员的接口**：`features.py` 中暴露 `build_features(df) -> DataFrame`，分类和策略成员直接调用。

**评价指标**：数据完整性（缺失率）、特征覆盖率、EDA 图表数量与信息密度。

---

### 模块 B：时间序列预测

模块代码、运行方法与当前实验结果见 [时间序列模块 README](src/1_TimeSerialAnalyze/README.md)。

**产出**：预测 notebook + 最佳模型保存 + 指定窗口预测结果。

**具体内容**：
- 基准模型：ARIMA 或朴素预测（naive）。
- 机器学习模型：LightGBM 或 XGBoost（用滞后特征）。
- 深度学习模型（可选）：LSTM 或 Transformer 简化版。
- 评价指标：**RMSE、MAE、R²**。股票预测中 R² 往往偏低，需如实报告并讨论滞后性问题。
- **最终交付**：对助教/课程指定的时间窗口（例如最后 20 个交易日）输出价格预测值，保存为 `reports/1_TimeSerialAnalyze/forecast_window.csv`。

**注意**：预测目标用“收益率”还是“价格”需统一。建议同时输出两者，但以价格预测作为最终交付格式。

---

### 模块 C：分类（涨跌方向预测）

**产出**：分类 notebook + 最佳模型 + 分类指标报告。

**具体内容**：
- 标签构造：次日涨/跌二分类（或三分类：涨/平/跌）。
- 模型：逻辑回归、随机森林、XGBoost，可做简单 ensemble。
- 特征：模块 A 的技术指标 + 滞后收益率。
- 评价指标：**Accuracy、Precision、Recall、F1、AUC**。注意股票方向预测准确率若在 50%~55% 区间需如实讨论，不要过度宣称“有效”。
- 输出每个模型的分类报告和混淆矩阵。

---

### 模块 D：交易策略与回测

**产出**：策略回测 notebook + 绩效指标表 + 净值曲线图。

**具体内容**：
- 基于模块 C 的分类信号构建简单策略：预测涨则持有，预测跌则空仓/做空（视标的可操作性而定）。
- 基准策略：Buy & Hold。
- 回测指标：**年化收益率、夏普比率、最大回撤、胜率、盈亏比**。
- 对比策略与基准的表现，尤其关注最大回撤是否改善。
- 注意交易成本：至少设置 0.1% 单边成本，否则回测结果不可信。

**依赖**：需要模块 C 的输出信号。若模块 C 进度延迟，可先用简单 MA 交叉信号做临时占位，但最终报告须替换为分类模型信号。

---

### 模块 E：强化学习 + 长期收益

**产出**：RL notebook + 训练曲线 + 长期收益对比。

**具体内容**：
- 环境构建：基于标普500日线，状态为近期收益率 + 技术指标窗口，动作为 {空仓, 满仓} 或 {0%, 50%, 100%}。
- 算法：DQN 或 PPO（使用 stable-baselines3 降低实现成本）。
- 奖励设计：日收益率，或夏普比率的滚动近似。若时间有限，采用日收益率即可。
- 评价指标：**累计收益、夏普比率、最大回撤**，与 Buy & Hold 及模块 D 的策略对比。
- 诚实报告：RL 在单一股票指数上的训练容易过拟合，需在验证集上早停，并报告测试集结果而非训练集结果。

**简化建议**：若 RL 实现困难，可降级为“基于 Q-learning 的离散状态-动作表格方法”，状态离散化为（趋势 up/down × 波动率 high/low），动作 {持有/空仓}，保证可运行、可解释。

### 模块 F：波动率建模与预测

**产出**：波动率预测模型

**具体内容**：
- 三个模型（GARCH / EGARCH / GJR-GARCH）的参数表与残差诊断；
- 验证集、测试集上逐日的 1/5/10 步波动率预测序列；
- RMSE / MAE / QLIKE 对比表（模型 × 步长 × 数据集，含 RV20 naive 基准）；
- 波动率目标仓位回测：满仓、模型预测调仓、历史 RV20 调仓三条净值曲线；
- `Outcome/summary.md`：哪个模型误差最小、调仓是否改善风险指标、诚实结论。

---

## 三、时间线与协作节点

| 阶段 | 时间 | 关键动作 |
|------|------|----------|
| Day 1 | 环境与数据 | 组长建仓库、pyproject.toml、uv sync 验证；成员 1 下载数据并推送 raw 数据 |
| Day 2–3 | 模块并行启动 | 成员 1 完成 EDA 和 features.py；成员 2/3 开始建模；成员 4/5 阅读数据与设计 |
| Day 4–5 | 中期检查 | 各模块提交初版 notebook；统一特征接口；确定最终预测窗口 |
| Day 6–7 | 整合与调优 | 成员 2 输出指定窗口预测；成员 4 用分类信号跑回测；成员 5 完成 RL 训练 |
| Day 8 | 汇总报告 | 全员审阅 notebook；组长整合 README 和最终报告；录制演示 |

---

## 四、评价指标汇总

| 模块 | 指标 |
|------|------|
| 预测 | RMSE、MAE、R² |
| 分类 | Accuracy、Precision、Recall、F1、AUC |
| 策略 | 年化收益、夏普比率、最大回撤、胜率 |
| 强化学习 | 累计收益、夏普比率、最大回撤 |
| 最终预测 | 指定窗口的 RMSE / MAE（若有真实值）/ 方向正确率 |

---

## 五、风险与应对

- **数据不足 30 年**：若免费源仅覆盖较短区间，用 SPY 替代并说明；或使用多源拼接（需对齐复权方式）。
- **预测 R² 过低**：股票价格预测 R² 低于 0.5 是常见的，不必强行美化；重点讨论模型是否优于 naive 基准。
- **RL 不收敛**：降级为 Q-table 或直接以“策略模块”的监督学习回测作为长期收益分析，RL 作为扩展尝试报告。
- **GitHub 协作冲突**：每人只在个人分支修改自己负责的 notebook 和 `src/` 中自己的文件；共享文件（如 `features.py`）由成员 1 统一维护，其他人通过 PR 提修改。

---

## 六、模块 A 接口说明（`src/0_DataPreprocessing/`）

### 1. 数据预处理 `DataPreprocessing.py`

```python
from DataPreprocessing import DataPreprocessor

prep = DataPreprocessor()        # 默认读取 data/SP500_daily.csv
prep.prepare()                   # 去重、缺失值、异常 OHLC、零成交量、交易日对齐
df = prep.data                   # Date 索引 + OHLCV + ret / log_ret / cum_log_ret / drawdown ...
splits = prep.split()            # {"train": …, "val": …, "test": …}，按时间顺序切分，不打乱
prep.split_table()               # 各集合起止日期、样本量与占比
prep.export_processed()          # 导出 data/processed/sp500_clean.csv（附 segment 列）
```

- 交易日对齐：以工作日日历为基准，≤4 个工作日的缺口视为节假日休市（不填充），
  更长的缺口视为数据断档，前向填充并打 `is_filled` 标记。
- 生成 5 张英文标注的 EDA 图到 `src/0_DataPreprocessing/Outcome/`：
  价量时序、收益率分布、滚动波动率、年月收益热力图、最大回撤。
- 命令行：`python src/0_DataPreprocessing/DataPreprocessing.py`。

### 2. 特征工程 `DataDescription.py`

```python
from DataDescription import FeatureEngineer

fe = FeatureEngineer.from_csv("data/processed/sp500_clean.csv")
fe.ma(20)                   # ma_20 / ma_ratio_20
fe.ema(12)                  # ema_12
fe.rsi(14)                  # rsi_14
fe.macd()                   # macd / macd_signal / macd_hist
fe.bollinger(20, 2.0)       # bb_mid_20 / bb_upper_20 / bb_lower_20 / bb_pctb_20 / bb_width_20
fe.rolling_volatility(21)   # vol_21_ann
fe.lagged_returns((1, 2, 3))  # log_ret_lag_1 … log_ret_lag_3
features = fe.build()       # 一体化特征矩阵（默认 29 个特征，已剔除预热期）
```

- 也兼容函数式调用：`build_features(df)`（即 README 中约定的入口）。
- 命令行：`python src/0_DataPreprocessing/DataDescription.py`，输出 `data/processed/sp500_features.csv`。
- 每个方法都接受 `series` 参数，可脱离 `self.data` 单独计算，例如 `fe.rsi(14, other_close)`。

