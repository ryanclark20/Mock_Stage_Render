"""VP9 fallback for offline browsers without H.264 playback."""
import subprocess
from bedchamber_motion import OUT, MASTERS, N


def fallback(name, masters=MASTERS, out=OUT):
    source = (out if name == 'Audience' else masters/'full') / (name+'.mp4')
    subprocess.run(['ffmpeg','-loglevel','error','-y','-i',str(source),'-an',
                    '-vf','pad=iw:ceil(ih/2)*2:0:0:black,scale=out_color_matrix=bt709',
                    '-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',
                    '-pix_fmt','yuv420p','-c:v','libvpx-vp9','-row-mt','1','-threads','8',
                    '-tile-columns','2','-g',str(N),'-cpu-used','5','-b:v','0','-crf','14',
                    str(out/(name+'.webm'))],check=True)
    print(name, flush=True)


if __name__ == '__main__':
    for clip in ['D','Audience','A','B','C','E','F']:
        fallback(clip)
