# 运行汇总

- 时间：2026-11-30 11:31:01
- Python：`C:\Data\应用数学与数据科学\数据科学开源工具\sp500-multitask\.venv\Scripts\python.exe`

| 模块 | 状态 | 耗时 | 主要产出 |
|---|---:|---:|---|
| 1 时间序列分析 | OK | 10.7s | `reports\1_TimeSerialAnalyze\metrics.json` |
| 2 涨跌预测 | OK | 2.8s | `reports\2_RiseFallForecast\metrics\test_metrics.csv`<br>`reports\2_RiseFallForecast\signals\test_signals.csv` |
| 3 交易策略回测 | OK | 3.0s | `reports\3_TradingStrategy_Backtesting\metrics\test_metrics.json`<br>`reports\3_TradingStrategy_Backtesting\equity_drawdown.png`<br>`reports\3_TradingStrategy_Backtesting\overall_return_improvement.png` |
| 4 长期收益（RL） | OK | 89.1s | `reports\4_Long-termBenefits\test_metrics.csv` |
| 5 波动率建模 | OK | 31.9s | `src\5_VolatilityModelingAndForecasting\Outcome\summary.md`<br>`src\5_VolatilityModelingAndForecasting\Outcome\forecast_metrics.csv` |
