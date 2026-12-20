"""Render the silent projection loop. Run after bedchamber_bake.py."""
import argparse
import json
import math
from pathlib import Path
import subprocess

import cv2 as cv
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
SET = ROOT / 'Christmas_Carol/Bedchamber'
OUT = SET / 'Motion'
MASTERS = ROOT / 'renders/Bedchamber-Loops'
WORK = ROOT / '.local/motion'
W, H, FPS, N = 1920, 581, 24, 240
LIGHTS = json.loads((WORK / 'lights.json').read_text())
# Start between gusts, with a representative amount of movement either
# side of the cut. Each screen still advances on the same 240-frame clock.
PHASE = dict(A=67, B=234, C=0, D=213, E=183, F=197)
cv.setNumThreads(2)


def read(path):
    img = cv.imread(str(path), cv.IMREAD_UNCHANGED)
    if img is None:
        raise FileNotFoundError(path)
    assert img.shape[:2] == (H, W)
    return img


def smooth(v):
    a = np.clip(v, 0, 1)
    return a*a*(3-2*a)


def blur(a, radius):
    return cv.GaussianBlur(a, (0, 0), radius)


def rhythm(seed, bands):
    """Aperiodic-looking drift, gusts and tremor with integer cycles per take."""
    rng = np.random.default_rng(seed)
    terms = [(int(rng.integers(lo, hi)), rng.uniform(0, math.tau), amp / math.sqrt(count))
             for lo, hi, amp, count in bands for _ in range(count)]
    return lambda t: sum(a*math.sin(math.tau*f*t+p) for f, p, a in terms)


class Wick:
    def __init__(self, info, seed, draft):
        x, y, self.h, self.w = info
        self.draft = draft
        self.lift = rhythm(seed, [(2, 13, .102, 6), (14, 38, .096, 9), (40, 80, .051, 8)])
        self.sway = rhythm(seed+1, [(4, 22, 1.35, 6), (24, 63, .74, 10)])
        self.roi = np.s_[round(y)-44:round(y)+20, round(x)-32:round(x)+32]
        v, u = (np.indices((256, 256), np.float32)+.5)/4
        self.x, self.y = u+round(x)-32-x, y-(v+round(y)-44)
        self.mask = smooth((33-np.hypot(self.x, self.y-10))/11)[::4, ::4, None]

    def paint(self, frame, t):
        # A luminous tapered shell, dark foot and small blue base at the wick.
        k = self.lift(t) + .047*self.draft(t)
        wind = self.sway(t) + 1.2*self.draft(t)
        v = (self.y+.5)/(self.h*(1+k*.86))
        q = np.clip(v, 0, 1)
        dx = self.x - wind*q**1.7 - .42*np.sin(q*5)*self.sway(t-.007)
        radius = self.w*.52 * (1-.25*k) * (1-q)**.74 * (.39+.90*smooth(q*4.5))
        core = smooth((radius-abs(dx)+.65)/1.25)*smooth((v+.03)*9)*smooth((1-v)*15)
        shell = core*(.86+.18*q-.58*np.exp(-self.x**2*.38-v*v*44))
        a = cv.resize(shell, (64, 64), interpolation=cv.INTER_AREA)
        a = blur(a, .57)
        glow = blur(a, 2.1)*.61 + blur(a, 6)*1.09 + blur(a, 11)*1.35
        patch = frame[self.roi]
        emission = a[..., None]*[1.98, 2.3, 2.6] + glow[..., None]*[.34, .75, 1.25]
        patch += (255-patch)*(1-np.exp(-emission*1.62))*self.mask


