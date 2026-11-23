"""Ensure the complete labeled preview is independent of viewport variables."""
from pathlib import Path
import subprocess
import tempfile

from validate_chassis import ROOT, find_openscad


def main():
    executable=find_openscad()
    views=[([0,0,0],[0,0,0],300),
           ([65,0,145],[0,0,35],600),
           ([90,0,270],[30,-45,80],900)]
    with tempfile.TemporaryDirectory(prefix='iroc-annotation-') as folder:
        folder=Path(folder)
        outputs=[]
        for i,(rotation,target,distance) in enumerate(views):
            output=folder/f'view-{i}.csg'
            probe=folder/f'view-{i}.scad'
            # Set viewport values before the include: -D appends definitions
            # too late for globals that captured special variables at parse time.
            probe.write_text(f'$vpr={rotation}; $vpt={target}; $vpd={distance};\n'
                             '$preview=true;\n'
                             f'include <{(ROOT/"chassis.scad").as_posix()}>\n')
            command=[str(executable),'-o',str(output),str(probe)]
            result=subprocess.run(command,capture_output=True,text=True,check=True,timeout=30)
            # OpenSCAD announces that explicit viewport variables disable
            # auto-framing even for CSG exports; other warnings remain failures.
            warnings=[line for line in result.stderr.splitlines() if line.startswith('WARNING:')]
            assert all(line=='WARNING: Viewall and autocenter disabled in favor of $vp*' for line in warnings)
            assert 'ERROR:' not in result.stderr
            outputs.append(output.read_bytes())
        assert b'Raspberry Pi 5' in outputs[0], 'Labels missing from preview export'
        assert outputs[0]==outputs[1]==outputs[2], 'Camera variables changed preview geometry'
    print('PASS: complete labeled/wired CSG identical across 3 viewport rotations, pans and zoom distances')


if __name__=='__main__':
    main()
