# Membuat suara narasi per adegan (edge-tts, cadangan gTTS) lalu menyatukannya sesuai waktu adegan.
import asyncio, json, subprocess
shots = json.load(open('shots.json'))
total = sum(s['d'] for s in shots)

async def tts(i, text):
    f = f'a{i}.mp3'
    try:
        import edge_tts
        await edge_tts.Communicate(text, 'id-ID-ArdiNeural').save(f)
    except Exception as err:
        print('edge-tts gagal, pakai gTTS:', err)
        from gtts import gTTS
        gTTS(text, lang='id').save(f)
    return f

def dur(f):
    return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f]))

async def main():
    files = [await tts(i, s['txt']) for i, s in enumerate(shots)]
    inputs, filt, start = [], [], 0.0
    for i, (s, f) in enumerate(zip(shots, files)):
        tempo = min(1.5, max(1.0, dur(f) / (s['d'] - 0.4)))
        inputs += ['-i', f]
        filt.append(f'[{i}:a]atempo={tempo:.3f},adelay={int((start + 0.15) * 1000)}:all=1[a{i}]')
        start += s['d']
    mix = ''.join(f'[a{i}]' for i in range(len(shots))) + f'amix=inputs={len(shots)}:normalize=0[out]'
    subprocess.check_call(['ffmpeg', '-y', *inputs, '-filter_complex', ';'.join(filt) + ';' + mix,
                           '-map', '[out]', '-t', str(total), 'narasi.m4a'])

asyncio.run(main())