class Grate:
    # Work in camera pixels. Advection wraps vertically after one take.
    roi = np.s_[346:578, 684:1036]

    def __init__(self):
        rng = np.random.default_rng(1843)
        self.maps = [rng.standard_normal((n, 96), dtype=np.float32) for n in (37, 62, 119, 271)]
        v, u = (np.indices((232, 352), np.float32)+.5)
        self.x, self.y = u-176, 523-v-346
        depth = read(SET/'depth/D.png')[self.roi].astype('f')*(34/65535)
        self.visible = [blur(smooth((depth-dist)*26), .54) for dist in (21.23, 21.03)]
        self.fuel = []
        for layer in range(2):
            vents = []
            for x, width, h in [(-111, 7, 29), (-92, 8, 40), (-72, 12, 68),
                                 (-49, 9, 39), (-20, 12, 58), (1, 15, 85),
                                 (23, 8, 53), (52, 11, 35), (72, 10, 61), (94, 9, 38)]:
                vents.append((x+rng.uniform(-10, 11), width*rng.uniform(.53, 1.03),
                              h*(.82-.22*layer), rhythm(1187+len(vents)+layer*31,
                                                     [(2, 18, .27, 5), (18, 39, .12, 6)])))
            self.fuel.append(vents)
        self.breath = rhythm(892, [(2, 13, .135, 6), (16, 33, .063, 7)])
        self.wind = rhythm(192, [(2, 14, .88, 6), (14, 26, .51, 6)])
        self.coals = blur(smooth((self.y+47)/13)*smooth((12-self.y)/15)*smooth((129-abs(self.x))/7), .8)
        # Pitted black crust over the hot embers. Only the heat changes in time.
        crust = sum(self.noise(i, self.x, self.y, 0, 0) for i in (2, 3))
        self.crust = smooth((crust+.46)*.88)
        self.hotspots = np.stack([np.exp(-((self.x-u)/60)**2) for u in (-75, 0, 75)])

    def noise(self, i, x, y, t, layer):
        tile = self.maps[i]
        return cv.remap(tile, x/(36, 17, 8, 3.8)[i]+32*layer,
                        y/(42, 25, 13, 5.6)[i]-tile.shape[0]*(t % 1)+11*layer,
                        cv.INTER_CUBIC, borderMode=cv.BORDER_WRAP)

    def sheet(self, t, layer):
        x, y = self.x, self.y
        a = self.noise(0, x, y, t, layer)
        b = self.noise(1, x+6*a, y+6*a, t, layer)
        c = self.noise(2, x+4*b, y+4*b, t, layer)
        d = self.noise(3, x+2*c, y+2*c, t, layer)
        rise = np.clip((y+3)/66, 0, 1.65)
        warp = x+rise*(10*a+6*b+11*self.wind(t))+c*(.6+2*rise)+.83*d
        # Look up the fuel spectrum along each bent streamline.
        line = np.arange(-240, 241, dtype='f')
        fuel = np.maximum.reduce([height*(1+gust(t)+self.breath(t)) *
                                  np.exp(-((line-center)/width)**2)
                                  for center, width, height, gust in self.fuel[layer]])
        height = cv.remap(fuel[None], warp+240, np.zeros_like(x), cv.INTER_LINEAR)
        signed = (height - y + (9*a+7*b+3.6*c+1.45*d)*(rise+.36))
        base = smooth((y+9+a*4+c)/14)*smooth((130-abs(x))/15)*smooth((144-y)/39)
        skin = np.exp(-np.abs(signed)*.23)*.76
        hot = smooth((signed+3)/10)*np.clip(.89+.25*a+.17*b+.13*c-.55*rise, .12, 1.6)
        return base*(hot+skin)*self.visible[layer]

    def burn(self, t):
        # Two shutter samples straddling frame time, including at the wrap.
        flux = sum(self.sheet(s, 0) + self.sheet(s, 1)*.72
                   for s in (t-.125/N, t+.125/N))
        return blur(flux*.5, .51)

    def paint(self, frame, t, flux):
        patch = frame[self.roi]
        # Cool the gaps and break up the steady incandescent coal bed.
        coal = self.coals*(.43+.63*self.crust-.49*self.breath(t))
        patch *= 1 - coal[..., None]*[.87, .72, .45]
        halo = blur(flux, 4)*.24 + blur(blur(flux, 7), 11)*.37
        light = (flux[..., None]*[.33, 1.29, 4.6] + halo[..., None]*[.06, .48, 1.5])
        patch += (255-patch)*(1-np.exp(-light))


