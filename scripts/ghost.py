"""Scrooge's bedchamber after the lights die. Bake with bedchamber_bake.py -- --ghost."""
import argparse
import math
import cv2 as cv
import numpy as np

from bedchamber_motion import (ROOT, SET, W, H, N, LIGHTS, smooth, blur, rhythm, read,
                               render, audience, hearth_detail)

GHOST = SET/'Ghost'
OUT = GHOST/'Motion'
WORK = ROOT/'.local/ghost'
MASTERS = ROOT/'renders/Ghost-Loops'
SECTIONS = 'DEABCF'


def field(tile, x, y):
    return cv.remap(tile, x, y, cv.INTER_CUBIC, borderMode=cv.BORDER_WRAP)


def bell(x):
    return np.exp(-x*x)


class Smoke:
    """A stream of cooling smoke which rolls up and breaks apart above a charred wick."""
    def __init__(self, point, seed, draft):
        x, y, h, _ = point
        y -= h*.18
        left, top = round(x)-104, max(0, round(y)-228)
        self.roi = np.s_[top:round(y)+4, left:left+208]
        v, u = np.indices((round(y)+4-top, 208), dtype='f')
        self.x, self.h = u+left+.5-x, y-v-top-.5
        self.age = np.clip(self.h/180, 0, 1.4)
        self.draft = draft
        self.drift = rhythm(seed, [(1, 4, .72, 3), (4, 7, .24, 3)])
        rng = np.random.default_rng(seed)
        self.table = [rng.standard_normal((n, 36), dtype='f') for n in (11, 25, 61)]
        self.strength = rng.uniform(.99, 1.25)
        self.taper = smooth((self.h+1.4)/5)*smooth((212-self.h)/131)*smooth((97-abs(self.x))/30)

    def paint(self, frame, t):
        # Keep texture coordinates small at the wrap. Adding a whole tile
        # otherwise loses a fraction of a texel when OpenCV rounds to float32.
        t %= 1.0
        h, age = self.h, self.age
        x = self.x-age*(35*self.draft(t)+11*self.drift(t))
        # The height of each noise tile is one full period of upward travel.
        a = field(self.table[0], x/35, h/46-11*t)
        b = field(self.table[1], (x+a*age*8)/18, (h+a*age*12)/20-25*t)
        c = field(self.table[2], (x+age*b*6)/9, (h+age*b*6)/8-61*t)
        u = x - age*(a*24 + b*9 + 4*c)
        width = .8+age*(8+3*b.clip(-1, 1))
        center = u/width
        filaments = .49*bell(center*1.9)+.23*bell(center*.63)
        filaments += .28*bell((center+age*2.5*b)*2.2)
        alpha = self.taper*filaments*self.strength*(.52-.26*age)*np.clip(.75+.24*b+.13*c, .25, 1.2)
        alpha = blur(alpha, .76)*.72 + blur(alpha, 2.4)*.28
        patch = frame[self.roi]
        patch += alpha[..., None]*(np.float32([202, 181, 154])-patch)


