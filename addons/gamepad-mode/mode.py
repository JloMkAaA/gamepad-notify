#!/usr/bin/env python3
import os, pathlib, subprocess, time, json, signal, sys
HOME=pathlib.Path.home()
RUNTIME=pathlib.Path(os.environ.get('XDG_RUNTIME_DIR',f'/run/user/{os.getuid()}'))
MODE=RUNTIME/'gamepad-mode.override'
STATE=RUNTIME/'gamepad-mode.state'
PROFILE=HOME/'.config/antimicrox/profiles/Niri-Desktop.gamecontroller.amgp'

def call(*args):
    return subprocess.run(args,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,timeout=10).returncode

def steam_game():
    for p in pathlib.Path('/proc').iterdir():
        if not p.name.isdigit(): continue
        try:
            if p.stat().st_uid != os.getuid(): continue
            env=dict(x.split(b'=',1) for x in (p/'environ').read_bytes().split(b'\0') if b'=' in x)
            if any(env.get(k,b'').isdigit() and int(env[k])>0 and int(env[k])!=769 for k in (b'SteamAppId',b'SteamGameId',b'STEAM_COMPAT_APP_ID')):
                return True
        except (OSError,ValueError): pass
    return False

def big_picture():
    try:
        w=json.loads(subprocess.check_output(['niri','msg','--json','focused-window'],stderr=subprocess.DEVNULL,timeout=2)) or {}
        return 'steam' in (w.get('app_id') or '').lower() and 'big picture' in (w.get('title') or '').lower()
    except (OSError,ValueError,subprocess.SubprocessError): return False

def desired():
    try: mode=MODE.read_text().strip()
    except FileNotFoundError: mode='auto'
    if mode in ('desktop','gaming'): return mode
    return 'gaming' if steam_game() or big_picture() else 'desktop'

def run():
    child=None; current=None; misses=0; attempts=[]
    def stop_child():
        nonlocal child
        if child is not None:
            if child.poll() is None:
                child.terminate()
                try: child.wait(timeout=3)
                except subprocess.TimeoutExpired: child.kill(); child.wait()
            child=None
    def shutdown(*_): raise SystemExit(0)
    signal.signal(signal.SIGTERM,shutdown); signal.signal(signal.SIGINT,shutdown)
    try:
        while True:
            target=desired()
            if target=='desktop' and current=='gaming' and not MODE.exists():
                misses+=1
                if misses<3: time.sleep(2); continue
            else: misses=0
            if target!=current:
                attempts.clear()
                if target=='gaming':
                    stop_child(); call('systemctl','--user','stop','gamepad-notify.service')
                else:
                    call('systemctl','--user','start','gamepad-notify.service')
                current=target; STATE.write_text(current+'\n'); print('Mode:',current,flush=True)
            if current=='desktop' and (child is None or child.poll() is not None):
                if child is not None:
                    print("AntiMicroX exited with code:", child.returncode, flush=True)
                    child = None
                now = time.monotonic()
                if len(attempts) < 3:
                    attempts.append(now)
                    env = os.environ.copy()
                    env["QT_QPA_PLATFORM"] = "xcb"
                    try:
                        child = subprocess.Popen(
                            ["antimicrox", "--tray", "--hidden",
                             "--profile", str(PROFILE)],
                            env=env
                        )
                    except OSError as e:
                        print("AntiMicroX launch failed:", e, flush=True)
                else:
                    time.sleep(10)
            time.sleep(2)
    finally:
        stop_child(); STATE.unlink(missing_ok=True)

if __name__=='__main__':
    arg=sys.argv[1] if len(sys.argv)>1 else 'run'
    if arg=='run': run()
    elif arg=='auto': MODE.unlink(missing_ok=True)
    elif arg in ('desktop','gaming'): MODE.write_text(arg+'\n')
    elif arg=='status': print(STATE.read_text().strip() if STATE.exists() else 'not running')
    else: raise SystemExit('Usage: gamepad-mode [auto|desktop|gaming|status]')