class Panel:
    def __init__(self, sec):
        self.sec = sec
        full = read(SET/'full'/f'{sec}.png')
        self.matte = read(SET/'masked'/f'{sec}.png')
        # Motion is contained well inside each screen. Preserve the still's
        # antialiased cut lines instead of thresholding its black pixels.
        self.mask = np.zeros((H, W), np.uint8)
        polygon = np.array([(round(u*W), round((1-v)*H)) for u, v, *_ in LIGHTS['house'+sec]])
        cv.fillConvexPoly(self.mask, polygon, 255)
        self.mask = cv.erode(self.mask, np.ones((9, 9), np.uint8))
        self.base = full.astype('f')
        clean = read(WORK/f'clean{sec}.png').astype('f')
        dark = read(WORK/f'dark{sec}.png').astype('f')
        self.wicks = []
        self.lights = []
        seed = ord(sec)*1000
        infos = LIGHTS[sec]
        groups = []
        for i, info in enumerate(infos):
            if not i or info[0]-infos[i-1][0] > 100:
                groups.append([])
                draft = rhythm(seed+i, [(2, 15, 1.1, 6), (15, 33, .42, 6)])
            w = Wick(info, seed+22+i*2, draft)
            groups[-1].append((info, w))
            self.wicks.append(w)
            r = w.roi
            self.base[r] += (clean[r]-self.base[r])*w.mask
        response = blur(np.maximum(clean-dark, 0), 1.2)
        y, x = np.indices((H, W), dtype='f')
        for group in groups:
            center = float(np.mean([info[0] for info, w in group]))
            radius = 255 if sec == 'D' else 405
            r = np.s_[:, max(0, round(center-radius)):min(W, round(center+radius))]
            weight = smooth((radius-abs(x[r]-center))/110)
            if sec == 'D':
                weight *= smooth((317-y[r])/108)*smooth(abs(x[r]-860)/137)
            self.lights.append((r, response[r]*weight[..., None], [w for info, w in group]))
        self.grate = Grate() if sec == 'D' else None
        if self.grate:
            self.spill = np.s_[220:, 430:1290]
            p = self.spill
            weight = smooth((430-abs(x[p]-860))/172)*smooth((y[p]-220)/100)
            self.bounce = response[p]*weight[..., None]
            self.brick = np.stack([np.exp(-((x[p]-u)/105)**2) for u in (785, 860, 935)])
            self.brick /= self.brick.sum(axis=0)

    def frame(self, t):
        t = (t*N + PHASE[self.sec])/N
        frame = self.base.copy()
        for r, response, wicks in self.lights:
            delta = sum(w.lift(t) for w in wicks)/len(wicks) + .044*wicks[0].draft(t)
            cv.scaleAdd(response, float(delta), frame[r], dst=frame[r])
        for wick in self.wicks:
            wick.paint(frame, t)
        if self.grate:
            flux = self.grate.burn(t)
            energy = (self.grate.hotspots*flux).sum(axis=(1, 2))/self.grate.hotspots.sum(axis=(1, 2))
            intensity = np.clip(.31 + (energy-.089)*4.6, -.10, .85)
            frame[self.spill] += self.bounce*(intensity[:, None, None]*self.brick).sum(axis=0)[..., None]
            self.grate.paint(frame, t, flux)
        return cv.convertScaleAbs(np.maximum(frame, 0))

    def masked(self, frame):
        result = self.matte.copy()
        cv.copyTo(frame, self.mask, result)
        return result


class Movie:
    def __init__(self, path, width=W, height=H, master=False, intra=False):
        path.parent.mkdir(parents=True, exist_ok=True)
        command = ['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y',
                   '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{width}x{height}',
                   '-framerate', str(FPS), '-i', 'pipe:0', '-an', '-threads', '4']
        if master:
            command += ['-c:v', 'libx264rgb', '-pix_fmt', 'bgr24', '-qp', '0',
                        '-preset', 'veryfast', '-g', '48']
        else:
            command += ['-vf', 'pad=iw:ceil(ih/2)*2:0:0:black,scale=out_color_matrix=bt709',
                        '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
                        '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-preset', 'veryfast' if intra else 'fast',
                        '-qp', '14' if intra else '7', '-g', '1' if intra else str(N),
                        '-sc_threshold', '0', '-movflags', '+faststart']
        self.process = subprocess.Popen(command+[str(path)], stdin=subprocess.PIPE)

    def push(self, frame):
        self.process.stdin.write(memoryview(frame))

    def close(self):
        self.process.stdin.close()
        if self.process.wait():
            raise RuntimeError('Video encoding failed')


