# Manim Video Skill

用 Manim Community 做中文数学科普动画。先设计观众能从画面看出哪一步，再写分镜、渲染、配音和验收。技能名为 [`3b1b-math-explainer`](skills/3b1b-math-explainer/SKILL.md)。

## 两颗球擦肩而过，夹在中间的那只呢？

![同一个时刻的双摆逐渐散开](docs/pendulum.gif)

先给一张看不出速度的照片，再让两个相邻的起点单独跑一遍。201 只双摆共享一个时钟，每只都有自己的初始角。看看它们松手十五秒半以后分别在哪边。

[第四阶段成片对照](docs/research/phase-04/README.md) · [双摆场景](skills/3b1b-math-explainer/assets/pendulum/README.md) · [导演与声音](skills/3b1b-math-explainer/references/long-form-direction.md)

## 多十六根箭头，笔尖为什么反而退了一步？

![轮廓上的金色笔尖转过尾翼，镜头跟随它推近](docs/fourier-pen.gif)

把同一条火箭轮廓交给傅里叶变换。保留最长的 9 根箭头，再增加到 25 根，整圈误差减小，顶点的偏差却变大了。镜头先跟着笔尖走，再固定目标测量那一步。

[第三阶段成片与同声对照](docs/research/phase-03/README.md) · [独立场景](skills/3b1b-math-explainer/assets/fourier_pen.py) · [运镜与口播](skills/3b1b-math-explainer/references/camera-and-voice.md)

## 周长不变，为什么会少四格？

![缺口缩小时，面积图的竖差也在减小](docs/area-loss.gif)

从 4×4 变成 5×3，面积少 1。变成 6×2，面积会少多少？先数左上方金条旁边的空格，再看右图同一底边处的红段。两个读数都从 4 回到 1，再回到 0。

[98.43 秒完整场景源码](skills/3b1b-math-explainer/assets/area_loss.py) · [第二阶段改版实测](docs/research/phase-02/README.md) · [同一个量的两种画法](skills/3b1b-math-explainer/references/paired-views.md)

## 周长不变，为什么少了一格？

![把长方形右侧一条绕角旋转再平移，上方出现正方形缺口](docs/cut.gif)

一块 5 × 3 的长方形，和 4 × 4 的正方形周长相同。金色条带绕角转过九十度，向左滑到顶边。看看右上角空出的两条边，它们都等于边长与平均值的差。公式里的减项由此有了出处。

[49.4 秒完整场景源码](skills/3b1b-math-explainer/assets/perimeter.py) · [分镜设计方法](skills/3b1b-math-explainer/references/story.md) · [取景与节奏](skills/3b1b-math-explainer/references/direction.md)

## 两个箭头都在转，端点为什么停了？

![两个单位向量改变相位差，轨迹收缩至原点](docs/phase.gif)

固定夹角一起转，合向量的长度不变。再固定第一个箭头，单独改变夹角。到 180° 时，两支箭头仍可一起转，合向量却一直为零。[相位示例源码](skills/3b1b-math-explainer/assets/phase.py)

## 成片研究

[第一阶段研究报告](docs/research/phase-01/README.md)收录七部 3Blue1Brown 影片的 162 个讲解单元，可从时间点回看原片并对读源码。[八组作品对照](docs/research/phase-01/05-gaps.md)记录已有的好动作、具体差距和下一次试验。[研究档案与管理约定](docs/research/README.md)

## 使用

将 `skills/3b1b-math-explainer` 整个目录放入支持 Agent Skills 的客户端技能目录。Codex 也可在克隆后的项目中直接指定入口。无需复制其他项目或设置语音密钥。

```sh
git clone https://github.com/kejixiaoliang/manim-video-skill.git
cd manim-video-skill
```

示例请求

> 用 $3b1b-math-explainer 做一段 30 秒动画。观众会数方格，还不会求导。让他们先猜，周长相同的长方形中，为什么正方形面积最大？先渲染最容易看错的剪拼动作。

> 请按 skills/3b1b-math-explainer/SKILL.md 审阅这段旧片。沿用配音，找出观众第一次必须靠猜才能跟上的时刻，再重做相关镜头。

## 本地运行

用 Python 3.12，准备好 [Manim Community 的平台依赖](https://docs.manim.community/en/stable/installation.html)、LaTeX、dvisvgm 和 FFmpeg。已有相容环境可直接使用。以下命令在仓库根目录执行，建议使用独立虚拟环境。

```sh
python -m pip install -r requirements.txt
python -m manim -qm --media_dir media skills/3b1b-math-explainer/assets/perimeter.py Perimeter
python -m manim -qm --media_dir media skills/3b1b-math-explainer/assets/phase.py Phase
python skills/3b1b-math-explainer/scripts/review_sequence.py media/videos/perimeter/720p30/Perimeter.mp4 media/pivot.jpg --at 26 26.7 27.3 28 29.5 34
python -m unittest discover -s tests -v
```

以上示例可静音独立渲染。重讲版还需已安装的中文字体，[渲染和回看命令](docs/research/phase-02/README.md)附在试验记录里。图示 GIF 取自实际渲染的片段。声音合成服务由使用者选择，仓库仅含离线字幕与检查工具，不含配音、商业字体或凭据。

| 要做的事 | 入口 |
|---|---|
| 先看现象再命名，用两次靠近引出切线 | [9.8 秒中文试镜](skills/3b1b-math-explainer/assets/tangent/scene.py) 与 [模型自检](skills/3b1b-math-explainer/assets/tangent/model.py) |
| 选模型、写 CE 动画、处理退化点 | [实现与样例](skills/3b1b-math-explainer/references/implementation.md) |
| 从实测字词时间制作音轨和单行字幕 | [声音与字幕](skills/3b1b-math-explainer/references/captions.md) |
| 找停顿、查转场、检查音画 | [成片检查](skills/3b1b-math-explainer/references/review.md) |
| 核对参考出处和使用范围 | [参考研究](skills/3b1b-math-explainer/references/evidence.md) |

## 来源与授权

独立项目，借鉴 3Blue1Brown 的可视化教学方法。原创技能、代码、示例及其预览采用 [MIT](LICENSE)。色板的数据来源与声明见 [引擎 MIT 声明](skills/3b1b-math-explainer/assets/PALETTE-LICENSE.md)。不包含 3Blue1Brown 影片、影片源码或官方素材。

制作流程曾参考 [Manim Skills](https://github.com/adithya-s-k/manim_skill) 与 [video-use](https://github.com/browser-use/video-use/tree/43cfc566833548093455c9d4a46bd69913b7e552/skills/manim-video)。本仓库的技能可以单独使用，第三方技能请按各自上游说明和许可获取。
