"""Check the actual SCAD annotation projection, independently of its math."""
import ast
from pathlib import Path
import subprocess
import tempfile

import numpy as np
from validate_chassis import ROOT, find_openscad


def main():
    executable=find_openscad()
    points=[[-38,22,58.6],[39,8,65.6],[0,70,126]]
    target=np.array([0,0,35]); distance=600; checks=0
    with tempfile.TemporaryDirectory(prefix='iroc-annotation-') as temp:
        temp=Path(temp)
        probe=temp/'probe.scad'
        probe.write_text(f'include <{(ROOT/"chassis.scad").as_posix()}>\n'
                         f'for(p={points}) echo("ANNOTATION_PROBE",p,label_project(p),'
                         'label_scale(p),label_rotate([0,0,1]));\n')
        for rotation in ([62.72,0,37.48],[62.72,0,142.52],[0,0,0],[90,0,90]):
            for perspective in (False,True):
                command=[str(executable),'--hardwarnings','-o',str(temp/'probe.csg'),
                         '-D',f'label_rotation={rotation}',
                         '-D',f'label_perspective={str(perspective).lower()}',
                         '-D',f'label_view_target={target.tolist()}',
                         '-D',f'label_view_distance={distance}',str(probe)]
                result=subprocess.run(command,capture_output=True,text=True,check=True,timeout=30)
                assert 'WARNING:' not in result.stderr and 'ERROR:' not in result.stderr
                found=0
                for line in result.stderr.splitlines():
                    prefix='ECHO: "ANNOTATION_PROBE", '
                    if not line.startswith(prefix):continue
                    p,q,scale,normal=ast.literal_eval('['+line[len(prefix):]+']')
                    p,q,normal=map(np.asarray,(p,q,normal))
                    # Annotation dots must lie on one plane and on the same
                    # camera ray as their original component attachment.
                    assert abs((q-target)@normal-200)<0.002
                    if perspective:
                        eye=target+normal*distance
                        a,b=p-eye,q-eye
                        assert np.linalg.norm(np.cross(a/np.linalg.norm(a),b/np.linalg.norm(b)))<1e-5
                        assert abs(scale*(distance-(p-target)@normal)/(distance-200)-1)<1e-5
                    else:
                        assert np.linalg.norm(np.cross(q-p,normal))<0.002
                        assert scale==1
                    checks+=1;found+=1
                assert found==len(points)
    print(f'PASS: {checks} SCAD projection checks across 4 camera rotations and both projections')


if __name__=='__main__':
    main()