def render(sec, make_panel=Panel, masters=MASTERS, out=OUT, intra=False):
    panel = make_panel(sec)
    first = panel.frame(0)
    assert np.array_equal(first, panel.frame(1)), f'Phase mismatch on {sec}'
    master = Movie(masters/'full'/f'{sec}.mp4', master=True)
    masked = Movie(masters/'masked'/f'{sec}.mp4', master=True)
    review = Movie(out/f'{sec}.mp4', intra=intra)
    try:
        for i in range(N):
            frame = panel.frame(i/N)
            master.push(frame)
            masked.push(panel.masked(frame))
            review.push(frame)
    finally:
        for movie in (master, masked, review):
            movie.close()
    print(f'{sec} | rendered {N} frames, endpoint identical', flush=True)


def audience(room=SET, masters=MASTERS, out=OUT, intra=False):
    # Reproject the changing light through the screen planes from the House
    # camera. Reuse its Cycles plate for the seats, stage and static scenery.
    base = cv.imread(str(room/'Audience.png'))
    transforms = []
    for sec in 'DEF':
        src = np.float32([[u*W, (1-v)*H] for u, v, *_ in LIGHTS['house'+sec]])
        dst = np.float32([[x, y] for u, v, x, y, z in LIGHTS['house'+sec]])
        x, y, w, h = cv.boundingRect(dst)
        left, top = max(0, x), max(0, y)
        width, height = min(base.shape[1]-left, x+w-left), y+h-top
        mat = cv.findHomography(src, dst-[left, top])[0]
        video = cv.VideoCapture(str(masters/'masked'/f'{sec}.mp4'))
        transforms.append((video, read(room/'masked'/f'{sec}.png'), mat, (width, height),
                           np.s_[top:top+height, left:left+width]))
    movie = Movie(out/'Audience.mp4', base.shape[1], base.shape[0], intra=intra)
    try:
        for i in range(N):
            result = base.copy()
            for video, still, mat, size, roi in transforms:
                ok, image = video.read()
                assert ok
                change = cv.subtract(image, still, dtype=cv.CV_16S)
                change = cv.warpPerspective(cv.blur(change, (3, 3)), mat, size)
                cv.add(result[roi], change, dst=result[roi], dtype=cv.CV_8U)
            movie.push(result)
    finally:
        movie.close()
        for video, *_ in transforms:
            video.release()


def hearth_detail(masters=MASTERS, out=OUT):
    """Inline review animation for the repository, from the RGB master."""
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', str(masters/'full/D.mp4'),
                    '-vf', 'crop=760:580:480:0', '-c:v', 'libwebp_anim', '-q:v', '88',
                    '-compression_level', '3', '-loop', '0', str(out/'Hearth.webp')], check=True)
    # WebP stores frame delays in whole milliseconds. Explicitly distribute
    # the rounding over the loop, including the final frame's hold.
    path = out/'Hearth.webp'
    data = bytearray(path.read_bytes())
    pos, frames = 12, 0
    while pos < len(data):
        length = int.from_bytes(data[pos+4:pos+8], 'little')
        if data[pos:pos+4] == b'ANMF':
            delay = round((frames+1)*1000/FPS) - round(frames*1000/FPS)
            data[pos+20:pos+23] = delay.to_bytes(3, 'little')
            frames += 1
        pos += 8 + length + length%2
    assert frames == N
    path.write_bytes(data)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--panels', default='DABCFE')
    parser.add_argument('--skip-house', action='store_true')
    args = parser.parse_args()
    for section in args.panels:
        render(section)
        if section == 'D':
            hearth_detail()
    if not args.skip_house:
        audience()
