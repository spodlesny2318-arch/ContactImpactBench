import argparse,json
from pathlib import Path
from . import Model,Initial,solve,audit,distributed_friction
from .io import write_trace,read_trace,dump

def main():
    ap=argparse.ArgumentParser();sub=ap.add_subparsers(dest='cmd',required=True)
    s=sub.add_parser('simulate');s.add_argument('config');s.add_argument('--out',default='trace');s.add_argument('--step-us',type=float,default=5);s.add_argument('--max-time',type=float,default=.05)
    a=sub.add_parser('audit');a.add_argument('trace');a.add_argument('metadata');a.add_argument('--full',action='store_true');a.add_argument('--out',default='audit.json')
    f=sub.add_parser('friction');f.add_argument('q',type=float);f.add_argument('alpha',type=float);f.add_argument('--nodes',type=int,default=64)
    args=ap.parse_args()
    try:
        if args.cmd=='simulate':
            c=json.loads(Path(args.config).read_text());p=Model(**c['model']);ini=Initial(**c['initial']);rows,info=solve(p,ini,args.step_us*1e-6,max_time=args.max_time);write_trace(args.out+'.csv',rows);dump(args.out+'.json',p.metadata());print(json.dumps(info));return 0
        if args.cmd=='audit':
            r=audit(read_trace(args.trace),json.loads(Path(args.metadata).read_text()),full=args.full);r.pop('intervals',None);dump(args.out,r);print(r['status'],r['flag_codes']);return 0 if r['status'].startswith('PASS') else 1
        print(json.dumps(distributed_friction(args.q,args.alpha,args.nodes).tolist()));return 0
    except (ValueError,KeyError,TypeError,RuntimeError,OSError) as e:print('INVALID_OR_UNSUPPORTED:',e);return 2
if __name__=='__main__':raise SystemExit(main())