class Fog:
    """Two moving banks of mist with local eddies and patchy backlighting."""
    def __init__(self, sec, base):
        rng = np.random.default_rng(ord(sec)*123)
        self.size = (640, 194)
        y, x = np.indices(self.size[::-1], dtype='f')*3
        self.x, self.y = x, y
        self.noise = [rng.standard_normal((92, 93), dtype='f') for _ in range(6)]
        self.phase = rng.random()*math.tau
        self.level = 422+field(self.noise[0], x/370, x*0)*64
        # Bend the streamlines around a handful of vortices at different scales.
        a, b = x.copy(), y.copy()
        for i in range(16):
            dx, dy = a-rng.uniform(0, W), b-rng.uniform(225, 612)
            radius = rng.uniform(42, 145)
            theta = rng.choice([-1., 1.]) * rng.uniform(.75, 2.08)*np.exp(-(dx*dx+dy*dy)/(radius*radius))
            co, si = np.cos(theta)-1, np.sin(theta)
            a += co*dx-si*dy
            b += si*dx+co*dy
        self.curlx, self.curly = a-x, b-y
        distance = cv.resize(read(SET/'depth'/f'{sec}.png'), self.size).astype('f')*(34/65535)
        self.depth = blur(smooth((distance-19)/4.35), 1.1)
        # Silver light from the frosted sash grazes mist at an angle.
        center = dict(A=770, B=992, C=1370, D=1490, E=907, F=1050)[sec]
        direction = 1 if sec in 'ABF' else -1
        line = x-center-direction*(y-150)*1.32
        light = .17*bell(line/459)
        for offset, width, strength in [(-153, 50, .22), (-47, 61, .48), (77, 69, .63), (193, 36, .22)]:
            light += strength*bell((line-offset)/(width+.048*y))
        self.light = light
        self.spill = blur(cv.resize(base[:, :, 0], self.size), 19)/95
        self.upper = .35+.65*bell((y-278)/248)

    def alpha(self, t):
        tau = t*math.tau+self.phase
        s, c = math.sin(tau), math.cos(tau)
        x, y = self.x, self.y
        # Vary the roll of the eddies. Cross two advected fields with zero
        # slope at the transition so neither needs to reverse its flow.
        a = field(self.noise[0], x/166+.43*c, y/112+.30*s)
        b = field(self.noise[1], (x+40*a)/75+.39*s, y/51-.42*c)
        u = x + self.curlx*(.78+.22*s) + a*38 + b*16
        v = y + self.curly*(.8+.25*c) + b*19 + a*26
        f = field(self.noise[2], u/34+.49*c, v/19+.58*s)
        g = field(self.noise[0], (u+f*6)/14+.42*s, (v+f*8)/10+.51*c)
        detail = field(self.noise[1], (x+g*4+f*6)/7-.66*c, (y+g*3+f*6)/5+.36*s)
        u += f*8+g*4+detail*1.6
        v += f*9+g*4+detail*1.9
        density = np.zeros_like(x)
        for i, phase in enumerate((t, (t+.5)%1)):
            drift = u-200*phase
            coarse = field(self.noise[3+i], drift/246, (v+38*phase)/55)
            lace = field(self.noise[4+i], drift/124, (v+coarse*13+38*phase)/18)
            layer = np.maximum(.43+.27*coarse+.23*lace+.094*f+.103*g+.055*detail, 0)
            density += (layer*.8 + .15*bell((layer-.89)*7.2))*math.sin(math.pi*phase)**2
        low = bell((v-self.level)/137)
        back = (.019+.078*smooth((a+.29*b+.19*f+.14*g+.42)/2))*self.upper
        front = field(self.noise[5], (x+26*b+12*g+5*detail)/117+.52*c, (y+15*f+8*g+4*detail)/41-.8*s)
        apron = smooth((front+.82+.16*g)/1.94)*smooth((y-246)/360)
        opacity = density*(.022+.146*low+.034*smooth((y-335)/226)) + back*self.depth + apron*.068
        opacity *= (.61+.28*self.depth+.69*self.spill+.64*self.light)
        opacity += self.upper*self.light*(.044+.018*a)
        return cv.resize(blur(opacity, .54).clip(0, .45), (W, H), interpolation=cv.INTER_CUBIC)


