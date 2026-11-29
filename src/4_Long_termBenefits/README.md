# 基于强化学习的 S&P 500 长期收益

本项目基于标普 500（S&P 500）历史日线行情与技术指标特征，构建自定义交易环境，
分别实现 **表格型 Q-Learning** 与 **近端策略优化（PPO）** 两种强化学习交易策略，
与 **Buy & Hold（买入持有）** 基准在测试集上进行长期净值、年化夏普比率与最大回撤对比。

---

## 1. 项目目录结构

```text
4_Long-termBenefits/
├─ env.py                          # Gymnasium 自定义股票交易环境 SP500Env
├─ q_learning.py                   # 表格型 Q-Learning 策略训练与回测
├─ train_ppo.py                    # 基于 Stable-Baselines3 的 PPO 训练与评估
├─ plots.py                        # 训练曲线、净值、回撤与收益分布可视化
├─ run.py                          # 端到端实验主入口
└─ outcome/                        # 运行后自动生成的模型、指标与图表
   ├─ best_ppo.zip                 # 验证集表现最优的 PPO 模型权重
   ├─ test_metrics.csv             # 测试集各策略核心评估指标汇总表
   ├─ train_curve.png             # PPO 验证集 Sharpe 训练曲线
   ├─ long_term_comparison.png    # 测试集累计净值对比图
   ├─ drawdown.png                 # 测试集动态回撤对比图（%）
   └─ return_hist.png              # 测试集单步收益率分布直方图（%）
```


## 2. 环境依赖
使用 Python 3.9+，安装以下核心依赖包：

```bash
pip install numpy pandas matplotlib gymnasium stable-baselines3
```

---

## 3. 数据集与特征说明

* **时间跨度**：1997-08-29 至 2026-11-13（共 7,347 个交易日，已剔除前 199 日指标预热期）。
* **数据集划分**：严格按时间顺序切分，避免未来信息泄漏：
  * `train`（训练集）：5,083 行（约 70%）
  * `val`（验证集）：1,132 行（约 15%）
  * `test`（测试集）：1,132 行（约 15%）
* **PPO 输入特征（`COLS`）**：
  * `log_ret`：当日对数收益率
  * `ma_ratio_20`：收盘价相对 20 日均线偏离度（`Close / ma_20 - 1`）
  * `rsi_14`：14 日相对强弱指标（RSI）
  * `macd_hist`：MACD 柱状线（`DIF - DEA`）
  * `vol_21_ann`：21 日年化滚动波动率
* **数据预处理细节**：PPO 训练前使用训练集的均值和标准差对上述 5 个特征做 Z-Score 标准化并截断至 `[-5, 5]`，验证集与测试集复用训练集统计量，严防数据泄漏。

---

## 4. 策略与环境设计

### 4.1 自定义交易环境（`env.py`）
* **环境类**：`SP500Env(gym.Env)`
* **状态空间（Observation）**：过去 `window = 10` 个交易日的标准化特征拼接当前持仓比例，维度为 $10 \times 5 + 1 = 51$。
* **动作空间（Action）**：离散 3 档目标仓位 `Discrete(3)`，对应 `(0.0, 0.5, 1.0)`（空仓 / 半仓 / 满仓）。
* **奖励函数（Reward）**：
  $$r_t = a_t \cdot \text{ret}_t - |a_t - a_{t-1}| \cdot c$$
  其中交易手续费率 $c = 0.001$（单边千分之一）。环境以 `info["ret"]` 返回该净收益。

### 4.2 对比策略
1. **PPO（`train_ppo.py`）**：使用 `MlpPolicy`（两层隐藏层 `[128, 128]`，`learning_rate=3e-4`，`n_steps=2048`，`batch_size=64`，`gamma=0.99`，`gae_lambda=0.95`，`clip_range=0.2`），总计训练 `100,000` 步，每 `20,000` 步在验证集上评估年化夏普比率并保存最优模型。
2. **Tabular Q-Learning（`q_learning.py`）**：将市场状态离散化为 `(趋势: Close > ma_20, 高波动: vol_21_ann > 训练集median)` 共 $2 \times 2$ 种状态，动作空间为 `{0: 空仓, 1: 满仓}`，训练 30 轮并按验证集 Sharpe 选取最优 Q 表。
3. **Buy & Hold（`run.py`）**：测试集首日扣减一次 `0.001` 手续费后全程保持满仓持有，作为市场基准。

---

## 5. 快速运行

### 第一步：生成数据与特征（如尚未生成）
在项目根目录下依次运行：
```bash
python src/0_DataPreprocessing/DataPreprocessing.py
python src/0_DataPreprocessing/DataDescription.py
```

### 第二步：运行强化学习训练、回测与画图
进入 `run.py` 所在目录（或从根目录指定路径）执行：
```bash
python run.py
```

---

## 6. 输出结果说明

运行结束后，终端将打印测试集对比表格，同时所有结果保存在 `outcome/` 文件夹中：

| 输出文件                               | 说明 |
|:-----------------------------------| :--- |
| `outcome/test_metrics.csv`         | 记录 `PPO`、`Q-Learning`、`Buy & Hold` 的累计收益率、年化 Sharpe 与最大回撤 |
| `outcome/best_ppo.zip`             | 验证集夏普比率最高的 PPO 模型文件 |
| `outcome/train_curve.png`          | PPO 每 20,000 步在验证集上的夏普比率变化曲线 |
| `outcome/long_term_comparison.png` | 测试集三种策略的累计净值对比曲线 |
| `outcome/drawdown.png`             | 测试集三种策略的动态回撤对比图（%） |
| `outcome/return_hist.png`          | 测试集三种策略的单步收益率分布直方图（%） |


## 7. 注意事项与诚实报告（Limitations）

* **过拟合风险**：强化学习（尤其是 PPO 等深度 RL 算法）在单一股票指数（S&P 500）这种低信噪比、非平稳的金融时间序列上训练时，极易发生过拟合。模型可能会“记住”训练集特定时期的行情特征，而在未来数据上失效。
* **早停机制**：为缓解过拟合，本项目**不采用**训练集最终轮次的模型，而是根据**验证集（Validation Set）上的年化夏普比率（Sharpe Ratio）进行早停与模型选择**（保留表现最优的权重 `best_ppo.zip`）。
* **测试集盲测**：所有性能指标（累计收益、Sharpe、最大回撤）**均报告在测试集（Test Set）上的结果**，而非训练集结果。测试集在整个训练和模型选择过程中完全未参与，以保证评估的客观性。
* **基准对比**：鉴于 RL 策略在单资产择时上的不稳定性，建议审慎看待模型在样本外的表现，并与 Buy & Hold 基准进行充分对比。在实际交易应用中，还需考虑滑点、流动性等更多现实摩擦。