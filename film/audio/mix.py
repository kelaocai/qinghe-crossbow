"""Mix at 48 kHz, with 1600 samples per frame at 30 fps."""
from pathlib import Path
import subprocess as sp
import numpy as np
import soundfile as sf
from scipy import signal
from scipy.ndimage import maximum_filter1d

ROOT = Path(__file__).resolve().parent
OUT = ROOT / ".build"
RATE = 48000
FRAMES = 375
T = np.arange(FRAMES * 1600) / RATE

def stem(name):
    x, sr = sf.read(ROOT / "tracks" / (name + ".flac"), always_2d=True)
    assert sr == RATE and x.shape == (1600*(330 if name == 'prologue' else FRAMES), 2)
    return x

def db(value):
    return 10**(value/20)

def envelope(points):
    return np.interp(T, *zip(*points))[:,None]

def presence(x):
    return signal.sosfiltfilt(signal.butter(2,[610,8900],btype='bandpass',fs=RATE,output='sos'),x,axis=0)

def room(x):
    # Coherent direct sound, soft diffuse first reflections. The low end stays centred.
    rng = np.random.default_rng(1704)
    s = signal.sosfilt(signal.butter(2,[275,6600],btype='bandpass',fs=RATE,output='sos'),x,axis=0)
    y = x.copy()
    for side in range(2):
        t = np.arange(round(.475*RATE))/RATE
        ir = rng.normal(size=len(t))*np.exp(-t/.082)*np.clip((t-.021)*64,0,1)
        ir *= .157/np.linalg.norm(ir)
        for ms, gain in [(9,.086),(17,-.08),(28,.064),(47,.061),(69,-.037)]:
            ir[round((ms+rng.uniform(-1.4,1.4))*RATE/1000)] += gain
        y[:,side] += signal.fftconvolve(s[:,side]*.4+s[:,1-side]*.6,ir)[:len(s)]
    return y

def master(x):
    # Shared, look-ahead gain protects the stereo image. Reserve headroom for AAC.
    peak = maximum_filter1d(np.abs(x).max(1),size=577,mode='nearest')
    gain = np.minimum(1.,.81/(peak+1e-10))
    gain = signal.lfilter([.004],[1,-.996],gain,zi=[.996*gain[0]])[0]
    y = x * gain[:,None]
    assert np.max(np.abs(y)) < .93
    return y

def mix(layout):
    # Six detail cuts, handle, fibre close-up, latch, release, tracking and impact.
    bed = stem('texture') * envelope([
        (0,.89),(2.16,.89),(2.29,.46),(3.16,.38),(4.19,.50),(4.43,.62),
        (5.22,.45),(5.67,.59),(5.97,.72),(6.12,.57),(6.35,.52),(6.57,.31),
        (8.98,.32),(9.23,.49),(9.84,.60),(10,.77),(10.29,.60),(10.57,.42),
        (10.88,.68),(11,.91),(12.5,.91)])
    foley = (stem('mechanism')*1.08 + stem('string')*.94
             + stem('flight_'+layout)*1.13 + stem('impact')*.97)
    fx = bed + room(foley)
    # Keep the drums in tempo. Only duck the score where a detail competes for space.
    dips = np.zeros_like(T)
    for time,lead,hold,tail,amount in [
        (.826,.027,.026,.092,1.2),(1.685,.044,.045,.118,1.3),
        (2.332,.045,.35,.31,2.1),(3.185,.064,.225,.34,4.2),
        (4.,.043,.32,.19,1.95),(4.336,.042,.139,.23,2.88),
        (5,.047,.09,.154,1.87),(5.327,.061,.191,.15,3.6),
        (6,.098,.283,.324,5.6),(6.681,.132,.103,.239,3.24),
        (7.317,.085,.032,.117,2.1),(7.57,.1,.107,.188,3.05),
        (8.039,.084,.054,.149,2.5),(8.337,.072,.121,.219,3.36),
        (8.678,.054,.052,.105,1.8),(9.392,.074,.05,.17,2.2),
        (9.594,.071,.076,.156,2.1),(10.,.083,.377,.386,5.63),
        (10.71,.07,.02,.187,1.37)]:
        k = np.interp(T,[time-lead,time,time+hold,time+hold+tail],[0,1,1,0])
        dips = np.maximum(dips,amount*(.5-.5*np.cos(np.pi*k)))
    dips = dips[:,None]
    music = stem('score')*.965
    music += presence(music)*(db(-.46*dips)-1)
    music *= db(-.74*dips)
    result = master(music+fx)
    result *= envelope([(0,1),(12.2,1),(12.49,0)])
    return result

def main():
    OUT.mkdir(exist_ok=True)
    intro = stem('prologue')
    for layout in ['Vertical','Wide']:
        action = mix(layout)
        for cut, data in [('action',action),('full',np.concatenate([intro,action]))]:
            path = OUT/(layout.lower()+'_'+cut)
            sf.write(path.with_suffix('.wav'),data,RATE,subtype='PCM_24')
            sp.run(['ffmpeg','-v','error','-y','-i',str(path.with_suffix('.wav')),
                    '-c:a','aac','-b:a','320k','-movflags','+faststart',str(path.with_suffix('.m4a'))],check=True)
            print(path.name, len(data)/RATE, 'seconds',flush=True)

if __name__ == '__main__':
    main()
