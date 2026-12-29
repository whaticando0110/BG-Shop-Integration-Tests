"""Run the BG_Shop integration suite inside Firebase emulators:exec."""
import argparse
import os
import subprocess
import sys
from pathlib import Path

parser = argparse.ArgumentParser()
parser.add_argument('version', choices=['orig', 'fixed'])
parser.add_argument('cases', nargs='*', choices=None)
args = parser.parse_args()
if any(case not in {f'IT{i:02}' for i in range(1,22)} for case in args.cases):
    parser.error('Chọn mã từ IT01 đến IT21')
if os.getenv('GCLOUD_PROJECT') != 'demo-bg-shop' or any(
    os.getenv(key) != addr for key,addr in [
        ('FIRESTORE_EMULATOR_HOST','127.0.0.1:8080'),
        ('FIREBASE_AUTH_EMULATOR_HOST','127.0.0.1:9099')]):
    sys.exit('Cần chạy qua firebase emulators:exec với dự án demo-bg-shop. Xem README.md.')
os.chdir(Path(__file__).resolve().parent)
os.environ['LAN'] = '1' if args.version == 'orig' else '2'
os.environ['PYTHONUTF8'] = '1'
cmd = [sys.executable,'-m','pytest','e2e/test_2_tich_hop.py','-v','--tb=short','--show-capture=no',
       f'--junitxml=results/{args.version}.xml',f'--html=results/{args.version}.html','--self-contained-html']
if args.cases:
    cmd.extend(['-k',' or '.join(args.cases)])
sys.exit(subprocess.call(cmd))
