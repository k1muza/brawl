"""Conformance of arcade attack clips to the provisional frame-data targets.

Run after prepare_mocap.py:  python tools/frame_target_test.py
Targets live in tools/frame_targets.json; rationale in
review/2026-12-02-frame-data-targets.md. This is a target gate, separate from
the motion_data_test.py regression suite: it is expected to fail until the
arcade timings are retuned and actionable ticks are recorded.
"""
import json, unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'lab' / 'data'
TARGETS = json.loads((ROOT / 'tools' / 'frame_targets.json').read_text(encoding='utf-8'))
MOVES = TARGETS['moves']

def load(name):
    return json.loads((DATA / (name + '.json')).read_text(encoding='utf-8'))

def startup(clip):
    """Tekken-style impact frame: contactTick counts from 0, so i = tick + 1."""
    return clip['contactTick'] + 1

class FrameTargetTests(unittest.TestCase):
    def test_every_target_has_a_clip(self):
        for move in MOVES:
            with self.subTest(move=move):
                self.assertTrue((DATA / (move + '-arcade.json')).exists(), move)

    def test_startup_within_target(self):
        for move, target in MOVES.items():
            with self.subTest(move=move):
                lo, hi = target['startup']
                i = startup(load(move + '-arcade'))
                self.assertTrue(lo <= i <= hi, f'{move}: i{i}, target i{lo}-{hi} ({target["role"]})')

    def test_actionable_within_target(self):
        for move, target in MOVES.items():
            with self.subTest(move=move):
                clip = load(move + '-arcade')
                self.assertIn('actionableTick', clip, f'{move}: no actionableTick recorded')
                lo, hi = target['actionableAfterContact']
                after = clip['actionableTick'] - clip['contactTick']
                self.assertTrue(lo <= after <= hi, f'{move}: actionable {after} after contact, target {lo}-{hi}')
                self.assertLessEqual(clip['actionableTick'], clip['phaseTicks'][-1], f'{move}: actionable after animation end')

    def test_startup_compression_readable(self):
        cap = TARGETS['maxStartupCompression']
        for move in MOVES:
            with self.subTest(move=move):
                clip = load(move + '-arcade')
                start, contact = clip['sourceFrames'][0], clip['sourceFrames'][2]
                source_seconds = (contact - start) * load(move)['dt']
                rate = source_seconds / (clip['contactTick'] / 60)
                self.assertLessEqual(rate, cap, f'{move}: startup played at {rate:.2f}x source speed (cap {cap}x)')

    def test_role_ordering(self):
        # Faster roles must stay faster than slower roles, whatever the exact values.
        clips = {m: startup(load(m + '-arcade')) for m in MOVES}
        for faster in MOVES:
            for slower in MOVES:
                if MOVES[faster]['startup'][1] >= MOVES[slower]['startup'][0]:
                    continue
                with self.subTest(faster=faster, slower=slower):
                    self.assertLess(clips[faster], clips[slower], f'{faster} i{clips[faster]} should beat {slower} i{clips[slower]}')

if __name__ == '__main__':
    unittest.main(verbosity=2)
