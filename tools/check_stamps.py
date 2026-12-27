# Copyright 2026 Michal Planicka
# SPDX-License-Identifier: Apache-2.0
"""Checks the plan texts: each text here has the stated SHA-256, and each proof file (.ots) names the stated SHA-256 of the original.

It does not check the Bitcoin part of a proof. For that, use `ots verify -d <original SHA-256> FILE.ots`.
usage: python tools/check_stamps.py"""
import hashlib, json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAGIC = b'\x00OpenTimestamps\x00\x00Proof\x00\xbf\x89\xe2\xe8\x84\xe8\x92\x94'
bad = 0


def digest(path):  # the SHA-256 that a proof file is about
    b = open(path, 'rb').read()
    if b[:31] != MAGIC or b[31:33] != b'\x01\x08': raise ValueError('not an OpenTimestamps proof of a SHA-256: ' + path)
    return b[33:65].hex()


def say(ok, text):
    global bad; bad += not ok; print('ok  ' if ok else 'FAIL', text)


T = json.load(open(os.path.join(ROOT, 'pre-statements', 'texts.json')))
if not T: sys.exit('FAIL no text in texts.json')
for f, t in sorted(T.items()):
    p = os.path.join(ROOT, f); h = hashlib.sha256(open(p, 'rb').read()).hexdigest(); say(h == t['sha256_here'], f + ' has the stated hash')
    if t['numbers_removed'] == 0: say(h == t['original_sha256'], f + ' is the original, byte for byte')
    if t['stamped']: say(digest(p + '.ots') == t['original_sha256'], f + '.ots names the original')
    else: say(not os.path.exists(p + '.ots'), f + ' has no proof file, as stated')
p = os.path.join(ROOT, 'frozen', 'plan-15', 'SHA256SUMS')
say(digest(p + '.ots') == hashlib.sha256(open(p, 'rb').read()).hexdigest(), 'frozen/plan-15/SHA256SUMS.ots names the hash list')
print('texts', len(T), 'faults', bad); sys.exit(1 if bad else 0)
