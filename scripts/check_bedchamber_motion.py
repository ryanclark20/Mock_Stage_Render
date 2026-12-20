"""Check time stamps, decoded loop boundaries and RGB master fidelity."""
import json
import subprocess
import numpy as np
import cv2 as cv
from bedchamber_motion import MASTERS, OUT, W, H, N, FPS, Panel


def check(path, size, expected=None):
    stream = json.loads(subprocess.check_output([
        'ffprobe', '-v', 'error', '-show_entries', 'stream=codec_type,width,height,nb_frames,duration,avg_frame_rate',
        '-show_entries', 'packet=pts_time', '-of', 'json', str(path)]))
    video, = stream['streams']
    assert (video['width'], video['height']) == size
    assert video['codec_type'] == 'video' and int(video['nb_frames']) == N
    assert float(video['duration']) == N/FPS and video['avg_frame_rate'] == f'{FPS}/1'
    pts = sorted(float(p['pts_time']) for p in stream['packets'])
    np.testing.assert_allclose(pts, np.arange(N)/FPS, rtol=0, atol=1e-6)
    cap = cv.VideoCapture(str(path))
    ok, first = cap.read()
    assert ok
    if expected is not None:
        assert np.array_equal(first, expected), f'RGB mismatch {path}'
    prev = first
    changes = []
    for i in range(1, N+1):
        if i < N:
            ok, frame = cap.read()
            assert ok
        else:
            frame = first
        changes.append(sum(cv.sumElems(cv.absdiff(frame, prev))))
        prev = frame
    cap.release()
    print(path.parent.name, path.stem, 'seam / median step', round(changes[-1]/np.median(changes), 2),
          'percentile', round(100*np.mean(np.array(changes) <= changes[-1])), flush=True)
    assert 0 < changes[-1] < max(changes[:-1])


if __name__ == '__main__':
    for sec in 'DABCFE':
        panel = Panel(sec)
        start = panel.frame(0)
        assert np.array_equal(start, panel.frame(1))
        check(MASTERS/'full'/f'{sec}.mp4', (W, H), start)
        check(MASTERS/'masked'/f'{sec}.mp4', (W, H), panel.masked(start))
        check(OUT/f'{sec}.mp4', (W, H+1))
    check(OUT/'Audience.mp4', (2000, 850))
