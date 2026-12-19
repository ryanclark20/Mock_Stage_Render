"""Street survey for the London demo. Coordinates in feet from stage center.

Each section has its own local axes. X runs screen-right and Y away from
the audience. The six plots share one physical world, one grade function
and one wind. The road entries are (run, center, width) control points.
Building entries are (type, X, Y, bearing in degrees, frontage, finish).
"""
from math import pi, atan2, sqrt

STREETS = {
    'A': ('The croft', 6, [(48,-23,16),(83,-13,16),(128,-5,12),(200,-32,9)], [
        ('cottage',-35,100,13,30,2), ('gable',9,86,-16,18,0),
        ('row',33,81,1,21,1), ('row',-25,133,26,21,4),
        ('row',18,126,-18,22,2), ('gable',-40,168,11,18,5),
        ('row',7,164,-11,20,1), ('spire',-16,209,0,16,3)]),
    'B': ('Coach yard', -2, [(57,18,11),(106,10,9),(145,10,9),(204,15,9)], [
        ('row',-38,97,5,20,4), ('cottage',-12,108,2,28,1),
        ('arch',10,116,0,14,3), ('row',29,117,-4,23,3),
        ('gable',46,102,-23,16,2), ('row',-8,153,8,17,2),
        ('cottage',30,163,-23,30,0), ('row',10,202,0,19,2)]),
    'C': ('Orchard bend', 10, [(54,8,14),(86,21,15),(124,29,14),(207,17,11)], [
        ('gable',-37,91,11,18,3), ('cottage',-9,103,-6,30,4),
        ('row',12,129,18,17,2), ('row',46,108,-19,19,1),
        ('row',-24,149,3,24,0), ('gable',3,158,12,16,0),
        ('row',44,165,-12,21,2), ('row',-2,194,0,22,3)]),
    'D': ('Mill lane', 2, [(51,-28,10),(94,-22,10),(139,-30,8),(200,-25,7)], [
        ('cottage',-45,111,11,29,5), ('row',-5,92,13,19,1),
        ('row',15,97,12,20,3), ('gable',37,91,-14,20,0),
        ('row',-11,136,-11,20,2), ('gable',-45,148,13,17,5),
        ('row',-10,181,4,19,0), ('row',-43,187,3,18,4)]),
    'E': ('High street', 8, [(46,-9,26),(87,1,22),(120,6,17),(151,4,15),(196,-9,14)], [
        ('cottage',-25,96,14,30,2), ('gable',26,99,-18,21,0),
        ('row',-16,134,16,21,4), ('row',-41,128,7,24,1),
        ('row',25,143,-15,17,2), ('row',43,137,-14,18,3),
        ('gable',-22,165,9,19,1), ('clock',8,208,-5,17,3)]),
    'F': ('Market steps', 4, [(54,27,16),(85,20,12),(143,15,12),(210,28,10)], [
        ('cottage',-25,87,6,28,4), ('gable',-3,111,5,18,1),
        ('row',37,102,-24,22,3), ('row',-11,151,12,21,5),
        ('row',31,142,-21,19,2), ('gable',45,175,-7,16,1),
        ('row',5,189,7,20,4)])
}

# Depth, offset, height. Close lanterns and winter trees frame the long views.
LAMPS = {
    'A': [(74,-2,9.7),(113,-16,9.1),(155,-8,9)],
    'B': [(82,-17,10.5),(107,16,9.4)],
    'C': [(70,12,9),(116,36,10),(154,15,8.5)],
    'D': [(68,19,10.2),(101,-28,9.4)],
    'E': [(69,-13,9.6),(105,15,9.8),(133,-4,9),(168,7,8.5)],
    'F': [(78,28,10.7),(97,11,9),(129,5,9)]}
TREES = {'A':[(-27,76,29)],'B':[(37,85,26)],'C':[(-28,69,24),(12,101,23)],
         'D':[(-44,89,28)],'E':[(29,81,30),(-37,87,24)],'F':[(-16,73,28)]}


def route(sec,y):
    pts=STREETS[sec][2]
    # Cubic Hermite interpolation, preserving the heading through bends.
    for i,(p,q) in enumerate(zip(pts,pts[1:])):
        if y<=q[0]:
            a,b=pts[max(i-1,0)],pts[min(i+2,len(pts)-1)]
            d=q[0]-p[0]
            t=max(0,(y-p[0])/d)
            return tuple(p[k]+(q[k]-p[k])*t*t*(3-2*t)
                         +t*(1-t)*d*((1-t)*(q[k]-a[k])/(q[0]-a[0])
                                     -t*(b[k]-p[k])/(b[0]-p[0])) for k in (1,2))
    return pts[-1][1:]


def grade(sec,x,y):
    # Blend the grade towards the adjacent plot near a sector boundary.
    a=atan2(x,y)*3/pi
    f=min(1,max(0,(abs(a)-.31)/.38))
    other='ABCDEF'[('ABCDEF'.index(sec)+(1 if a>0 else -1))%6]
    rise=STREETS[sec][1]*(1-f)+STREETS[other][1]*f
    r=sqrt(x*x+y*y)
    return -.22+max(0,min(1.35,(r-54)/111))*rise
