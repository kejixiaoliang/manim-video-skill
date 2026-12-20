# 从两颗球到两百零一颗

在空工作目录复制此文件夹。使用 Python 3.12、NumPy、SciPy、Manim Community 0.22.1、Cairo、LaTeX 和可显示中文的字体。字体候选在 [stage.py](stage.py)。第一步对 201 组初值以两套精度积分，准备本地数据。图形按 30 fps 的时刻编排，正式画幅 1920 × 1080。不要把生成目录装进技能包。

```sh
python physics.py
python -m manim --renderer=cairo -qm --disable_caching scene.py Opening
python -m manim --renderer=cairo -qm --disable_caching scene.py Crowd Sudden
python -m manim --renderer=cairo -r 1920,1080 --fps 30 --disable_caching scene.py DoublePendulum
```

- [物理模型](physics.py)采用等长一米的无质量刚杆和两个一千克质点。角度自竖直向下起算，上杆初角 120°，下杆初角从 −10° 到 −9.9°，初始角速度均为零。无摩擦、各系统相互独立。[运动方程的推导](https://myphysicslab.com/pendulum/double-pendulum-en.html)可以用来独立核对。数值复算只检验这里的有限时段。
- [场景](scene.py)与[节奏](timing.json)共享一条时间轴。Opening 看开场倒拨与速度，Crowd 和 Sudden 使用主片第 3880 到 4228 帧。后两者时刻、分组和终态相同，只有排布过程和引导环不同。主片中先切换到按位置着色，再移动到按初始角度排列的位置。独立渲染输出无声，无旁白字幕。
- [重新排列](reorder.py)单独可用。传入以初始顺序保存的复数位置，虚部朝下。调用 `classify` 一次保存每个点的左右关系，再在每一帧用相同的原位置调用 `rearrange`。不要重新按当前位置求分类。输入坐标和目标间距均以像素为单位，调整排布后检查中途是否越界。
- 观察 6.7083 秒附近的擦肩与 15.5 秒的分类，再看首两个起点在 10 秒和 13 秒的位置。物理时间和剪辑时间分开。复查 [导演说明](../../references/long-form-direction.md)。
