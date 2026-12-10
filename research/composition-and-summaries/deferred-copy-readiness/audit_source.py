"""Run exact pinned source witnesses and a FIFO mutation without altering source."""
import argparse
import pathlib
import subprocess
import tempfile
import runpy

parser = argparse.ArgumentParser()
parser.add_argument('--repo', default='.', help='Git repository containing the source pin')
args = parser.parse_args()
pin='440cdb3a117fd8fdf58b818e7600d21b1c4eca32'
base='docs/journal/2026-12-08-routing-and-spelling/'
with tempfile.TemporaryDirectory() as tmp:
    root=pathlib.Path(tmp)
    for name in ('at1','tail_jump','selective_phi','phi_paths','port_groups','regroup'):
        p=root/'selective_phi'/f'{name}.py'
        p.parent.mkdir(exist_ok=True)
        p.write_bytes(subprocess.check_output(['git','-C',args.repo,'show',pin+':'+base+'selective_phi/'+name+'.py']))
    p=root/'open_walk_skip'/'paired_jump.py'
    p.parent.mkdir()
    p.write_bytes(subprocess.check_output(['git','-C',args.repo,'show',pin+':'+base+'open_walk_skip/paired_jump.py']))
    data=runpy.run_path(str(p))
    data['witnesses']()
    print('Pinned paired-jump witnesses passed.')
    p.write_text(p.read_text().replace('in reversed(jobs):','in jobs:'))
    bad=runpy.run_path(str(p))
    try:
        bad['witnesses']()
    except AssertionError:
        print('FIFO mutation rejected by pinned witnesses.')
    else:
        raise AssertionError('FIFO mutation unexpectedly passed')
