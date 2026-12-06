"""Execute selected project stages and retain their notebook outputs."""
import argparse
from pathlib import Path
import nbformat
from nbclient import NotebookClient

root=Path(__file__).resolve().parent
parser=argparse.ArgumentParser()
parser.add_argument('--full',action='store_true',help='Training, day-1 selection/freeze, then day-2 evaluation')
parser.add_argument('--report-only',action='store_true',help='Refresh only the independent measured-results cell')
args=parser.parse_args()
path=root/'project_models.ipynb'
nb=nbformat.read(path,as_version=4)
start=len(nb.cells)-1 if args.report_only else 0
count=len(nb.cells) if args.full or args.report_only else 12
part=nbformat.v4.new_notebook(cells=nb.cells[start:count],metadata=nb.metadata)
client=NotebookClient(part,timeout=1800,kernel_name='edgeai_final',resources={'metadata':{'path':str(root)}})
try:
    client.execute()
finally:
    nb.cells[start:count]=part.cells; nbformat.write(nb,path)
print('Executed',count-start,'selected cells with outputs.')
