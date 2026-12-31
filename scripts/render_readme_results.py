"""根据已归档的指标摘要生成 README 图表，不读取原始样本或重新训练。"""

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
from matplotlib import font_manager


def main():
    root = Path(__file__).resolve().parents[1]
    assets = root / "assets" / "readme"
    report = json.loads((assets / "baseline-summary.json").read_text(encoding="utf-8"))

    # Windows 优先使用微软雅黑；其他系统尝试已安装的中文字体。
    installed = {font.name for font in font_manager.fontManager.ttflist}
    candidates = ["Microsoft YaHei", "Noto Sans CJK SC", "SimHei", "Arial Unicode MS"]
    selected = next((name for name in candidates if name in installed), "DejaVu Sans")
    plt.rcParams.update({"font.family": selected, "axes.unicode_minus": False, "font.size": 11})

    fig, (bars, matrix) = plt.subplots(
        1, 2, figsize=(14.5, 6.4), gridspec_kw={"width_ratios": [1.45, 1]}
    )
    fig.patch.set_facecolor("#f3f6fb")
    for axis in (bars, matrix):
        axis.set_facecolor("white")

    runs = report["runs"]
    positions = np.arange(len(runs))
    labels = [run["classifier"] + " · " + run["feature_set"].replace("_", "+") for run in runs]
    accuracy = [100 * run["validation"]["accuracy"] for run in runs]
    macro_f1 = [100 * run["validation"]["macro_f1"] for run in runs]
    first = bars.barh(positions - .18, accuracy, height=.32, color="#2563eb", label="准确率 (%)")
    second = bars.barh(positions + .18, macro_f1, height=.32, color="#0d9488", label="宏平均 F1 × 100")
    bars.bar_label(first, fmt="%.1f", padding=4, fontsize=10)
    bars.bar_label(second, fmt="%.1f", padding=4, fontsize=10)
    bars.set_yticks(positions, labels)
    bars.invert_yaxis()
    bars.set_xlim(0, 100)
    bars.set_title("六组配置 · 相同批次划分", loc="left", pad=20, fontweight="bold")
    bars.set_axisbelow(True)
    bars.grid(axis="x", color="#e5eaf3")
    bars.legend(loc="lower left", bbox_to_anchor=(0, -.22), frameon=False, ncol=2)
    for spine in bars.spines.values():
        spine.set_visible(False)

    # 固定展示错误分析基线，不把它描述为六组中的最高分模型。
    baseline = next(run for run in runs if run["classifier"] == "LDA" and run["feature_set"] == "RMS_WL")
    counts = np.array(baseline["validation"]["confusion_matrix"])
    matrix.imshow(counts, cmap="Blues", vmin=0, vmax=58)
    matrix.set_xticks(range(3), report["labels"])
    matrix.set_yticks(range(3), report["labels"])
    matrix.set_xlabel("预测动作", labelpad=10)
    matrix.set_ylabel("实际动作", labelpad=10)
    matrix.set_title("LDA + RMS/WL · 误判分析基线", loc="left", pad=20, fontweight="bold")
    for row in range(3):
        for column in range(3):
            count = counts[row, column]
            matrix.text(column, row, f"{count}\n{count / counts[row].sum():.1%}",
                        ha="center", va="center", fontsize=13,
                        color="white" if count >= 30 else "#19304d")
    for spine in matrix.spines.values():
        spine.set_visible(False)

    fig.suptitle("真实训练结果｜放松与张手仍需改善", x=.045, ha="left", y=.98,
                 fontsize=20, fontweight="bold", color="#19304d")
    fig.text(.045, .885, "HEX 500 Hz · 200 ms 窗 / 100 ms 步长 · 训练 261 窗 / 留出 174 窗",
             color="#53657e", fontsize=11)
    fig.text(.045, .025, "来源：2026-12-13 已保存的批次留出报告；属于离线窗口指标，非机械手实时控制效果。",
             color="#53657e", fontsize=10)
    fig.subplots_adjust(left=.19, right=.97, top=.80, bottom=.22, wspace=.48)
    fig.savefig(assets / "training-baseline.png", dpi=160, facecolor=fig.get_facecolor())
    plt.close(fig)


if __name__ == "__main__":
    main()
