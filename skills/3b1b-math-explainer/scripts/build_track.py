"""Build mono PCM16 narration, exact SRT and edit data from measured local clips."""
import argparse
import hashlib
import json
import math
import wave
from pathlib import Path
from validate_caption_text import read, validate, align_captions


def stamp(t, unit=1000):
    hh, rest = divmod(round(t*unit),3600*unit)
    mm, rest = divmod(rest,60*unit)
    ss, frac = divmod(rest,unit)
    if unit == 100:
        return f"{hh}:{mm:02}:{ss:02}.{frac:02}"
    return f"{hh:02}:{mm:02}:{ss:02},{frac:03}"


def build(root, out):
    cues, timeline = read(root/'narration.json'), read(root/'timeline.json')
    ids = [c['id'] for c in cues]
    if not ids or ids != [t['id'] for t in timeline] or len(ids) != len(set(ids)):
        raise ValueError("Require unique clip IDs in narration order")
    plan, alignments, caps, clips = {}, {}, [], []
    hz, last = None, 0
    for cue, timing in zip(cues,timeline,strict=True):
        key, text = cue['id'], cue['text']
        if not isinstance(key,str) or not key or not all(k.isalnum() or k in '-_' for k in key):
            raise ValueError("Unsafe clip ID")
        if timing.get('text',text) != text:
            raise ValueError(f"{key}: stale timeline")
        wav = root/'audio'/f'{key}.wav'
        data = read(root/'audio'/'alignments'/f'{key}.json')
        if data.get('audio_sha256') != hashlib.sha256(wav.read_bytes()).hexdigest():
            raise ValueError(f"{key}: WAV differs from the aligned recording")
        with wave.open(str(wav),'rb') as clip:
            hz = hz or clip.getframerate()
            if (clip.getnchannels(),clip.getsampwidth(),clip.getframerate()) != (1,2,hz):
                raise ValueError("Provide mono PCM16 with one sample rate")
            n = clip.getnframes()
            if not n or not abs(n/hz-data['duration']) <= 1/hz:
                raise ValueError(f"{key}: WAV duration mismatch")
        start, end = timing['start'], timing['end']
        if not last <= start < end or not math.isfinite(end) or round(start*hz)+n > round(end*hz):
            raise ValueError(f"{key}: overlapping or truncated timeline")
        last = end
        clips.append((round(start*hz),wav,n))
        alignments[key] = data
        plan[key] = align_captions(text,data,cue.get('chunks'))
        for part in plan[key]:
            caps.append(dict(cue_id=key,text=part['text'],
                             **{k:start+part[k] for k in ('start','speech_end','end')}))
    validate(cues,plan,alignments)
    srt = []
    for i,c in enumerate(caps,1):
        if round(c['end']*1000) <= round(c['start']*1000):
            raise ValueError("Caption shorter than SRT precision")
        srt.append(f"{i}\n{stamp(c['start'])} --> {stamp(c['end'])}\n{c['text']}")
    out.mkdir(parents=True,exist_ok=False)
    with wave.open(str(out/'voice.wav'),'wb') as voice:
        voice.setparams((1,2,hz,0,'NONE','not compressed'))
        pos = 0
        for offset,path,n in clips:
            with wave.open(str(path),'rb') as clip:
                pcm = clip.readframes(n)
            if len(pcm) != 2*n:
                raise ValueError(f"Truncated audio {path.name}")
            voice.writeframesraw(bytes((offset-pos)*2))
            voice.writeframesraw(pcm)
            pos = offset+n
        voice.writeframesraw(bytes((round(last*hz)-pos)*2))
    for name,obj in [('caption-plan',plan),('captions',caps)]:
        (out/f'{name}.json').write_text(json.dumps(obj,ensure_ascii=False,indent=2),encoding='utf8')
    (out/'subtitles.srt').write_text('\n\n'.join(srt)+'\n',encoding='utf8')
    return caps


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('version',type=Path)
    p.add_argument('new_folder',type=Path)
    a = p.parse_args()
    print(len(build(a.version,a.new_folder)), "captions. Review actual font, layout and encoded audio.")
