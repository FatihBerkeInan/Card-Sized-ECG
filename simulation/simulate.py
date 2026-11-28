"""Reproducible ngspice circuit tests. Original reduced-order AFE model, NOT ADI macromodel."""
from pathlib import Path
import os, ctypes as C, json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT=Path(__file__).parent
DLL=Path(os.environ.get('KICAD_NGSPICE_DIR', r'C:\Program Files\KiCad\9.0\bin'))
os.add_dll_directory(str(DLL))
sp=C.CDLL(str(DLL/'ngspice.dll'))
CB=C.CFUNCTYPE(C.c_int,C.c_char_p,C.c_int,C.c_void_p)
messages=[]
@CB
def output(s,i,u):
    messages.append(s.decode(errors='replace')); return 0
sp.ngSpice_Init.argtypes=[CB,C.c_void_p,C.c_void_p,C.c_void_p,C.c_void_p,C.c_void_p,C.c_void_p]
sp.ngSpice_Init(output,None,None,None,None,None,None)
sp.ngSpice_Command.argtypes=[C.c_char_p]
sp.ngSpice_Circ.argtypes=[C.POINTER(C.c_char_p)]
class Complex(C.Structure): _fields_=[('real',C.c_double),('imag',C.c_double)]
class Info(C.Structure):
    _fields_=[('name',C.c_char_p),('type',C.c_int),('flags',C.c_short),('real',C.POINTER(C.c_double)),('comp',C.POINTER(Complex)),('length',C.c_int)]
sp.ngGet_Vec_Info.argtypes=[C.c_char_p];sp.ngGet_Vec_Info.restype=C.POINTER(Info)
def vector(name):
    a=sp.ngGet_Vec_Info(name.encode())
    if not a: raise RuntimeError(name+' missing; '+str(messages[-15:]))
    a=a.contents
    if a.real:return np.ctypeslib.as_array(a.real,shape=(a.length,)).copy()
    return np.array([complex(a.comp[i].real,a.comp[i].imag) for i in range(a.length)])

def circuit(source,ac=False,vbat=3.0,zl=100e3,zr=100e3,offset=0):
    # Datasheet Fig.53: HP closed-loop time constant R7*C1/100.
    # Bias source held at Vmid. This intentionally does NOT claim RLD-loop validation.
    # The linear DC-cancellation node precedes output clipping, as required for electrode offset removal.
    return f'''Two thumb ECG: ORIGINAL REDUCED ORDER MODEL - not vendor silicon model
Vbat vcc 0 {vbat}
R8 vcc refin 1Meg
R9 refin 0 1Meg
C3 refin 0 100n
Eref vmid 0 refin 0 1
Vsignal src cm {source}
Vcm cm 0 {vbat/2}
Voffset src left {offset}
RskinL left el {zl}
RskinR cm er {zr}
R1 el lp 180k
R2 lp inp 180k
R3 er rp 180k
R4 rp inn 180k
R5 inp vmid 10Meg
R6 inn vmid 10Meg
CpinP inp 0 10p
CpinN inn 0 10p
Eia raw vmid inp inn 100
Chp raw hp 3.3u
Rhp hp vmid 100k
Bia iaout 0 V=min(max(V(hp),0.1),V(vcc)-0.1)
R10 iaout lpm 649k
R11 lpm lpi 649k
C6 lpm out 3.9n
C7 lpi vmid 10n
R12 out opn 301k
R13 opn vmid 100k
* Finite gain (110dB), dominant pole ~0.316Hz, GBW ~100kHz.
Gop 0 opcore lpi opn 0.3162278
Rop opcore 0 1Meg
Cop opcore 0 503n
Bout out 0 V=min(max(V(opcore),0.1),V(vcc)-0.1)
R14 out adc 1k
C8 adc 0 100n
Radc adc 0 100Meg
{' .ac dec 120 0.01 10000' if ac else '.tran 0.0005 24 0 0.0005'}
.options reltol=0.0001
.end
'''
def source_file(path):
    pairs=np.loadtxt(path)
    return 'PWL(\n'+'\n'.join('+ '+' '.join(f'{a:.8g} {b:.8g}' for a,b in pairs[i:i+8]) for i in range(0,len(pairs),8))+'\n+ )'

