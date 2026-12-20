# 参考研究与使用边界

研究风格时，分别写下“看过的画面或源码位置、从中得到的做法、自己的题目如何验证”。只读过代码就说明是源码观察。只有在实际观看过带时间位置的原片后才评价那一段的剪辑或声音。参考文章里的图解不能证明视频的精确时序。

| 一手参考 | 可迁移的决策 | 如何检验 |
|---|---|---|
| [讲解与工具选择](https://www.3blue1brown.com/about/)、[作者访谈](https://blog.dropbox.com/topics/work-culture/grant-sanderson-channels-his-passion-for-math-into-marvelously-i) | 让视觉现象本身提出问题。把求知动机放在抽象定义前 | 暂时拿掉旁白，画面里还有一个可猜、可试的问题吗 |
| [线性变换课程](https://www.3blue1brown.com/lessons/linear-transformations/)、[向量与端点](https://github.com/3b1b/videos/blob/31f8ffe785e860477a6051fde983c02c7d165bc2/_2016/eola/chapter3.py#L240-L331) | 先选一个输入，扩展到许多输入，必要时把箭头简化成端点，保留原网格 | 选中的点能否从起点追到同一个像 |
| [傅里叶分量](https://github.com/3b1b/videos/blob/31f8ffe785e860477a6051fde983c02c7d165bc2/_2019/diffyq/part2/fourier_series.py#L654-L714) | 从整体中挑出少数组件，重新排列让频率可比较，再追踪合成结果 | 第二次转动时，观众多知道了什么 |
| [圆面积拆分](https://github.com/3b1b/videos/blob/31f8ffe785e860477a6051fde983c02c7d165bc2/_2022/visual_proofs/lies.py#L481-L599) | 保留参照，复制部件重排，局部边界接手公式中的量 | 清点部件，核实长度、面积、近似符号和极限 |
| [ManimGL 配置](https://github.com/3b1b/manim/blob/fafa083a4fb274bba9cabde0b6e2f50ba6da0622/manimlib/default_config.yml) | 色板提供笔触选择，另看编码、字形与实际亮度层级 | 核对最终像素、手机全图和灰度可辨性 |

本技能独立创作，使用 Manim Community。[影片源码库](https://github.com/3b1b/videos/blob/31f8ffe785e860477a6051fde983c02c7d165bc2/LICENSE.txt) 标示 CC BY-NC-SA 4.0。仅链接研究位置，未打包影片、角色、原片镜头或影片源码。引擎色板保留 [MIT 声明](../assets/PALETTE-LICENSE.md)。另行检查素材、字体、语音和引用的授权。参考作者的解释方法，勿声称归属或官方背书。
