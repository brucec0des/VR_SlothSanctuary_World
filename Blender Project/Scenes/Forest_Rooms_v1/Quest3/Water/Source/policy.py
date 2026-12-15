from pathlib import Path
import bpy,sys,json
D=Path(__file__).resolve().parent
project=Path(sys.argv[-1])/'Blender Project'
sys.path.insert(0,str(project/'Scripts'));sys.dont_write_bytecode=True
from validate_asset import inspect_asset
v=inspect_asset(json.loads((project/'Optimization/asset_policy.json').read_text()))
(D/'Checks/Policy.json').write_text(json.dumps(v,indent=1))
print(v['status'],v['warnings'][:4],v['errors'][:4])
