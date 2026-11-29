#!/usr/bin/env python
"""集中运行 src 下 1-5 模块，并展示关键结果。

用法
----
    uv run python main.py
    uv run python main.py --skip-heavy
    uv run python main.py --modules 1 2 3
    uv run python main.py --modules 5 --verbose

说明
----
- 各模块仍通过原有脚本入口运行，不改变模块内部实现；
- 模块 3 依赖模块 2 生成的信号文件，缺信号时会自动补跑模块 2；
- 模块 4 包含 Q-Learning / PPO 训练，耗时较长，可用 --skip-heavy 跳过；
- 结果打印到终端，同时写入 reports/run_summary.md。
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path

import pandas as pd

# Windows 控制台默认可能是 GBK；统一成 UTF-8，避免模块输出里的特殊字符报编码错误。
for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, OSError):
        pass

PROJECT_ROOT = Path(__file__).resolve().parent
SRC = PROJECT_ROOT / "src"
PYTHON = sys.executable


@dataclass(frozen=True)
class Step:
    label: str
    script: Path
    args: tuple[str, ...] = ()
    cwd: Path = PROJECT_ROOT


@dataclass(frozen=True)
class Module:
    key: str
    title: str
    steps: tuple[Step, ...]
    outputs: tuple[Path, ...]
    heavy: bool = False


@dataclass
class ModuleResult:
    module: Module
    ok: bool
    elapsed: float
    outputs: list[Path] = field(default_factory=list)
    error: str = ""


def build_modules(horizon: int) -> list[Module]:
    reports = PROJECT_ROOT / "reports"

    module1_output = reports / "1_TimeSerialAnalyze" / "metrics.json"
    module1 = Module(
        "1",
        "时间序列分析",
        (
            Step(
                f"评估 {horizon} 日预测",
                SRC / "1_TimeSerialAnalyze" / "EvaluateForecastMetrics.py",
                ("--horizon", str(horizon), "--split", "test", "--output", str(module1_output)),
            ),
        ),
        (module1_output,),
    )

    module2 = Module(
        "2",
        "涨跌预测",
        (
            Step(
                "训练分类模型并导出信号",
                SRC / "2_RiseFallForecast" / "RiseFallForecast.py",
            ),
        ),
        (
            reports / "2_RiseFallForecast" / "metrics" / "test_metrics.csv",
            reports / "2_RiseFallForecast" / "signals" / "test_signals.csv",
        ),
    )

    module3 = Module(
        "3",
        "交易策略回测",
        (
            Step(
                "计算策略指标与持仓",
                SRC / "3_TradingStrategy_Backtesting" / "EvaluateStrategyMetrics.py",
            ),
            Step(
                "生成回测配图",
                SRC / "3_TradingStrategy_Backtesting" / "PlotPresentationFigures.py",
            ),
        ),
        (
            reports / "3_TradingStrategy_Backtesting" / "metrics" / "test_metrics.json",
            reports / "3_TradingStrategy_Backtesting" / "equity_drawdown.png",
            reports / "3_TradingStrategy_Backtesting" / "overall_return_improvement.png",
            reports / "3_TradingStrategy_Backtesting" / "year_by_year_excess.png",
        ),
    )

    module4 = Module(
        "4",
        "长期收益（RL）",
        (
            Step(
                "Q-Learning + PPO 训练与回测",
                SRC / "4_Long_termBenefits" / "run.py",
                cwd=SRC / "4_Long_termBenefits",
            ),
        ),
        (reports / "4_Long-termBenefits" / "test_metrics.csv",),
        heavy=True,
    )

    module5 = Module(
        "5",
        "波动率建模",
        (
            Step(
                "GARCH 族建模、滚动预测与回测",
                SRC / "5_VolatilityModelingAndForecasting" / "run_analysis.py",
            ),
        ),
        (
            SRC / "5_VolatilityModelingAndForecasting" / "Outcome" / "summary.md",
            SRC / "5_VolatilityModelingAndForecasting" / "Outcome" / "forecast_metrics.csv",
        ),
    )

    return [module1, module2, module3, module4, module5]


def rel(path: Path) -> str:
    try:
        return str(path.relative_to(PROJECT_ROOT))
    except ValueError:
        return str(path)


def run_module(module: Module, verbose: bool) -> ModuleResult:
    print(f"\n{'=' * 72}\n[{module.key}] {module.title}\n{'=' * 72}")
    if module.heavy:
        print("提示：该模块包含强化学习训练，可能需要几分钟。")

    for output in module.outputs:
        output.parent.mkdir(parents=True, exist_ok=True)

    env = os.environ.copy()
    env["PYTHONIOENCODING"] = "utf-8"
    env["PYTHONUTF8"] = "1"
    env["MPLBACKEND"] = "Agg"

    started = time.perf_counter()
    for step in module.steps:
        print(f"  -> {step.label} ...", flush=True)
        command = [PYTHON, str(step.script), *step.args]
        try:
            proc = subprocess.run(
                command,
                cwd=step.cwd,
                env=env,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
            )
        except KeyboardInterrupt:
            raise
        except OSError as exc:
            return ModuleResult(
                module,
                False,
                time.perf_counter() - started,
                error=f"{step.label}: {exc}",
            )

        if verbose and proc.stdout.strip():
            print(proc.stdout.rstrip())
        if verbose and proc.stderr.strip():
            print(proc.stderr.rstrip(), file=sys.stderr)

        if proc.returncode != 0:
            detail = (proc.stderr or proc.stdout or "").strip().splitlines()
            tail = "\n".join(detail[-25:]) if detail else "(无输出)"
            print(f"  !! 失败，退出码 {proc.returncode}", file=sys.stderr)
            print(tail, file=sys.stderr)
            return ModuleResult(
                module,
                False,
                time.perf_counter() - started,
                outputs=[p for p in module.outputs if p.exists()],
                error=f"{step.label} (exit {proc.returncode})",
            )

    elapsed = time.perf_counter() - started
    outputs = [p for p in module.outputs if p.exists()]
    print(f"  完成，用时 {elapsed:.1f}s")
    return ModuleResult(module, True, elapsed, outputs)


def show_outputs(paths: list[Path], max_lines: int = 45) -> None:
    for path in paths:
        print(f"\n--- {rel(path)} ---")
        if path.is_dir():
            items = sorted(path.iterdir())
            for item in items[:15]:
                print(f"  {item.name}")
            if len(items) > 15:
                print(f"  ... 共 {len(items)} 项")
            continue

        suffix = path.suffix.lower()
        try:
            if suffix == ".csv":
                frame = pd.read_csv(path)
                print(frame.head(10).to_string(index=False))
                if len(frame) > 10:
                    print(f"... 共 {len(frame)} 行")
            elif suffix == ".json":
                text = path.read_text(encoding="utf-8")
                lines = text.splitlines()
                print("\n".join(lines[:max_lines]))
                if len(lines) > max_lines:
                    print(f"... 共 {len(lines)} 行")
            elif suffix in {".md", ".txt"}:
                text = path.read_text(encoding="utf-8")
                lines = text.splitlines()
                print("\n".join(lines[:max_lines]))
                if len(lines) > max_lines:
                    print(f"... 共 {len(lines)} 行")
            else:
                print(f"  {path.stat().st_size} bytes")
        except Exception as exc:  # 展示失败不影响整体运行
            print(f"  (读取失败: {exc})")


def print_summary(results: list[ModuleResult]) -> None:
    print(f"\n{'=' * 72}\n运行汇总\n{'=' * 72}")
    for result in results:
        status = "OK" if result.ok else "FAIL"
        print(f"{result.module.key} {result.module.title:<16} {status:<4} {result.elapsed:6.1f}s")
        for output in result.outputs:
            print(f"   {rel(output)}")
        if not result.ok:
            print(f"   错误: {result.error}")


def write_summary(results: list[ModuleResult]) -> Path:
    path = PROJECT_ROOT / "reports" / "run_summary.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    lines = [
        "# 运行汇总",
        "",
        f"- 时间：{time.strftime('%Y-%m-%d %H:%M:%S')}",
        f"- Python：`{PYTHON}`",
        "",
        "| 模块 | 状态 | 耗时 | 主要产出 |",
        "|---|---:|---:|---|",
    ]
    for result in results:
        outputs = "<br>".join(f"`{rel(p)}`" for p in result.outputs[:3]) or "-"
        status = "OK" if result.ok else f"FAIL: {result.error}"
        lines.append(
            f"| {result.module.key} {result.module.title} | {status} | "
            f"{result.elapsed:.1f}s | {outputs} |"
        )
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return path


def main() -> int:
    parser = argparse.ArgumentParser(description="集中运行 src 下 1-5 模块")
    parser.add_argument(
        "--modules",
        nargs="+",
        choices=("1", "2", "3", "4", "5"),
        help="要运行的模块，默认全部",
    )
    parser.add_argument(
        "--skip-heavy",
        action="store_true",
        help="跳过模块 4（RL 训练，耗时最长）",
    )
    parser.add_argument(
        "--horizon",
        type=int,
        choices=(5, 20),
        default=5,
        help="模块 1 的预测步长，默认 5",
    )
    parser.add_argument("--verbose", action="store_true", help="显示子进程完整输出")
    parser.add_argument("--fail-fast", action="store_true", help="任一模块失败后停止")
    args = parser.parse_args()

    all_modules = build_modules(args.horizon)
    selected = set(args.modules) if args.modules else {m.key for m in all_modules}

    if args.skip_heavy:
        if "4" in selected:
            print("已按 --skip-heavy 跳过模块 4。")
        selected.discard("4")

    if not selected:
        print("没有可运行的模块。")
        return 1

    signal = PROJECT_ROOT / "reports" / "2_RiseFallForecast" / "signals" / "test_signals.csv"
    if "3" in selected and not signal.exists() and "2" not in selected:
        print("模块 3 依赖模块 2 的信号文件，自动加入模块 2。")
        selected.add("2")

    ordered = [m for m in all_modules if m.key in selected]
    results: list[ModuleResult] = []
    for module in ordered:
        result = run_module(module, args.verbose)
        results.append(result)
        show_outputs(result.outputs)
        if not result.ok and args.fail_fast:
            break

    print_summary(results)
    summary_path = write_summary(results)
    print(f"\n汇总已写入: {rel(summary_path)}")
    return 0 if all(result.ok for result in results) else 1


if __name__ == "__main__":
    sys.exit(main())
