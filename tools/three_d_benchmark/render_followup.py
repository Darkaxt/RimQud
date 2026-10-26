"""Run existing neutral and optional leg-audit proofs in one Blender admission."""
import argparse
import hashlib
from pathlib import Path
import runpy
import sys

parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--artifact',type=Path,required=True)
parser.add_argument('--leg-audit',action='store_true')
args=parser.parse_args(sys.argv[sys.argv.index('--')+1:])
base=Path(__file__).parent
sys.argv=['blender','--','--artifact',str(args.artifact)]
runpy.run_path(str(base/'render_trial.py'),run_name='__main__')
if args.leg_audit:
    with (args.artifact/'mesh.glb').open('rb') as stream:
        expected=hashlib.file_digest(stream,'sha256').hexdigest()
    sys.argv=['blender','--','--artifact',str(args.artifact),'--expected-sha',expected,'--front','270']
    runpy.run_path(str(base/'render_sheep_underside.py'),run_name='__main__')
