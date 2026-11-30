# 运行汇总

- 时间：2026-11-30 12:38:46
- Python：`python.exe`

| 模块 | 状态 | 耗时 | 主要产出 |
|---|---:|---:|---|
| 1 时间序列分析 | OK | 10.5s | `reports\1_TimeSerialAnalyze\metrics.json` |
| 2 涨跌预测 | OK | 3.1s | `reports\2_RiseFallForecast\metrics\test_metrics.csv`<br>`reports\2_RiseFallForecast\signals\test_signals.csv` |
| 3 交易策略回测 | OK | 3.6s | `reports\3_TradingStrategy_Backtesting\metrics\test_metrics.json`<br>`reports\3_TradingStrategy_Backtesting\equity_drawdown.png`<br>`reports\3_TradingStrategy_Backtesting\overall_return_improvement.png` |
| 4 长期收益（RL） | OK | 128.7s | `reports\4_Long-termBenefits\test_metrics.csv` |
| 5 波动率建模 | OK | 41.9s | `reports\5_VolatilityModelingAndForecasting\summary.md`<br>`reports\5_VolatilityModelingAndForecasting\forecast_metrics.csv` |
