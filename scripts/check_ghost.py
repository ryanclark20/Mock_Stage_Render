"""Check the ghost loops against their stills and the decoded frame steps."""
import sys
import numpy as np
from ghost import GHOST, OUT, MASTERS, W, H, Ghost, SECTIONS, read
from check_bedchamber_motion import check


def verify(sec):
    panel = Ghost(sec)
    start = panel.frame(0)
    assert np.array_equal(start, panel.frame(1))
    for name, image in [('full', start), ('masked', panel.masked(start))]:
        assert np.array_equal(image, read(GHOST/name/f'{sec}.png'))
        check(MASTERS/name/f'{sec}.mp4', (W, H), image)
    check(OUT/f'{sec}.mp4', (W, H+1))


if __name__ == '__main__':
    for letter in (sys.argv[1] if len(sys.argv)>1 else SECTIONS):
        verify(letter)
    if len(sys.argv) == 1:
        check(OUT/'Audience.mp4', (2000, 850))
