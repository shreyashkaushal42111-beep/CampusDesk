"""Download pinned public assets for a source-only checkout. Run once with internet."""
from pathlib import Path
import hashlib
import json
import platform
import shutil
import subprocess
import sys
import time
import urllib.request
import zipfile

ROOT=Path(__file__).resolve().parent

def download(url,path,sha=None):
    path.parent.mkdir(parents=True,exist_ok=True)
    if path.exists() and (sha is None or hashlib.sha256(path.read_bytes()).hexdigest()==sha):
        print('Ready:',path.name);return
    partial=path.with_suffix(path.suffix+'.part')
    for attempt in range(6):
        offset=partial.stat().st_size if partial.exists() else 0
        headers={'User-Agent':'CampusDesk/1.0'}
        if offset:headers['Range']=f'bytes={offset}-'
        try:
            req=urllib.request.Request(url,headers=headers)
            with urllib.request.urlopen(req,timeout=90) as response:
                append=offset>0 and response.status==206
                with partial.open('ab' if append else 'wb') as out:
                    shutil.copyfileobj(response,out,64*1024)
            if sha and hashlib.sha256(partial.read_bytes()).hexdigest()!=sha:
                partial.unlink();raise ValueError('Checksum mismatch: '+path.name)
            partial.replace(path);print('Downloaded:',path.name);return
        except Exception as e:
            print('Download attempt',attempt+1,'failed:',e)
            if attempt==5:raise
            time.sleep(2)

def main():
    manifest=json.loads((ROOT/'asset_manifest.json').read_text())
    subprocess.check_call([sys.executable,'-m','pip','install','-r',str(ROOT/'requirements.txt')])
    download(manifest['model_url'],ROOT/'models'/manifest['model_file'],manifest['model_sha256'])
    download(manifest['document_url'],ROOT/'data'/'anna_ai_ds_r2021.pdf',manifest['document_sha256'])
    if platform.system()=='Windows' and platform.machine().lower() in ('amd64','x86_64'):
        runtime_zip=ROOT/'runtime'/'llama.zip'
        download(manifest['runtime_url'],runtime_zip,manifest['runtime_zip_sha256'])
        with zipfile.ZipFile(runtime_zip) as z:
            dest=(ROOT/'runtime').resolve()
            for member in z.infolist():
                target=(dest/member.filename).resolve()
                if not target.is_relative_to(dest):raise ValueError('Unsafe archive path')
            z.extractall(dest)
    else:
        print('Install llama.cpp for this platform and place llama-server in runtime/.')
        print('Release: https://github.com/ggml-org/llama.cpp/releases/tag/'+manifest['llama_release'])
    from campusdesk import build_index
    data=build_index();print('Indexed',data['pages'],'pages.')

if __name__=='__main__':main()
