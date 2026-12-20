# 从模型到 Manim Community

用作品自己的环境，先查 `python -m manim --version`、`latex --version` 和 `dvisvgm --version`。新环境可从 Python 3.12、`manim==0.22.1`、完整 LaTeX、dvisvgm 和 FFmpeg 起步。具体平台依赖见 [CE 安装说明](https://docs.manim.community/en/stable/installation.html)。Windows 项目已有启动脚本时优先使用。项目内有 composer、CE 规则时，按工作区约定读取。单独安装本技能无需这些副本。

把选中的脚本复制到新作品版本目录。以下命令在该目录运行。预览用 `-ql`，核对细字、节奏和输出时使用交付尺寸与帧率。保存场景代码、分镜、字体及版本、音频、对齐、检查记录和重建命令。

```sh
python -m manim -ql --media_dir media perimeter.py Perimeter
python -m manim -qm --disable_caching --media_dir media phase.py Phase
```

| 选用资产 | 依赖与用途 |
|---|---|
| [area_loss.py](../assets/area_loss.py) | 独立。Cairo 渲染 `Perimeter`，需要文件中列出的任一中文字体。`state` 控制剪拼，`draw_frame` 按分镜帧号重建画面。[读图与退化检查](paired-views.md) |
| [perimeter.py](../assets/perimeter.py) | 独立。`until` 按绝对时间安排关键帧，以 30 fps 为分镜基准，输出帧率另算。移动后修正所有关联点 |
| [phase.py](../assets/phase.py) | 独立。`state` 返回接点与末端。示范反向重合、零向量退化和同一状态的轨迹半径 |
| [割线试镜](../assets/tangent/scene.py) | 整个 tangent 目录一起复制。先运行 [model.py](../assets/tangent/model.py)，再渲染 scene.py 中的 TwoSides。预设字体 KaiTi，可改为已安装的中文字体。静音满幅构图，加字幕前重新取景 |
| [reflection_demo.py](../assets/reflection_demo.py) | 同目录放 [style.py](../assets/style.py)，墙面反射与等长 |
| [style_probes.py](../assets/style_probes.py) | 同时复制 style.py、[components.py](../assets/components.py)、[continuity_demo.py](../assets/continuity_demo.py)。可选 GeometryProbe、WaveProbe、ConditioningProbe，检查所用中文字体 |
| [narrated.py](../assets/narrated.py) | 兼容已有短句工程。同目录放 style.py。按 topic 选 cue，每段整句一次显示，只适合能放下的一句。长句用 [独立字幕轨](captions.md) |

离线制作需提前备好 LaTeX 宏包、字体与依赖。CE 默认可能检查版本，参见 [项目内的示例配置](../assets/tangent/manim.cfg)。

## 动作的中间帧也须成立

- 转动刚体用 `Rotate(piece, angle, about_point=pivot)`。逐点线性插值到旋转后的形状可能使中段缩小。先验两端到支点的距离、面积与有无穿过主体。切割前后同时核对数量与朝向。
- 绘图以不变坐标和同一参数重建。用 `ValueTracker` 驱动图、点、读数。避免从上一帧反复累积矩阵变换。切换驱动前清掉旧 updater，明确谁保留。数字变化时固定锚点，不把四舍五入后的显示值喂回模型。避免每帧重排 TeX。
- 每个模型先试零、极值、重合点与回程。零向量用点表示。方向差和内角不要混用。展示物理时固定单位、时间映射和积分精度，随机试验保留种子。总数、归一化、有限近似与极限分别核对。
- [Transform](https://docs.manim.community/en/stable/reference/manim.animation.transform.Transform.html) 留下源对象，ReplacementTransform 留下目标对象。TransformMatchingTex 按顶层片段配对。重复符号先分成有意义的部分，必要时手动对应。对照变换中点，尤其是负号、上下标和多次出现的等号。
- 替换算式时，旧项和新项同位淡出淡入可能叠字。CE 0.22.1 中，未匹配项也可能朝原点移动。先让旧项原地退场，保留运算符等参照，再补新项。不要把切出来的一组字形当作完整 MathTex 传给 TransformMatchingTex。看 [剪拼实例](../assets/perimeter.py) 的 22.9–23.6 秒与 43.8–44.6 秒。
- 相机位移时以投影后的边界为准。静态坐标可先用 `style.assert_caption_separation`，移动过程仍看最终编码。背景本来就覆盖全屏时，单独检查文字和关键信息。
- GL 的 `manimlib`、InteractiveScene、OldTex、作者自定义方法不能直接搬到 CE。检查实际 API。网格变换用两个单位向量验证行列约定。`.animate` 与 updater 同时修改同一属性时，先把控制权交给一个参数。
- 有声渲染避免中途跳帧和旧缓存。含 `add_sound` 的正式版从头用 `--disable_caching` 渲染；也可将静音底片和实测音轨分开合成。
