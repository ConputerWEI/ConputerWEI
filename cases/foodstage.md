[← 回到主页](../README.md)

# 食刻 · 从试吃到选规格

[团队仓库](https://github.com/Fuya0/foodstage-3d) · [我的交互分支](https://github.com/ConputerWEI/foodstage-3d/tree/wsw_ui2.0) · [复核脚本](../tools/audit_glb.py)

我和 [@Fuya0](https://github.com/Fuya0) 一起做了这个原型。这里分别记录我在分支上做的点餐流程和我对团队资产的复核。开发和检查使用了 AI 辅助。

## 顾客刚刚试吃过，为什么还要再找一次？

有人已经想好要买什么，进来就想选规格。有人先想看看汉堡的切面。把两条路径都放在菜单上，最后汇合到同一个菜品详情页，点单就能从那里继续。

| 顾客想做什么 | 操作路径 | 验收时要看什么 |
| --- | --- | --- |
| 已经想好，直接点单 | 选规格 → 选辣度和芝士 → 加入点单 | 不需要先进入 3D 页面 |
| 先看看再决定 | 虚拟试吃 → 旋转、轻点 → 返回菜品 | 回到同一道菜，可以直接选规格 |
| 选好规格又想看一眼 | 菜品详情 → 先虚拟试吃 → 返回菜品 | 核对已选规格和数量是否保留 |

[查看堂食、外卖入口和试吃路径的改动](https://github.com/ConputerWEI/foodstage-3d/commit/60946c40656c4640454d64e17c319d34276fd030) · [查看后续界面迭代](https://github.com/ConputerWEI/foodstage-3d/commit/4a8d527fdf2c2bc5751738f6522e713dc58e65bf)

## 四个阶段，要放在一起验收

<p align="center"><img src="../assets/burger-0.png" width="24%" alt="阶段 0，完整"><img src="../assets/burger-1.png" width="24%" alt="阶段 1，出现缺口"><img src="../assets/burger-2.png" width="24%" alt="阶段 2，切面扩大"><img src="../assets/burger-3.png" width="24%" alt="阶段 3，最后一口"></p>

上图来自项目试吃原型，按模型编号排列。我将原始 GLB 和移动版按文件名一一配对，核对文件头、声明长度、网格数量和贴图类型。8 个文件都包含 1 个网格和 2 张图片，原始版标记为 PNG，移动版标记为 WebP。

| 文件 | 原始版（字节） | 移动版（字节） |
| --- | ---: | ---: |
| burger-0.glb | 18,514,384 | 2,646,604 |
| burger-1.glb | 17,235,596 | 2,014,756 |
| burger-2.glb | 18,942,740 | 2,716,684 |
| burger-3.glb | 20,670,604 | 3,017,036 |
| **合计** | **75,363,324** | **10,395,080** |

**合计体积减少 86.2%**，以 1 MB 为 1,000,000 字节。这里只统计四个模型的文件体积。首屏速度、真机帧率和咬口是否清晰，都需要单独验证。

### 在本地复核

下载本主页仓库，在包含 `tools` 的目录下执行。下面使用本次核对的食刻分支和提交，脚本只需 Python 3 标准库。

```sh
git clone --single-branch --branch wsw_ui2.0 https://github.com/ConputerWEI/foodstage-3d.git
git -C foodstage-3d checkout --detach 4a8d527fdf2c2bc5751738f6522e713dc58e65bf
python3 tools/audit_glb.py ./foodstage-3d
```

脚本读取 `public/models` 和 `public/models-mobile`，缺少文件或元数据异常时列出问题并停止汇总。它只检查本样例约定的部分字段。

### 下一轮要验证的事

- **切面能否辨认**　打乱两个相邻阶段的截图，请试用者指出哪张多咬了一口，并圈出缺口。换角度复测，记录容易混淆的阶段和视角。
- **中途加载失败**　让下一个模型暂时不可用，检查当前画面和进度能否保留。恢复后重试，核对是否能接着试吃并返回规格页。
