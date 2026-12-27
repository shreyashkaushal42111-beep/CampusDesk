"""Switch the controlled model variant after stopping the running app."""
import argparse,json,urllib.request,urllib.error
from pathlib import Path
from setup import download
ROOT=Path(__file__).resolve().parent
def main():
    p=argparse.ArgumentParser();p.add_argument('variant',choices=['baseline','selected']);args=p.parse_args()
    try:
        urllib.request.urlopen('http://127.0.0.1:8091/health',timeout=1)
    except urllib.error.URLError: pass
    else:raise SystemExit('Stop the running app before switching models.')
    path=ROOT/'asset_manifest.json';data=json.loads(path.read_text())
    variant=data['baseline_model'] if args.variant=='baseline' else data['selected_model']
    download(variant['model_url'],ROOT/'models'/variant['model_file'],variant['model_sha256'])
    data.update(variant);path.write_text(json.dumps(data,indent=2))
    print('Selected:',variant['model_repo'],'Start run.py to load it.')
if __name__=='__main__':main()