class Coals:
    roi = np.s_[433:581, 691:1027]

    def __init__(self, base):
        y, x = np.indices(base[self.roi].shape[:2], dtype='f')
        self.falloff = bell((x-168)/108)*bell((y-94)/43)
        rng = np.random.default_rng(411)
        self.patches = []
        for u in range(28, 330, 52):
            self.patches.append((bell((x-u)/32), rhythm(u+92, [(1, 4, .32, 3), (4, 10, .1, 4)])))
        ash = sum(field(rng.standard_normal((80, 110),dtype='f'), x/r, y/r) for r in (2, 4, 9))
        self.crust = .15+.86*smooth((ash+1.5)*.6)
        # The emissive geometry already accounts for the bars and unlit cinders.
        self.heat = smooth((base[self.roi][:, :, 2]-15)/44)
        self.heat *= smooth((y-63)/14)*smooth((144-y)/10)*smooth((135-abs(x-168))/9)

    def paint(self, frame, t):
        pulse = sum(weight*beat(t) for weight, beat in self.patches)
        energy = self.heat*self.crust*(1+pulse)
        glow = blur(energy, 3.7)*.67 + blur(energy, 12)*.94
        patch = frame[self.roi]
        patch *= 1-.91*self.heat[..., None]
        patch += energy[..., None]*np.float32([3, 29, 171])
        patch += (energy**3)[..., None]*np.float32([4, 23, 10])
        patch += glow[..., None]*np.float32([1, 15, 81])
        patch += (self.falloff*(1+pulse))[..., None]*np.float32([0, 1, 6])


class Ghost:
    def __init__(self, sec):
        self.sec = sec
        cold = read(WORK/f'cold{sec}.png').astype('f')
        # Retain texture just above black at projector brightness.
        self.base = cold + np.minimum(cold*.51, 12)*np.float32([1, .84, .61])
        self.fog = Fog(sec, self.base)
        self.coals = Coals(self.base) if sec == 'D' else None
        self.wisps = []
        infos = LIGHTS[sec]
        for i, info in enumerate(infos):
            seed = 100*ord(sec)+i
            if not i or info[0]-infos[i-1][0] > 100:
                draft = rhythm(seed+401, [(1, 3, .95, 3), (3, 5, .27, 3)])
            self.wisps.append(Smoke(info, seed, draft))
        # Supersample the six actual UV corners, including the alternate handedness.
        matte = np.zeros((H*4, W*4), np.uint8)
        polygon = np.int32([[round(u*W*4), round((1-v)*H*4)] for u, v, *_ in LIGHTS['house'+sec]])
        cv.fillConvexPoly(matte, polygon, 255)
        self.mask = cv.resize(matte, (W, H), interpolation=cv.INTER_AREA)
        self.boundary = (self.mask > 0) & (self.mask < 255)
        self.weight = self.mask[self.boundary, None].astype('f')/255

    def frame(self, t):
        frame = self.base.copy()
        if self.coals:
            self.coals.paint(frame, t)
        for plume in self.wisps:
            plume.paint(frame, t)
        alpha = self.fog.alpha(t)
        fog = cv.merge([alpha]*3)
        cv.multiply(cv.subtract((181, 152, 119, 0), frame), fog, dst=fog)
        cv.add(frame, fog, dst=frame)
        return cv.convertScaleAbs(frame)

    def masked(self, image):
        result = cv.copyTo(image, self.mask)
        result[self.boundary] = np.rint(result[self.boundary]*self.weight)
        return result


def stills(sections):
    for folder in ['full', 'masked']:
        (GHOST/folder).mkdir(parents=True, exist_ok=True)
    for sec in sections:
        panel = Ghost(sec)
        image = panel.frame(0)
        assert cv.imwrite(str(GHOST/'full'/f'{sec}.png'), image)
        assert cv.imwrite(str(GHOST/'masked'/f'{sec}.png'), panel.masked(image))
        print(sec, flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('action', choices=['stills', 'loops', 'house', 'web'])
    parser.add_argument('--panels', default=SECTIONS)
    args = parser.parse_args()
    if args.action == 'stills':
        stills(args.panels)
    elif args.action == 'loops':
        for sec in args.panels:
            render(sec, Ghost, MASTERS, OUT, intra=True)
    elif args.action == 'house':
        audience(GHOST, MASTERS, OUT, intra=True)
        hearth_detail(MASTERS, OUT)
    else:
        from bedchamber_web import fallback
        for key in [*args.panels, 'Audience']:
            fallback(key, MASTERS, OUT)
