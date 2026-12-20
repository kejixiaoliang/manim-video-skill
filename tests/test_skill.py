"""Offline regression tests. No credentials, speech service or LaTeX required."""
import hashlib
import json
import math
import sys
import tempfile
import unittest
import wave
from pathlib import Path

import av
import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT/'skills'/'3b1b-math-explainer'
sys.path[:0] = [str(SKILL/'scripts'),str(SKILL/'assets')]
from build_track import build
from check_release import track_data
from review_sequence import inspect
from subtitles import align_captions
from validate_caption_text import validate, read
from perimeter import area, plot
from phase import state
from components import conditional_counts, wave_values


class Captions(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.track = self.root/'track'
        self.cue = dict(id='a', text='来了，走吧。', chunks=['来了，','走吧。'])
        self.t = [dict(id='a', start=.2,end=1.3)]
        self.data = dict(source_text=self.cue['text'],duration=1.,sentences=[dict(words=[
            dict(word='来了',startTime=.1,endTime=.32),
            dict(word='走吧',startTime=.5,endTime=.94)])])
        (self.root/'audio/alignments').mkdir(parents=True)
        sound = self.root/'audio/a.wav'
        with wave.open(str(sound),'wb') as w:
            w.setparams((1,2,16000,0,'NONE',''))
            w.writeframes((np.sin(np.arange(16000)*.03)*2000).astype('<i2').tobytes())
        self.data['audio_sha256'] = hashlib.sha256(sound.read_bytes()).hexdigest()
        self.save()

    def save(self):
        for name,obj in [('audio/alignments/a',self.data),('narration',[self.cue]),('timeline',self.t)]:
            (self.root/(name+'.json')).write_text(json.dumps(obj),encoding='utf8')

    def test_roundtrip(self):
        caps = build(self.root,self.track)
        self.assertEqual(track_data(self.root,self.track)[1],caps)
        self.assertAlmostEqual(caps[0]['start'],.3)
        self.assertEqual(''.join(c['text'] for c in caps),self.cue['text'])
        with wave.open(str(self.track/'voice.wav')) as w:
            self.assertEqual(w.getnframes(),20800)
            self.assertFalse(any(w.readframes(3200)))
        with self.assertRaises(FileExistsError):
            build(self.root,self.track)

    def test_srt_change(self):
        build(self.root,self.track)
        srt = self.track/'subtitles.srt'
        srt.write_text(srt.read_text(encoding='utf8').replace('来了','到了'),encoding='utf8')
        with self.assertRaises(ValueError):
            track_data(self.root,self.track)

    def test_text_and_ids(self):
        for plan in ({}, {'a':['来了，走吧。'],'b':['多。']}, {'a':['来了走吧。']},
                     {'a':['来了，\n走吧。']}, {'a':['来了，','走吧。','']},
                     {'a':['来了，走吧。','走吧。']}):
            with self.subTest(plan=plan),self.assertRaises(ValueError):
                validate([self.cue],plan)
        for source in ([],[self.cue,self.cue]):
            with self.assertRaises(ValueError):
                validate(source,{'a':self.cue['chunks']})

    def test_json_duplicate_keys(self):
        path = self.root/'broken.json'
        path.write_text('{"a":1,"a":2}',encoding='utf8')
        with self.assertRaises(ValueError):
            read(path)

    def test_word_split(self):
        with self.assertRaises(ValueError):
            align_captions(self.cue['text'],self.data,['来','了，走吧。'])

    def test_invalid_words(self):
        for value in (.2, -.1, 1.1, float('nan')):
            self.data['sentences'][0]['words'][1]['startTime'] = value
            with self.assertRaises(ValueError):
                align_captions(self.cue['text'],self.data)

    def test_wrong_timestamp(self):
        parts = align_captions(self.cue['text'],self.data,self.cue['chunks'])
        parts[0]['start'] += .02
        with self.assertRaises(ValueError):
            validate([self.cue],{'a':parts},{'a':self.data})

    def test_truncated_timeline(self):
        self.t[0]['end'] = 1.1
        self.save()
        with self.assertRaises(ValueError):
            build(self.root,self.track)

    def test_wrong_recording(self):
        self.data['audio_sha256'] = '0'*64
        self.save()
        with self.assertRaises(ValueError):
            build(self.root,self.track)


class Models(unittest.TestCase):
    def test_square_and_trace(self):
        for w in np.linspace(2,6,101):
            d = abs(w-4)
            self.assertAlmostEqual(area(w),16-d*d)
            self.assertAlmostEqual(area(w),4*(4-d)+d*(4-d))
            self.assertAlmostEqual(plot(w)[1],plot(8-w)[1])
        self.assertGreater(plot(4)[1],plot(3.99)[1])

    def test_phase(self):
        for angle in np.linspace(-math.pi,math.pi,31):
            for delta in np.linspace(0,math.pi,13):
                joint,tip = state(angle,delta)
                self.assertAlmostEqual(np.linalg.norm(joint),1)
                self.assertAlmostEqual(np.linalg.norm(tip-joint),1)
                self.assertAlmostEqual(np.linalg.norm(tip),2*math.cos(delta/2))

    def test_other_examples(self):
        h,e = conditional_counts()
        self.assertEqual((len(h),len(e),len(h&e)),(20,32,16))
        xs = np.linspace(0,math.tau,87)
        a,b,s = wave_values(xs,.5)
        np.testing.assert_allclose(s,a+b)


class VideoReview(unittest.TestCase):
    def test_pts_roundtrip_and_hold(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            path = root/'test.mp4'
            with av.open(str(path),'w') as dest:
                stream = dest.add_stream('mpeg4',rate=15)
                stream.width,stream.height,stream.pix_fmt = 160,90,'yuv420p'
                for i in range(48):
                    pixels = np.zeros((90,160,3),np.uint8)
                    pixels[85:] = 255*(i%2)
                    if i > 36:
                        pixels[:30] = 255
                    f = av.VideoFrame.from_ndarray(pixels,format='rgb24')
                    for pkt in stream.encode(f):
                        dest.mux(pkt)
                for pkt in stream.encode():
                    dest.mux(pkt)
            a = inspect(path,root/'a.png',[.06,.66,2.66])
            b = inspect(path,root/'b.png',read(root/'a.json')['actual_s'])
            self.assertEqual(a['frame_numbers'],[1,10,40])
            self.assertEqual(a['frame_numbers'],b['frame_numbers'])
            self.assertEqual(len(a['low_motion_intervals_s']),1)
            self.assertGreater(a['low_motion_intervals_s'][0][1],2)
            with self.assertRaises(ValueError):
                inspect(path,root/'past.png',[5])


class Package(unittest.TestCase):
    def test_discovery(self):
        spec = yaml.safe_load((SKILL/'SKILL.md').read_text(encoding='utf8').split('---',2)[1])
        ui = yaml.safe_load((SKILL/'agents/openai.yaml').read_text(encoding='utf8'))
        self.assertEqual(spec['name'],SKILL.name)
        self.assertIn('$'+SKILL.name,ui['interface']['default_prompt'])

    def test_relative_references(self):
        import re
        for page in [ROOT/'README.md',*SKILL.rglob('*.md')]:
            for url in re.findall(r'\]\(([^)]+)\)',page.read_text(encoding='utf8')):
                if not url.startswith(('https://','#')):
                    target = (page.parent/url.split('#')[0]).resolve()
                    self.assertTrue(target.is_file() and target.is_relative_to(ROOT),str(target))


if __name__ == '__main__':
    unittest.main()
