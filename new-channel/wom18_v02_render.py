"""Render only replacement cards; the subtitle reviewer uses the original libass style."""
import subprocess
import imageio_ffmpeg
from wom14_subcheck import STYLE
from wom18_voice import read,save
from wom18_render import FF, encoder, run
from wom18_v02_layout import V1,WORK,RECORD,SHOTS,board,TOP,CHRONO

# Acoustic DTW match against Kokoro's suffix, and VOICEVOX mora timings respectively.
CUE={'en':round((215.26595833333332+3.53)*30),'ja':round((219.53333333333333+3.257363229493804)*30)}

def render(lang,s,review=False):
    for location in [WORK,RECORD]:location.mkdir(parents=True,exist_ok=True)
    events={e['key']:e['frame'] for e in read(V1/lang/'records/phrase_events.json')}
    plan=read(V1/lang/'records/shot_plan.json')
    folder=WORK/f'{lang}_{s}'
    folder.mkdir(exist_ok=True,parents=True)
    for sh in plan:
        k=sh['key']
        if k not in SHOTS-{'H08-A'}:continue
        a,b=sh['start'],sh['end']
        target=folder/(k+('_sub' if review else '')+'.mp4')
        if target.exists():continue
        temp=target.with_suffix('.part.mp4')
        if review:
            srt=next((V1/'deliverables').glob(f'*_{lang}_*1080p30.srt'))
            filt=f"setpts=PTS+{a}/30/TB,subtitles='{srt}':original_size=1920x1080:force_style='{STYLE}',setpts=PTS-STARTPTS"
            args=[imageio_ffmpeg.get_ffmpeg_exe(),*FF[1:],'-i',folder/(k+'.mp4'),'-vf',filt]
        else:
            frames={a}
            for key in CHRONO+TOP.get(k,[])+(['added'] if k=='D_tl_all' else []):
                t=events[key]
                if a<=t<b:frames.update(range(t,min(b,t+9)))
            stages=sorted(frames)
            plates=folder/k
            plates.mkdir(exist_ok=True)
            listing=['ffconcat version 1.0']
            for first,last in zip(stages,stages[1:]+[b]):
                p=board(k,s,first,events)
                file=plates/f'{first}.png'
                p.im.save(file,compress_level=1)
                listing.extend([f"file '{file}'",'option framerate 30',f'duration {(last-first)/30:.9f}'])
            save(RECORD/f'{lang}_{s}_{k}.json',dict(last_plate=str(file),rows=p.metrics))
            listing.extend([f"file '{file}'",'option framerate 30'])
            lst=plates/'stages.ffconcat'
            lst.write_text('\n'.join(listing)+'\n')
            args=[*FF,'-safe','0','-f','concat','-i',lst,'-vf',
                  'fps=30,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p']
        enc=encoder(s)
        j=enc.index('-x264-params')+1
        enc[j]+=':sps-id=1'
        run([*args,'-r','30','-enc_time_base','1:30','-an','-frames:v',b-a,*enc,'-color_range','tv','-colorspace','bt709',
             '-color_primaries','bt709','-color_trc','bt709',temp])
        count=int(subprocess.check_output(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=nb_frames','-of','csv=p=0',temp]))
        assert count==b-a
        temp.replace(target)
        print(target.name,lang,s,flush=True)

if __name__=='__main__':
    for lang,s,sub in [('en',1,False),('ja',1,False),('en',1,True),('ja',1,True),('en',2,False)]:
        render(lang,s,sub)