def run(deck,names):
    sp.ngSpice_Command(b'destroy all')
    lines=deck.splitlines(); arr=(C.c_char_p*(len(lines)+1))(*[x.encode() for x in lines],None)
    if sp.ngSpice_Circ(arr)!=0:raise RuntimeError(str(messages[-20:]))
    if sp.ngSpice_Command(b'run')!=0:raise RuntimeError(str(messages[-20:]))
    return {n:vector(n) for n in names}

def make_ecg(bpm,amp=1e-3,seed=21,invert=False):
    t=np.arange(0,24.0005,.0005); rr=60/bpm
    beats=np.arange(2,23.5,rr);x=np.zeros_like(t)
    for b in beats:
        for a,dt,w in [(.12,-.19,.035),(-.18,-.035,.012),(1,0,.013),(-.25,.03,.013),(.30,.26,.065)]:
            x+=amp*a*np.exp(-.5*((t-b-dt)/w)**2)
    if invert:x=-x
    x+=amp*.12*np.sin(2*np.pi*.2*t)+amp*.025*np.sin(2*np.pi*60*t)
    x+=np.random.default_rng(seed).normal(0,amp*.01,len(t))
    path=ROOT/'stimulus.txt';np.savetxt(path,np.c_[t,x],fmt='%.8g')
    return t,x,beats

# Same coefficient equations and logic as firmware, mirrored for simulation verification.
def detect(t,v,rail=3.):
    ts=np.arange(0,24,.004);adc=np.clip(np.round(np.interp(ts,t,v)/rail*1023),0,1023)
    base=0.;low=0.;prev=0.;energy=0.;peak=0.;old=0.;older=0.;last=-100.;found=[];sat=0
    for i,(now,x) in enumerate(zip(ts,adc)):
        if i==0:base=x
        base+=.11809*(x-base);high=x-base
        low+=.312*(high-low);d=low-prev;prev=low
        energy+=.04877*(d*d-energy)
        peak=max(energy,peak*.997)
        threshold=max(.8,peak*.30)
        if x<45 or x>978:sat=125
        if sat:sat-=1
        local=old>=older and old>energy
        if now>4 and not sat and local and old>threshold and now-last>.30:
            found.append(now);last=now
        older=old;old=energy
    return ts,adc,np.array(found)

