# 01　把整张网格收进四个数

[研究首页](README.md) · [官方课程](https://www.3blue1brown.com/lessons/linear-transformations/) · [正片](https://youtu.be/kYB8IZa5AuE) · [代码](https://github.com/3b1b/videos/blob/31f8ffe785e860477a6051fde983c02c7d165bc2/_2016/eola/chapter3.py) · [版本与方法](06-method.md)

**最值得重看两次的地方是 06:20 与 08:11。** 第一次，两组落点都在，合在一起才发明矩阵。第二次，观众知道这个容器了，空括号先到，等他们自己填。若只提炼出“坐标飞入矩阵”，就会错过两场戏在观众脑子里承担的不同任务。

按历史发布版从标识到片尾走一遍。下表 75 个单元是可回看的讲解动作，包含同一长镜里的子动作。时间为近似分段，点击跳转至官方播放器，半秒起点向前取整。底图每 3 秒取一帧，关键处加密至 1 秒或 0.5 秒。单元间的文字说明含分析判断。源码链接是对应机制的检索入口，继承方法、重放素材和成片剪辑允许多对多。没有可靠对应时留待定。

## 先让熟悉乘法的人感到困惑

| 单元 | 回看区间（分秒） | 画面与动作 | 讲解任务与观察 | 对读源码 |
|---|---|---|---|---|
| L01 | [00:00–00:04](https://youtu.be/kYB8IZa5AuE?t=0) | 黑场过渡到居中的圆形标识与字标 | 旁白进入前先识别系列。品牌片头不直接移植到短片 | 待定 |
| L02 | [00:04–00:13](https://youtu.be/kYB8IZa5AuE?t=4) | 小号引文靠上，署名变黄，再加第二层注释 | 借双关让矩阵一词先有悬念，正文仍未开始 | [7-34](https://github.com/3b1b/videos/blob/31f8ffe785e860477a6051fde983c02c7d165bc2/_2016/eola/chapter3.py#L7-L34) |
| L03 | [00:13–00:29](https://youtu.be/kYB8IZa5AuE?t=13) | 上沿黄色题目，下方课堂角色，先对话再换思考气泡 | 借提问表明这一章的重要性。气泡占据原本的空场 | [35-61](https://github.com/3b1b/videos/blob/31f8ffe785e860477a6051fde983c02c7d165bc2/_2016/eola/chapter3.py#L35-L61) |
| L04 | [00:29–00:33](https://youtu.be/kYB8IZa5AuE?t=29) | 蓝网格独立铺开，标题缩短 | 提前预告将要看的对象，暂不教人读格子 | 待定 |
| L05 | [00:33–00:44](https://youtu.be/kYB8IZa5AuE?t=33) | 黑底算式居中，黄圈先取第一行的配对，再取第二行 | 让会机械乘法的人认出旧算法。保留这一画面供结尾回收 | [62-67](https://github.com/3b1b/videos/blob/31f8ffe785e860477a6051fde983c02c7d165bc2/_2016/eola/chapter3.py#L62-L67) |
| L06 | [00:44–00:50](https://youtu.be/kYB8IZa5AuE?t=44) | 算式撤掉，词组留在上方。下括号只括后半，出现函数一词 | 视觉拆词，先解释变换，再处理线性 | [76-150](https://github.com/3b1b/videos/blob/31f8ffe785e860477a6051fde983c02c7d165bc2/_2016/eola/chapter3.py#L76-L150) |
| L07 | [00:50–00:56](https://youtu.be/kYB8IZa5AuE?t=50) | 左列标量过中央函数，右侧换成各自的平方 | 先建立进与出的空间语法 | [76-150](https://github.com/3b1b/videos/blob/31f8ffe785e860477a6051fde983c02c7d165bc2/_2016/eola/chapter3.py#L76-L150) |
| L08 | [00:56–01:03](https://youtu.be/kYB8IZa5AuE?t=56) | 同一位置换成列向量，左右用不同色的小标签 | 变了输入类型，读图方向没变 | [76-150](https://github.com/3b1b/videos/blob/31f8ffe785e860477a6051fde983c02c7d165bc2/_2016/eola/chapter3.py#L76-L150) |
| L09 | [01:03–01:11](https://youtu.be/kYB8IZa5AuE?t=63) | 切回课堂，问题从学生侧出现，回答气泡换边 | 替观众提出用两个词称呼同一件事的疑问 | [151-177](https://github.com/3b1b/videos/blob/31f8ffe785e860477a6051fde983c02c7d165bc2/_2016/eola/chapter3.py#L151-L177) |
| L10 | [01:11–01:17](https://youtu.be/kYB8IZa5AuE?t=71) | 回答中只有少数字变色，接回网格 | 把术语选择落到即将发生的运动 | [151-177](https://github.com/3b1b/videos/blob/31f8ffe785e860477a6051fde983c02c7d165bc2/_2016/eola/chapter3.py#L151-L177) |

## 一支箭头怎样变成整个平面

| 单元 | 回看区间（分秒） | 画面与动作 | 讲解任务与观察 | 对读源码 |
|---|---|---|---|---|
| L11 | [01:17–01:29](https://youtu.be/kYB8IZa5AuE?t=77) | 原点不动，黄输入与紫色输出有先后，带标签的箭头之间出现过渡 | 先跟一支箭头，避免一上来寻找全平面的规律 | [213-239](https://github.com/3b1b/videos/blob/31f8ffe785e860477a6051fde983c02c7d165bc2/_2016/eola/chapter3.py#L213-L239) |
| L12 | [01:29–01:32](https://youtu.be/kYB8IZa5AuE?t=89) | 箭柄从中心放射，密集端点用连续色相区分 | 数量突然扩大，放射状密度本身成为问题 | [240-285](https://github.com/3b1b/videos/blob/31f8ffe785e860477a6051fde983c02c7d165bc2/_2016/eola/chapter3.py#L240-L285) |
| L13 | [01:32–01:45](https://youtu.be/kYB8IZa5AuE?t=92) | 放射束整体偏转变形，随后回到展开状态 | 同一映射作用于所有箭头。边缘越框用来表达延展 | [240-285](https://github.com/3b1b/videos/blob/31f8ffe785e860477a6051fde983c02c7d165bc2/_2016/eola/chapter3.py#L240-L285) |
| L14 | [01:45–01:52](https://youtu.be/kYB8IZa5AuE?t=105) | 箭柄收掉，保留末端的彩点 | 先交代点的身份，减掉交叉的线 | [286-302](https://github.com/3b1b/videos/blob/31f8ffe785e860477a6051fde983c02c7d165bc2/_2016/eola/chapter3.py#L286-L302) |
| L15 | [01:52–01:59](https://youtu.be/kYB8IZa5AuE?t=112) | 点阵一起错动、变得稀疏，随后退场 | 点看得清，但点间区域没有取样 | [298-302](https://github.com/3b1b/videos/blob/31f8ffe785e860477a6051fde983c02c7d165bc2/_2016/eola/chapter3.py#L298-L302) |
| L16 | [01:59–02:07](https://youtu.be/kYB8IZa5AuE?t=119) | 用连续网格接替离散点，格子整体倾斜 | 升级表示的理由是看见点与点之间 | [303-320](https://github.com/3b1b/videos/blob/31f8ffe785e860477a6051fde983c02c7d165bc2/_2016/eola/chapter3.py#L303-L320) |
| L17 | [02:07–02:15](https://youtu.be/kYB8IZa5AuE?t=127) | 倾斜网格下方还能看见原来的方格 | 给出原位置的参照。这里是对象变形，镜头坐标保持稳定 | [321-331](https://github.com/3b1b/videos/blob/31f8ffe785e860477a6051fde983c02c7d165bc2/_2016/eola/chapter3.py#L321-L331) |
| L18 | [02:15–02:23](https://youtu.be/kYB8IZa5AuE?t=135) | 全屏直格弯成几组曲线，白轴仍能辨认 | 先扩大变换的可能范围 | [332-362](https://github.com/3b1b/videos/blob/31f8ffe785e860477a6051fde983c02c7d165bc2/_2016/eola/chapter3.py#L332-L362) |
| L19 | [02:23–02:32](https://youtu.be/kYB8IZa5AuE?t=143) | 曲线出现圈套与局部挤压，随后换形 | 漂亮的复杂变化让后面筛选线性有了必要 | [332-362](https://github.com/3b1b/videos/blob/31f8ffe785e860477a6051fde983c02c7d165bc2/_2016/eola/chapter3.py#L332-L362) |

## 连续三次检验线性

| 单元 | 回看区间（分秒） | 画面与动作 | 讲解任务与观察 | 对读源码 |
|---|---|---|---|---|
| L20 | [02:32–02:40](https://youtu.be/kYB8IZa5AuE?t=152) | 回到上方词组，着色与括号换到前半，中央出现疑问 | 把前面暂缓的问题取回来 | [363-392](https://github.com/3b1b/videos/blob/31f8ffe785e860477a6051fde983c02c7d165bc2/_2016/eola/chapter3.py#L363-L392) |
| L21 | [02:40–02:50](https://youtu.be/kYB8IZa5AuE?t=160) | 斜格铺满，直线说明和指向原点的标记先后上场 | 建立两项候选检查，先看方向再看固定点 | [393-423](https://github.com/3b1b/videos/blob/31f8ffe785e860477a6051fde983c02c7d165bc2/_2016/eola/chapter3.py#L393-L423) |
| L22 | [02:50–02:57](https://youtu.be/kYB8IZa5AuE?t=170) | 复位到直格，变成波浪格，红色文字判错 | 第一种失败很明显，直线弯曲 | [451-469](https://github.com/3b1b/videos/blob/31f8ffe785e860477a6051fde983c02c7d165bc2/_2016/eola/chapter3.py#L451-L469) |
| L23 | [02:57–03:02.50](https://youtu.be/kYB8IZa5AuE?t=177) | 直格斜移后交点离开画面中心，红字换成原点问题 | 这次线仍直，只改变判错依据 | [470-482](https://github.com/3b1b/videos/blob/31f8ffe785e860477a6051fde983c02c7d165bc2/_2016/eola/chapter3.py#L470-L482) |
| L24 | [03:02.50–03:09.50](https://youtu.be/kYB8IZa5AuE?t=182) | 重来，横竖线还直，疏密已变，原点未动 | 给出看似能通过的例子，保留误判机会 | [483-492](https://github.com/3b1b/videos/blob/31f8ffe785e860477a6051fde983c02c7d165bc2/_2016/eola/chapter3.py#L483-L492) |
| L25 | [03:09.50–03:11.50](https://youtu.be/kYB8IZa5AuE?t=189) | 复位后画一条黄对角线，横竖格暂不动 | 同一个变换换一条测试线。先让人确认它原来直 | [493-507](https://github.com/3b1b/videos/blob/31f8ffe785e860477a6051fde983c02c7d165bc2/_2016/eola/chapter3.py#L493-L507) |
| L26 | [03:11.50–03:17](https://youtu.be/kYB8IZa5AuE?t=191) | 对角线和网格同步变形，黄线弯成 S 形，红字随后出现 | 让判断落在弯曲处。只看两族格线不充分 | [483-507](https://github.com/3b1b/videos/blob/31f8ffe785e860477a6051fde983c02c7d165bc2/_2016/eola/chapter3.py#L483-L507) |
| L27 | [03:17–03:24](https://youtu.be/kYB8IZa5AuE?t=197) | 换成平行等距的斜格，中间文字逐项提亮 | 提炼可以继续用的视觉特征 | [509-531](https://github.com/3b1b/videos/blob/31f8ffe785e860477a6051fde983c02c7d165bc2/_2016/eola/chapter3.py#L509-L531) |
| L28 | [03:24–03:29](https://youtu.be/kYB8IZa5AuE?t=204) | 网格绕中心旋转，淡出 | 变了方向，仍能用刚才的特征检查 | [532-542](https://github.com/3b1b/videos/blob/31f8ffe785e860477a6051fde983c02c7d165bc2/_2016/eola/chapter3.py#L532-L542) |
| L29 | [03:29–03:34](https://youtu.be/kYB8IZa5AuE?t=209) | 另一组格线短暂高度压密，随后展开成菱格 | 下一步要靠少量数字描述整个画面 | [543-576](https://github.com/3b1b/videos/blob/31f8ffe785e860477a6051fde983c02c7d165bc2/_2016/eola/chapter3.py#L543-L576) |
| L30 | [03:34–03:40](https://youtu.be/kYB8IZa5AuE?t=214) | 菱格保持，绿色提问占据上部 | 从判断类型转到怎样记录 | [543-576](https://github.com/3b1b/videos/blob/31f8ffe785e860477a6051fde983c02c7d165bc2/_2016/eola/chapter3.py#L543-L576) |
| L31 | [03:40–03:50](https://youtu.be/kYB8IZa5AuE?t=220) | 背景压暗，中间两列坐标之间空出映射位置 | 把未知问题精确地放在画中 | [543-576](https://github.com/3b1b/videos/blob/31f8ffe785e860477a6051fde983c02c7d165bc2/_2016/eola/chapter3.py#L543-L576) |

## 两根基向量替代无穷多落点

| 单元 | 回看区间（分秒） | 画面与动作 | 讲解任务与观察 | 对读源码 |
|---|---|---|---|---|
| L32 | [03:50–03:59](https://youtu.be/kYB8IZa5AuE?t=230) | 网格复位，绿和红两根短基向量在原点出现，随格移动 | 从无穷多点收缩到两个可追踪对象 | [577-600](https://github.com/3b1b/videos/blob/31f8ffe785e860477a6051fde983c02c7d165bc2/_2016/eola/chapter3.py#L577-L600) |
| L33 | [03:59–04:05](https://youtu.be/kYB8IZa5AuE?t=239) | 回到未变形网格，加入黄向量 (−1,2)，侧边贴坐标 | 先选有负系数的例子 | [644-669](https://github.com/3b1b/videos/blob/31f8ffe785e860477a6051fde983c02c7d165bc2/_2016/eola/chapter3.py#L644-L669) |
| L34 | [04:05–04:11](https://youtu.be/kYB8IZa5AuE?t=245) | 角落写出分解，绿红方向的分量配合黄箭头 | 把 −1 和 2 与将要保留的操作绑定 | [670-702](https://github.com/3b1b/videos/blob/31f8ffe785e860477a6051fde983c02c7d165bc2/_2016/eola/chapter3.py#L670-L702) |
| L35 | [04:11–04:14](https://youtu.be/kYB8IZa5AuE?t=251) | 网格连同三根箭头一起动，角落原分解留在屏幕坐标 | 不动的等式承担变形前的记忆 | [601-643](https://github.com/3b1b/videos/blob/31f8ffe785e860477a6051fde983c02c7d165bc2/_2016/eola/chapter3.py#L601-L643) |
| L36 | [04:14–04:27](https://youtu.be/kYB8IZa5AuE?t=254) | 斜格上标出两根基向量的新位置。绿、红分量先后伸缩移接到黄端点 | 用旧系数重走一遍新路径，黄端点提供可检验的目标 | [670-702](https://github.com/3b1b/videos/blob/31f8ffe785e860477a6051fde983c02c7d165bc2/_2016/eola/chapter3.py#L670-L702) |
| L37 | [04:27–04:51](https://youtu.be/kYB8IZa5AuE?t=267) | 第二行关系式显现，格线、原等式、端点长期共存 | 给观众在变形前后比对系数的时间。没有必要让网格一直转 | [703-724](https://github.com/3b1b/videos/blob/31f8ffe785e860477a6051fde983c02c7d165bc2/_2016/eola/chapter3.py#L703-L724) |
| L38 | [04:51–04:57](https://youtu.be/kYB8IZa5AuE?t=291) | 绿色落点先带出坐标，红色落点接着带出另一列 | 数字沿着对象身份进入算式 | [725-764](https://github.com/3b1b/videos/blob/31f8ffe785e860477a6051fde983c02c7d165bc2/_2016/eola/chapter3.py#L725-L764) |
| L39 | [04:57–05:12](https://youtu.be/kYB8IZa5AuE?t=297) | 顶端两列按原来的 −1 与 2 组合，逐行展开 | 例子落地为 (5,2)，观众能回图检查 | [725-764](https://github.com/3b1b/videos/blob/31f8ffe785e860477a6051fde983c02c7d165bc2/_2016/eola/chapter3.py#L725-L764) |
| L40 | [05:12–05:28](https://youtu.be/kYB8IZa5AuE?t=312) | 保留完整计算与黄箭头，随后从原格再演一次 | 同一结果经由计算和运动得到 | [601-764](https://github.com/3b1b/videos/blob/31f8ffe785e860477a6051fde983c02c7d165bc2/_2016/eola/chapter3.py#L601-L764) |
| L41 | [05:28–05:36](https://youtu.be/kYB8IZa5AuE?t=328) | 彩点还原成密集箭束，映射后只剩两根基向量 | 把第一次觉得太多的箭头压缩成两个记录 | [765-793](https://github.com/3b1b/videos/blob/31f8ffe785e860477a6051fde983c02c7d165bc2/_2016/eola/chapter3.py#L765-L793) |
| L42 | [05:36–05:39](https://youtu.be/kYB8IZa5AuE?t=336) | 短暂切走网格，提出脱离观看推算的挑战 | 明确取消哪种帮助 | [794-803](https://github.com/3b1b/videos/blob/31f8ffe785e860477a6051fde983c02c7d165bc2/_2016/eola/chapter3.py#L794-L803) |

## 把落点收进矩阵

| 单元 | 回看区间（分秒） | 画面与动作 | 讲解任务与观察 | 对读源码 |
|---|---|---|---|---|
| L43 | [05:39–05:45](https://youtu.be/kYB8IZa5AuE?t=339) | 两根基向量的去向放在顶部，左下换成一般坐标 | 以字母替换之前的具体输入 | [804-850](https://github.com/3b1b/videos/blob/31f8ffe785e860477a6051fde983c02c7d165bc2/_2016/eola/chapter3.py#L804-L850) |
| L44 | [05:45–05:54](https://youtu.be/kYB8IZa5AuE?t=345) | 右下小图召回黄箭头，逐项加入两列的倍数 | 缩小复习镜头，给符号推演腾位置 | [804-850](https://github.com/3b1b/videos/blob/31f8ffe785e860477a6051fde983c02c7d165bc2/_2016/eola/chapter3.py#L804-L850) |
| L45 | [05:54–06:05](https://youtu.be/kYB8IZa5AuE?t=354) | 一般式合并输出，彩色箭束短暂叠回公式 | 验证推导覆盖了整束输入 | [804-850](https://github.com/3b1b/videos/blob/31f8ffe785e860477a6051fde983c02c7d165bc2/_2016/eola/chapter3.py#L804-L850) |
| L46 | [06:05–06:13](https://youtu.be/kYB8IZa5AuE?t=365) | 切回全屏正格，绿红基随新变换移动 | 换数值以防把上一组答案记成定义 | [851-918](https://github.com/3b1b/videos/blob/31f8ffe785e860477a6051fde983c02c7d165bc2/_2016/eola/chapter3.py#L851-L918) |
| L47 | [06:13–06:20](https://youtu.be/kYB8IZa5AuE?t=373) | 依次在绿色和红色落点写 (3,−2)、(2,1) | 停在原位，等两组数都能读清 | [862-918](https://github.com/3b1b/videos/blob/31f8ffe785e860477a6051fde983c02c7d165bc2/_2016/eola/chapter3.py#L862-L918) |
| L48 | [06:20–06:23](https://youtu.be/kYB8IZa5AuE?t=380) | 两个坐标向中上方靠拢，共用一对方括号，格线随后退掉 | 先完成收纳，再清除坐标背景 | [862-918](https://github.com/3b1b/videos/blob/31f8ffe785e860477a6051fde983c02c7d165bc2/_2016/eola/chapter3.py#L862-L918) |
| L49 | [06:23–06:35](https://youtu.be/kYB8IZa5AuE?t=383) | 左上出现矩阵规格，下方两支黄指示箭头指向分别圈出的列 | 先看列的来源，再命名这组记号 | [919-958](https://github.com/3b1b/videos/blob/31f8ffe785e860477a6051fde983c02c7d165bc2/_2016/eola/chapter3.py#L919-L958) |
| L50 | [06:35–06:49](https://youtu.be/kYB8IZa5AuE?t=395) | 右侧补入 (5,7)，下方按两列分别乘 5、7 | 与片头相同的输入，切换读法 | [959-1004](https://github.com/3b1b/videos/blob/31f8ffe785e860477a6051fde983c02c7d165bc2/_2016/eola/chapter3.py#L959-L1004) |
| L51 | [06:49–06:56](https://youtu.be/kYB8IZa5AuE?t=409) | 小网格短时返回，随后只留算式 | 提示每一项是基向量贡献 | [959-1032](https://github.com/3b1b/videos/blob/31f8ffe785e860477a6051fde983c02c7d165bc2/_2016/eola/chapter3.py#L959-L1032) |
| L52 | [06:56–07:02](https://youtu.be/kYB8IZa5AuE?t=416) | 换为字母矩阵，颜色继续按列分 | 具体落点升为变量，布局不重学 | [1060-1064](https://github.com/3b1b/videos/blob/31f8ffe785e860477a6051fde983c02c7d165bc2/_2016/eola/chapter3.py#L1060-L1064) |
| L53 | [07:02–07:18](https://youtu.be/kYB8IZa5AuE?t=422) | 小图放在字母矩阵下方，基向量落点顺次标注 | 再取回被字母遮住的含义 | [862-918](https://github.com/3b1b/videos/blob/31f8ffe785e860477a6051fde983c02c7d165bc2/_2016/eola/chapter3.py#L862-L918) |
| L54 | [07:18–07:38](https://youtu.be/kYB8IZa5AuE?t=438) | 撤图，输入变为 (x,y)，乘积与展开项从第二行生长 | 动手算过才概括为任意输入 | [959-1032](https://github.com/3b1b/videos/blob/31f8ffe785e860477a6051fde983c02c7d165bc2/_2016/eola/chapter3.py#L959-L1032) |
| L55 | [07:38–07:49](https://youtu.be/kYB8IZa5AuE?t=458) | 相同元素改排为水平等式，中间两列的线性组合被下括号托住 | 惯用简写与坐标展开之间，特意保留可解释的一步 | [1033-1064](https://github.com/3b1b/videos/blob/31f8ffe785e860477a6051fde983c02c7d165bc2/_2016/eola/chapter3.py#L1033-L1064) |

## 旋转、剪切与反向推演

| 单元 | 回看区间（分秒） | 画面与动作 | 讲解任务与观察 | 对读源码 |
|---|---|---|---|---|
| L56 | [07:49–08:03](https://youtu.be/kYB8IZa5AuE?t=469) | 网格重回全幅，角落矩阵与输入不动，两个分量搭出黄色结果 | 字母之后回到可复算的数例 | [1065-1180](https://github.com/3b1b/videos/blob/31f8ffe785e860477a6051fde983c02c7d165bc2/_2016/eola/chapter3.py#L1065-L1180) |
| L57 | [08:03–08:05.50](https://youtu.be/kYB8IZa5AuE?t=483) | 左上留空矩阵括号，原点只有两根单位向量 | 先展示待填的位置。此时没有黄色测试箭头 | [1181-1200](https://github.com/3b1b/videos/blob/31f8ffe785e860477a6051fde983c02c7d165bc2/_2016/eola/chapter3.py#L1181-L1200) |
| L58 | [08:05.50–08:11](https://youtu.be/kYB8IZa5AuE?t=485) | 网格转动，括号固定。约 487.51 秒转毕，下面才写旋转说明 | 用固定物分清整个空间旋转与相机旋转 | [1201-1206](https://github.com/3b1b/videos/blob/31f8ffe785e860477a6051fde983c02c7d165bc2/_2016/eola/chapter3.py#L1201-L1206) |
| L59 | [08:11–08:15](https://youtu.be/kYB8IZa5AuE?t=491) | 绿色坐标在上方落点写出，随后数字飞向第一列，坐标括号退场 | 听完这一列再看它归位 | [1207-1222](https://github.com/3b1b/videos/blob/31f8ffe785e860477a6051fde983c02c7d165bc2/_2016/eola/chapter3.py#L1207-L1222) |
| L60 | [08:15–08:18](https://youtu.be/kYB8IZa5AuE?t=495) | 红色坐标在左侧落点写出，再填第二列 | 重复已经学会的读法，弱化非目标 | [1207-1222](https://github.com/3b1b/videos/blob/31f8ffe785e860477a6051fde983c02c7d165bc2/_2016/eola/chapter3.py#L1207-L1222) |
| L61 | [08:18–08:24.50](https://youtu.be/kYB8IZa5AuE?t=498) | 完整矩阵保持，口头按列重读。随后网格复位 | 只需沿同一条路径核对一次 | [1223-1237](https://github.com/3b1b/videos/blob/31f8ffe785e860477a6051fde983c02c7d165bc2/_2016/eola/chapter3.py#L1223-L1237) |
| L62 | [08:24.50–08:32](https://youtu.be/kYB8IZa5AuE?t=504) | 黄向量入场，连同正格重做旋转，左上补一般输入 | 验证刚才填好的矩阵能做什么 | [1225-1240](https://github.com/3b1b/videos/blob/31f8ffe785e860477a6051fde983c02c7d165bc2/_2016/eola/chapter3.py#L1225-L1240) |
| L63 | [08:32–08:38](https://youtu.be/kYB8IZa5AuE?t=512) | 换为剪切，仍保留空括号、基向量和下方名称 | 复用取景，把注意力交给哪根箭头没有变 | [1241-1246](https://github.com/3b1b/videos/blob/31f8ffe785e860477a6051fde983c02c7d165bc2/_2016/eola/chapter3.py#L1241-L1246) |
| L64 | [08:38–08:56](https://youtu.be/kYB8IZa5AuE?t=518) | 两列相继填入，复位并加入黄向量，再次剪切 | 把识别固定方向转成一列不变的预测 | [1181-1246](https://github.com/3b1b/videos/blob/31f8ffe785e860477a6051fde983c02c7d165bc2/_2016/eola/chapter3.py#L1181-L1246) |
| L65 | [08:56–09:01](https://youtu.be/kYB8IZa5AuE?t=536) | 切黑只留一句逆向提问，稍后网格与矩阵浮现 | 直接调换已知与未知 | [1247-1256](https://github.com/3b1b/videos/blob/31f8ffe785e860477a6051fde983c02c7d165bc2/_2016/eola/chapter3.py#L1247-L1256) |
| L66 | [09:01–09:12](https://youtu.be/kYB8IZa5AuE?t=541) | 先出矩阵与正格，留出观察两列的窗口 | 这一次先读数，再推空间 | [1252-1256](https://github.com/3b1b/videos/blob/31f8ffe785e860477a6051fde983c02c7d165bc2/_2016/eola/chapter3.py#L1252-L1256) |
| L67 | [09:12–09:23](https://youtu.be/kYB8IZa5AuE?t=552) | 两列标记从角落到基向量，格线在 555 秒附近压密又展开 | 注意途中近似成线只是过渡，终态仍为平面 | [1077-1157](https://github.com/3b1b/videos/blob/31f8ffe785e860477a6051fde983c02c7d165bc2/_2016/eola/chapter3.py#L1077-L1157) |
| L68 | [09:23–09:27](https://youtu.be/kYB8IZa5AuE?t=563) | 第二个矩阵出现，两列互为相反数，黄字提示相关 | 只换列的关系，让观众猜终态 | [1257-1270](https://github.com/3b1b/videos/blob/31f8ffe785e860477a6051fde983c02c7d165bc2/_2016/eola/chapter3.py#L1257-L1270) |
| L69 | [09:27–09:45](https://youtu.be/kYB8IZa5AuE?t=567) | 网格逐渐贴到同一直线，约 572 秒后一直保持到总结前 | 以终态对照上一镜的瞬间压密，说明退化 | [1257-1270](https://github.com/3b1b/videos/blob/31f8ffe785e860477a6051fde983c02c7d165bc2/_2016/eola/chapter3.py#L1257-L1270) |

## 回放与片尾

| 单元 | 回看区间（分秒） | 画面与动作 | 讲解任务与观察 | 对读源码 |
|---|---|---|---|---|
| L70 | [09:45–10:05](https://youtu.be/kYB8IZa5AuE?t=585) | 回放平行与等距标注，再回放两列来源 | 按解释顺序快速取回图像 | [509-531](https://github.com/3b1b/videos/blob/31f8ffe785e860477a6051fde983c02c7d165bc2/_2016/eola/chapter3.py#L509-L531) |
| L71 | [10:05–10:16](https://youtu.be/kYB8IZa5AuE?t=605) | 圈列、水平等式及中间括号接续出现 | 用已经讲过的形状代替重新讲解 | [919-1064](https://github.com/3b1b/videos/blob/31f8ffe785e860477a6051fde983c02c7d165bc2/_2016/eola/chapter3.py#L919-L1064) |
| L72 | [10:16–10:28](https://youtu.be/kYB8IZa5AuE?t=616) | 矩阵在角落，网格变形并留下两列的落点 | 最后一次用两项记录整幅运动 | [1065-1157](https://github.com/3b1b/videos/blob/31f8ffe785e860477a6051fde983c02c7d165bc2/_2016/eola/chapter3.py#L1065-L1157) |
| L73 | [10:28–10:42](https://youtu.be/kYB8IZa5AuE?t=628) | 切到系列目录，章节依次累加 | 此处是导航，密集文字不再承担即时推理 | 待定 |
| L74 | [10:42–10:51](https://youtu.be/kYB8IZa5AuE?t=642) | 小窗里两个矩阵配两次变形，所列源码只确认标题与外框 | 下一问来自把刚学会的动作连续做两次 | [1271-1282](https://github.com/3b1b/videos/blob/31f8ffe785e860477a6051fde983c02c7d165bc2/_2016/eola/chapter3.py#L1271-L1282) |
| L75 | [10:51–10:58.12](https://youtu.be/kYB8IZa5AuE?t=651) | 黑底补充正式的可加性与齐次性，至片尾 | 给愿意暂停的人保留严格表述。短片可将其移至附文 | [1283-1315](https://github.com/3b1b/videos/blob/31f8ffe785e860477a6051fde983c02c7d165bc2/_2016/eola/chapter3.py#L1283-L1315) |

## 两次收列如何不同

| 对照 | [373–383 秒](https://youtu.be/kYB8IZa5AuE?t=373) | [483–504 秒](https://youtu.be/kYB8IZa5AuE?t=483) |
|---|---|---|
| 观众手里有什么 | 已经知道两根基向量足够，还缺收纳方法 | 已认识矩阵，想预测旋转的具体四个数 |
| 暂时固定什么 | 变形后的两根箭头与独立坐标 | 屏幕左上角空括号。网格动时它不动 |
| 转场中间帧 | 380.50 秒两组数字还在斜格里，381.00 秒共用括号，381.50 秒网格已退 | 493.02 秒第一列在途中，493.52 秒落稳。约 497.52 秒第二列仍在过渡，498.02 秒到位 |
| 源码区别 | [合并两对括号与数字](https://github.com/3b1b/videos/blob/31f8ffe785e860477a6051fde983c02c7d165bc2/_2016/eola/chapter3.py#L883-L917) | [坐标数字移动，原括号淡出](https://github.com/3b1b/videos/blob/31f8ffe785e860477a6051fde983c02c7d165bc2/_2016/eola/chapter3.py#L1207-L1222) |
| 可迁移的决定 | 第一次先看见散件，再发明共同符号 | 第二次把符号留空，测试能否填回去 |

## 两处需要保留的数学边界

- [182–196 秒](https://youtu.be/kYB8IZa5AuE?t=182) 的反例沿横、纵方向分别非线性重排位置。横线、竖线仍然直，原点也不动。斜线显出破绽。这里的可视检查不是完整定义。线性要求加法和标量乘法都保持，退化时一条直线还可能落成一个点。
- [552–583 秒](https://youtu.be/kYB8IZa5AuE?t=552) 的第一组列为 (1,2) 和 (3,1)，行列式 −5。第二组列 (2,1) 和 (−2,−1) 相关，秩为 1。两段途中都可以看见网格收窄。只有后一段的终态停在直线上。检查运动时必须区分插值经过的画面和命题声称的结果。

[接着看六个两分钟连续段落](02-sequences.md) · [回到研究首页](README.md)
