# Monty Hall Game (三门问题小游戏)

一个把经典 **Monty Hall（三门问题）** 游戏化 + 可视化的 Python 小项目：你可以手动玩“换/不换”，也可以用策略模拟模式批量跑实验，观察胜率如何收敛到理论值。

---

## ✨ Features 功能亮点

- **个人模式 Personal Mode**
  - 点击选择一扇门
  - 主持人按规则打开羊门（永远不会打开汽车门）
  - 你选择 **Stay（不换）/ Switch（换门）**
  - 实时展示本局结果与累计胜率统计

- **模拟策略模式 Strategy Simulation Mode**
  - 支持策略：**永远不换 / 永远换 / 随机**
  - 支持一次性追加模拟次数（+100 / +1000 / +10000）
  - **分帧批处理（per-frame batch）**：大量模拟时保持 UI 流畅不冻结
  - 可扩展：胜率曲线/趋势图（history）

- **UI 组件化**
  - `Button` 组件封装：hover / active / enabled / callback
  - `UIColumn` 自动布局：避免按钮重叠，易于扩展更多控件（门数 N、概率策略等）

---

## 🧠 The Math 背后的结论

对于 **N 扇门**：
- 不换门（Stay）胜率：`1 / N`
- 换门（Switch）胜率：`1 - 1 / N`

经典 3 门情况下：
- Stay ≈ 0.333
- Switch ≈ 0.667

当模拟次数足够大时，统计结果会逐渐靠近上述理论值（大数定律）。

---

## 🛠️ Tech Stack 技术栈

- Python 3.10+
- Pygame

```bash
pip install pygame
