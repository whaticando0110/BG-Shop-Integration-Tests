"""Create isolated PHP document roots from repo modules and the team's local assets."""
import shutil
import sys
from pathlib import Path

root = Path(__file__).resolve().parents[1]
source = Path(sys.argv[1]).resolve(strict=True)
if not (source/'Images'/'Here_to_slay.png').is_file():
    sys.exit('Expected BG_Shop directory containing Images and Icons.')
for name in ('orig','fixed'):
    target = root/'results'/'sites'/name
    if target.exists():
        sys.exit(f'Archive the old directory first: {target}')
    shutil.copytree(root/name,target,ignore=shutil.ignore_patterns('*.rules'))
    for folder in ('Images','Icons'):
        shutil.copytree(source/folder,target/folder.lower(),ignore=shutil.ignore_patterns('*.php','*.js','.git'))
    config = target/'Connection'/'Firebase.js'
    with config.open('a',encoding='utf8') as f:
        f.write("""
import {connectAuthEmulator} from "https://www.gstatic.com/firebasejs/10.14.1/firebase-auth.js";
import {connectFirestoreEmulator} from "https://www.gstatic.com/firebasejs/10.14.1/firebase-firestore.js";
connectAuthEmulator(auth, "http://127.0.0.1:19099", {disableWarnings:true});
connectFirestoreEmulator(db, "127.0.0.1", 18080);
""")
    print(target)
