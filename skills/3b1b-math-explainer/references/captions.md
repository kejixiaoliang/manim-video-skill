# 一个口播真源，两次独立核对

## 先准备声音

遇到「先猜，揭晓，再回看」的段落，可把结果词与复看提示分开录，试听后按词尾和下一次开口定间隔。检查问句、最后一帧未揭晓的画面、结果词和下一条指令。若连续说更自然，保留连续录音。详见[运镜与口播](camera-and-voice.md)。

优先使用项目已经选定的音色、语速和已有音频。若有本地配音脚本，先看该项目的约定、供应商接口和可用权限。只在需要时按既有授权合成变更的段落。没有服务就标出缺项。密钥、声音样本和未经授权的音频留在本机。保存每段 WAV 哈希、实际音色、参数和对应字词时间。写好 π、小数、负号与单位的自然读法后，把同一份文本交给语音和字幕。

音频时长不代表每个字的落点。按真实字词、强制对齐或单独短句记录时间。先在实际声音里标出对象、操作、结果，再安排动作。视频动作可跨字幕，字幕切换无需强制换画面。

## 有单声道 PCM16 WAV 与字词对齐时

脚本全部离线。在作品目录准备下列文件。clip id 为字母数字、下划线或连字符。所有时刻单位是秒，时间线为绝对时间，词与 caption-plan 是相对本段起点。示意中的 SHA-256 和数值要换成实测值。

- `narration.json` 为数组，每项形如 `{"id":"01","text":"看，变了。","chunks":["看，","变了。"]}`。chunks 可选，显式拆分的内容逐字拼回 text，标点也保留。
- `timeline.json` 为同顺序数组，每项形如 `{"id":"01","start":0.0,"end":1.6}`，不能截断 WAV 或相互覆盖。
- `audio/01.wav` 与 `audio/alignments/01.json` 同源。对齐格式由 [subtitles.py](../assets/subtitles.py) 读取。多段保持采样率相同。

```json
{
  "source_text": "看，变了。",
  "duration": 1.5,
  "audio_sha256": "填写实际 WAV 的 SHA-256",
  "sentences": [{"words": [
    {"word":"看","startTime":0.1,"endTime":0.4},
    {"word":"变了","startTime":0.65,"endTime":1.3}
  ]}]
}
```

在技能目录执行下面命令，将路径换为作品目录与新的空输出位置。

```sh
python scripts/build_track.py work work/track
python scripts/validate_caption_text.py work/narration.json --captions work/track/caption-plan.json --alignments work/audio/alignments
```

[build_track.py](../scripts/build_track.py) 生成 voice.wav、subtitles.srt、分段 caption-plan.json 和全局 captions.json。它核对源 WAV 哈希与长度，用实际词边界生成字幕。自动拆句仅按部分中文标点和字符数粗分。放不下就按词边界提供 chunks，不能割开一个计时词或压字。对齐时允许供应商省略标点，屏幕上仍取原文。没有实测词时刻时，不能编造对齐文件。改用已有的独立短句音轨及其真实起止时间，并注明精度。

[validate_caption_text.py](../scripts/validate_caption_text.py) 也接受 `{"01":["看，","变了。"]}` 这样的纯文本计划，不加 `--alignments` 只核对文字和已提供时间的基本合法性。它不会识别音频或屏幕上的字。

## 合成后再看一遍

若最终文件为深色底、亮字、横屏固定帧率、单独干声无配乐，且底部 16% 仅放烧录字幕、上方 3% 为空带，可运行 [check_release.py](../scripts/check_release.py)。它比较全局切片、SRT、源 WAV 与编码音轨，扫描每帧字幕区亮像素、左右边界与空带，要求音轨相关峰偏移不超过一帧。短片音频会读入内存。它无法识别字形或判断音色自然度。换底色、配乐、竖屏、字幕区比例或字幕格式时，应针对这些条件调整或替换检查。

```sh
python scripts/check_release.py work/movie.mp4 work work/track
```

字幕字体、字号、水平对齐和基线固定，始终一行。可用 ASS 关闭自动换行。每行先按实际字体测宽，预留左右边距，禁用局部样式和换行控制符。下方约 16% 和其上约 3% 空带可作横屏起点。底部只读旁白，图内注释归到对象身边。

对最终编码逐句对比源文字、SRT/ASS 和实际屏幕。另查字幕在发音起止处的出现与消失，检查中文、π、负号、边界、最低标记和空带。核对实际音轨与原 WAV，可用归一化波形相关性定位每段，再听看关键转换。音轨定位、文字拼接、画面可读和听感分别记录。
