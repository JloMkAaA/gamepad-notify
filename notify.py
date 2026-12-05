#!/usr/bin/env python3
import os, sys, json, time, socket, subprocess, threading, queue, pathlib, re
import evdev
from evdev import ecodes as E, ff
ROOT=pathlib.Path(__file__).resolve().parent
CFG=ROOT/'config.json'
SOCK=pathlib.Path(os.environ.get('XDG_RUNTIME_DIR',f'/run/user/{os.getuid()}'))/'gamepad-notify.sock'
Q=queue.Queue(32)
KEYS=['discord','notification','success','error','battery','focus','edge','download']
def enqueue(key):
    if key in KEYS:
        try: Q.put_nowait(key)
        except queue.Full: pass

def device():
    for path in evdev.list_devices():
        try:
            d=evdev.InputDevice(path)
            if ('gamesir' in d.name.lower() or d.name=='Generic X-Box pad') and E.FF_RUMBLE in d.capabilities().get(E.EV_FF,[]): return d
            d.close()
        except OSError: pass

def rumble(d,strength,duration):
    v=int(65535*max(0,min(100,strength))/100)
    effect=ff.Effect(E.FF_RUMBLE,-1,0,ff.Trigger(0,0),ff.Replay(duration,0),ff.EffectType(ff_rumble_effect=ff.Rumble(strong_magnitude=v,weak_magnitude=v)))
    i=d.upload_effect(effect)
    try:
        d.write(E.EV_FF,i,1); time.sleep(duration/1000)
    finally: d.erase_effect(i)

def worker():
    while True:
        key=Q.get()
        try:
            c=json.loads(CFG.read_text())[key]
            if not c['enabled']: continue
            d=device()
            if d is None: continue
            try:
                for i in range(c['pulses']):
                    rumble(d,c['strength'],c['duration'])
                    if i+1<c['pulses']: time.sleep(.1)
            finally: d.close()
        except Exception as e: print('Rumble:',e,flush=True)

def stream(args,handler):
    while True:
        try:
            with subprocess.Popen(args,stdout=subprocess.PIPE,text=True,bufsize=1) as p:
                for line in p.stdout:
                    try: handler(line)
                    except Exception as e: print('Event:',e,flush=True)
        except OSError as e: print(e,flush=True)
        time.sleep(3)

def notifications():
    pending=False
    def handle(line):
        nonlocal pending
        if line.startswith(('method call','signal','method return','error')):
            pending=line.startswith('method call') and 'member=Notify' in line
        elif pending and line.lstrip().startswith('string '):
            pending=False
            app=line.strip().lower()
            enqueue('discord' if any(x in app for x in ('discord','vesktop','vencord')) else 'notification')
    stream(['dbus-monitor','--session',"type='method_call',interface='org.freedesktop.Notifications',member='Notify'"],handle)

def niri():
    last=None; initialized=False
    def handle(line):
        nonlocal last,initialized
        obj=json.loads(line)
        if 'WindowsChanged' in obj:
            last=next((w['id'] for w in obj['WindowsChanged']['windows'] if w.get('is_focused')),None); initialized=True
        if 'WindowFocusChanged' in obj:
            now=obj['WindowFocusChanged']['id']
            if initialized and now is not None and now!=last: enqueue('focus')
            last=now; initialized=True
    stream(['niri','msg','--json','event-stream'],handle)

def send(key):
    with socket.socket(socket.AF_UNIX,socket.SOCK_DGRAM) as s: s.sendto(key.encode(),str(SOCK))

def focused():
    p=subprocess.run(['niri','msg','--json','focused-window'],capture_output=True,text=True,check=True)
    w=json.loads(p.stdout); return w.get('id') if w else None

def navigate(action):
    if action not in ('focus-column-left','focus-column-right','focus-window-up','focus-window-down','focus-workspace-up','focus-workspace-down'): raise SystemExit('Unknown action')
    before=focused()
    subprocess.run(['niri','msg','action',action],check=True)
    after=focused()
    if before==after and before is not None and not action.startswith('focus-workspace'): send('edge')

def main():
    if len(sys.argv)>1:
        if sys.argv[1]=='nav': navigate(sys.argv[2]); return
        if sys.argv[1]=='test':
            d=device()
            if d is None: raise SystemExit('No accessible compatible gamepad')
            try: rumble(d,30,200)
            finally: d.close()
            return
        if sys.argv[1] not in KEYS: raise SystemExit('Unknown event')
        send(sys.argv[1]); return
    SOCK.unlink(missing_ok=True)
    with socket.socket(socket.AF_UNIX,socket.SOCK_DGRAM) as s:
        s.bind(str(SOCK)); SOCK.chmod(0o600)
        for fn in (worker,notifications,niri): threading.Thread(target=fn,daemon=True).start()
        print('Gamepad Notify ready',flush=True)
        while True: enqueue(s.recv(128).decode(errors='ignore'))
if __name__=='__main__': main()
