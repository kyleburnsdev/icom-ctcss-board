"""Bounded standalone passive encoder capture on the NUCLEO-F767ZI.

No PCB/supply/meter. Center and switch return -> GND; left -> PE9, right ->
PE11, switch -> PD14. Runtime inputs have internal 3.3 V pull-ups. Physical
left/right are defined in the wiring guide's rear view. See bench README.
"""
import argparse
import hashlib
import json
from pathlib import Path
import time

from bench.serial_device import Device


def fields(reply, prefix):
    if not reply.startswith(prefix):
        raise ValueError('Unexpected response: '+reply)
    return {k:int(v) for word in reply.split() if '=' in word for k,v in [word.split('=',1)]}


def evaluate(events):
    """Net Gray-code motion; raw bounce reversals cancel. No debounce claim."""
    steps=[0,-1,1,0,1,0,0,-1,-1,0,0,1,0,1,-1,0]
    positive=negative=invalid=press=release=0
    for previous,current in zip(events,events[1:]):
        a,b=previous['state']&3,current['state']&3
        if a^b==3:
            invalid+=1
        elif a!=b:
            delta=steps[(a<<2)|b]
            positive+=delta>0
            negative+=delta<0
        press+=bool(previous['state']&4) and not bool(current['state']&4)
        release+=not bool(previous['state']&4) and bool(current['state']&4)
    net=positive-negative
    return {'positive_transitions':positive,'negative_transitions':negative,
            'net_transitions':net,'invalid_diagonals':invalid,
            'net_four_transition_cycles':net/4,'raw_switch_presses':press,
            'raw_switch_releases':release,
            'positive_definition':'left=A, right=B; 11->01->00->10->11',
            'interpretation':'Direction requires operator-labelled motion; raw switch bounce can produce extra edges.'}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--port',required=True)
    parser.add_argument('--seconds',type=int,default=20,choices=range(1,91))
    parser.add_argument('--action',required=True,choices=['idle','clockwise','counterclockwise','switch'])
    parser.add_argument('--out',type=Path,required=True)
    args=parser.parse_args()
    report={'action':args.action,'seconds':args.seconds,'transcript':[],'events':[],
            'script_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            'complete':False,'cleanup_verified':False}
    device=None
    with args.out.open('x',encoding='utf-8') as output:
        try:
            device=Device(args.port,'fixture',report['transcript'])
            report['identity']=device.command('ID')
            if not report['identity'].startswith('STANDIN1 phase=1 board=NUCLEO-F767ZI '):
                raise RuntimeError('Wrong fixture identity')
            device.command('STOP')
            report['before']=device.status()
            if report['before']['armed'] or report['before']['drive']:
                raise RuntimeError('Fixture drives not released')
            reply=device.command(f'ENCODER START {args.seconds*1000}')
            if not reply.startswith('OK encoder inputs '):
                raise RuntimeError('Encoder monitor firmware required')
            print('CAPTURING '+args.action+' for '+str(args.seconds)+' seconds',flush=True)
            deadline=time.monotonic()+args.seconds+5
            while True:
                if time.monotonic()>deadline:
                    raise TimeoutError('Bounded monitor deadline')
                line=device.command('ENCODER EVENTS')
                data=fields(line,'ENC_EVENTS ')
                rows=[{'time_us':int(word.split(':')[0]),'state':int(word.split(':')[1])}
                      for word in line.split()[2:]]
                if len(rows)!=data['count'] or any(not 0<=r['state']<=7 for r in rows):
                    raise ValueError('Malformed contact events')
                report['events'].extend(rows)
                status=fields(device.command('ENCODER STATUS'),'ENC ')
                if status['lost']:
                    raise RuntimeError('Contact event buffer overflow')
                if not status['active'] and status['queued']==0:
                    report['capture_status']=status
                    break
                if not status['queued']: time.sleep(.05)
            events=report['events']
            if not events or events[0]['time_us']!=0 or any(b['time_us']<=a['time_us'] for a,b in zip(events,events[1:])):
                raise ValueError('Missing initial state or nonmonotonic event times')
            report['analysis']=evaluate(events)
            if report['capture_status']['max_gap_us']>500:
                raise RuntimeError('Sample gap exceeded selected 500 us slow-manual-test limit')
            report['complete']=True
        except (Exception,KeyboardInterrupt) as exc:
            report['error']=type(exc).__name__+': '+str(exc)
        finally:
            if device is not None:
                try:
                    device.command('STOP')
                    report['after']=device.status()
                    report['monitor_after']=fields(device.command('ENCODER STATUS'),'ENC ')
                    report['cleanup_verified']=not(report['after']['armed'] or report['after']['drive'] or report['monitor_after']['active'])
                except Exception as exc: report['cleanup_error']=str(exc)
                finally: device.close()
            json.dump(report,output,indent=2)
            output.write('\n')
    print(json.dumps({k:report.get(k) for k in ['complete','cleanup_verified','analysis','capture_status','error']}))
    return 0 if report['complete'] and report['cleanup_verified'] else 2


if __name__=='__main__':
    raise SystemExit(main())