def main():
    ROOT.mkdir(exist_ok=True)
    ac=circuit('DC 0 AC 1',True);(ROOT/'frequency_response.cir').write_text(ac)
    a=run(ac,['frequency','v(adc)']);f=a['frequency'].real;gain=abs(a['v(adc)'])
    mid=float(np.interp(10,f,gain));idx=np.where(gain>mid/np.sqrt(2))[0]
    results={'model':'Original reduced-order ngspice model, not ADI macro model',
      'scope':'Actual input loading and low-pass passive network; equivalent AD8232 HP servo; finite gain op amp and rail limiting.',
      'not_validated':['silicon fast restore','AC leads-off oscillator/comparator','RLD loop stability','ESD','real skin artifacts','battery discharge life'],
      'gain_10Hz_V_per_V':mid,'band_3dB_Hz':[float(f[idx[0]]),float(f[idx[-1]])],'cases':[]}
    fig,axes=plt.subplots(3,1,figsize=(11,9),layout='constrained')
    axes[0].semilogx(f,20*np.log10(gain));axes[0].set(xlabel='Frequency (Hz)',ylabel='Gain (dB)',xlim=(.03,1000),title='ngspice: loaded ECG signal chain, original reduced-order AFE model');axes[0].grid(True,which='both',alpha=.3)
    for bpm,amp,off,vb,zl,zr,invert in [(45,.25e-3,0,3,1e5,1e5,False),(60,1e-3,.3,3,1e5,1e5,False),(90,1e-3,-.3,3,1e5,1e5,False),(120,1e-3,0,2.7,1e5,5e5,False),(180,1e-3,0,3,1e5,1e5,False),(75,2.5e-3,0,3,1e5,1e5,False),(80,1e-3,0,3,1e5,1e5,True)]:
        t,x,beats=make_ecg(bpm,amp,invert=invert)
        deck=circuit(source_file(ROOT/'stimulus.txt'),vbat=vb,zl=zl,zr=zr,offset=off)
        cache=ROOT/f'case_{bpm}.npz'
        if cache.exists():
            d=np.load(cache);tt=d['time'];vv=d['voltage']
        else:
            print('Simulating',bpm,'BPM',flush=True);d=run(deck,['time','v(adc)','v(inp)','v(inn)']);tt=d['time'];vv=d['v(adc)'];np.savez_compressed(cache,time=tt,voltage=vv,beats=beats)
        ts,adc,found=detect(tt,vv,vb);truth=beats[(beats>4.05)&(beats<23.8)]
        found=found[(found>4.05)&(found<23.8)]
        matched=sum(np.any((found-b>-.08)&(found-b<.20)) for b in truth)
        measured=60/np.median(np.diff(found)) if len(found)>2 else 0
        valid=(tt>6)&(tt<23)
        passed=matched==len(truth) and len(found)==len(truth) and abs(measured-bpm)<2
        results['cases'].append(dict(bpm=bpm,amplitude_mV=amp*1000,offset_V=off,vbat_V=vb,skin_ohm=[zl,zr],inverted=invert,truth=len(truth),detected=len(found),matched=int(matched),measured_bpm=float(measured),output_range_V=[float(vv[valid].min()),float(vv[valid].max())],pass_=bool(passed)))
        if bpm==60:
            (ROOT/'transient_60bpm.cir').write_text(deck)
            # Preserve exact stimulus referenced by the delivered transient deck.
            (ROOT/'stimulus_60bpm.txt').write_bytes((ROOT/'stimulus.txt').read_bytes())
            (ROOT/'transient_60bpm.cir').write_text(deck.replace('stimulus.txt','stimulus_60bpm.txt'))
            axes[1].plot(tt,vv,color='#148581',lw=1);axes[1].set(xlim=(9,13),ylabel='ADC input (V)',title='60 BPM, +300 mV electrode DC offset after settling')
            axes[2].plot(ts,adc,color='#36455e',lw=1)
            for q in found:axes[2].axvline(q,color='#e07b29',alpha=.7)
            axes[2].set(xlim=(9,13),xlabel='Time (s)',ylabel='10-bit ADC count',title='Orange markers: heartbeat triggers for LED')
    # Expected failure region: inputs above ~3mV can clip. It must be visible, not called a pass.
    t,x,beats=make_ecg(60,5e-3)
    d=run(circuit(source_file(ROOT/'stimulus.txt')),['time','v(adc)'])
    sel=d['time']>6;results['overrange_5mV']={'minimum_V':float(d['v(adc)'][sel].min()),'maximum_V':float(d['v(adc)'][sel].max()),'expected':'clipping: outside specified small-signal envelope; firmware inhibits on ADC rail proximity'}
    # Noise-free no-QRS should never create a heartbeat after startup.
    d=run(circuit('SIN(0 0.00002 60)'),['time','v(adc)'])
    _,_,found=detect(d['time'],d['v(adc)']);results['no_heartbeat_20uV_60Hz']={'false_triggers':len(found),'pass_':len(found)==0}
    results['all_in_envelope_tests_pass']=all(x['pass_'] for x in results['cases']) and len(found)==0
    (ROOT/'results.json').write_text(json.dumps(results,indent=2))
    fig.savefig(ROOT/'Simulation_results.png',dpi=170)
    (ROOT/'ngspice_console.txt').write_text('\n'.join(messages))
    print(json.dumps(results,indent=2))
if __name__=='__main__':main()

