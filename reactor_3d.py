import math
import random
from collections import deque

class Reactor3D:

    def __init__(self):

        self.energy = 0
        self.wave = deque([0.0]*81, maxlen=81)

        rng = random.Random(42)

        self.particles = [
            (
                rng.uniform(0, math.tau),
                rng.uniform(-1, 1),
                rng.uniform(0.65, 1.30),
                rng.uniform(0.12, 0.65)
            )
            for _ in range(90)
        ]

    def draw(self, canvas, cx, cy, radius,
             t, color, mode, state, small):

        mic = float(state.get("mic_level", 0))

        if mode != "LISTENING":
            mic = 0

        mic = max(0, min(1, mic))

        if mic > self.energy:
            self.energy += (mic-self.energy)*0.68
        else:
            self.energy *= 0.86

        self.wave.append(mic)

        energy = self.energy

        if mode == "PROCESSING":
            activity = 0.22 + 0.09*math.sin(t*7)
        elif mode == "SPEAKING":
            activity = 0.16 + 0.12*math.sin(t*10)
        else:
            activity = 0.03*math.sin(t*2)

        power = max(0, energy + activity)

        r = radius*(0.94 + 0.11*power)

        def mix(hex_color, amount):

            amount = max(0, min(1, amount))

            rgb = [
                int(hex_color[i:i+2],16)
                for i in (1,3,5)
            ]

            return "#" + "".join(
                f"{int(v*amount):02x}" for v in rgb
            )

        def rotate(x,y,z,ax,ay,az):

            c,s = math.cos(ax), math.sin(ax)

            y,z = y*c-z*s, y*s+z*c

            c,s = math.cos(ay), math.sin(ay)

            x,z = x*c+z*s, -x*s+z*c

            c,s = math.cos(az), math.sin(az)

            x,y = x*c-y*s, x*s+y*c

            return x,y,z

        def project(x,y,z):

            distance = 4.4
            scale = distance/(distance-z)

            return (
                cx+x*r*scale,
                cy+y*r*scale,
                z
            )

        def circle(rad, ink, width=1):

            canvas.create_oval(
                cx-rad, cy-rad,
                cx+rad, cy+rad,
                outline=ink,
                width=width
            )

        def line3d(points, ink, width=1):

            back = []
            front = []

            for i in range(len(points)-1):

                a = points[i]
                b = points[i+1]

                target = front if (a[2]+b[2]) > 0 else back

                target.append((
                    a[0],a[1],b[0],b[1]
                ))

            for segment in back:
                canvas.create_line(
                    *segment,
                    fill=mix(ink,0.25),
                    width=width
                )

            for segment in front:
                canvas.create_line(
                    *segment,
                    fill=ink,
                    width=width
                )

        # Outer energy field

        for scale, brightness in [
            (1.16,0.12),
            (1.11,0.19),
            (1.04,0.27),
            (0.97,0.15)
        ]:

            circle(
                r*scale + energy*8,
                mix(color,brightness),
                2
            )

        # 3D spherical wireframe

        rotation_x = 0.28*math.sin(t*0.65)
        rotation_y = t*0.40
        rotation_z = 0.18*math.cos(t*0.38)

        sphere = 0.72 + energy*0.10

        segments = 22 if small else 30
        longitude_count = 8 if small else 12

        for i in range(longitude_count):

            longitude = math.tau*i/longitude_count

            points = []

            for j in range(segments+1):

                latitude = (
                    -math.pi/2
                    + math.pi*j/segments
                )

                x = sphere*math.cos(latitude)*math.cos(longitude)
                y = sphere*math.sin(latitude)
                z = sphere*math.cos(latitude)*math.sin(longitude)

                p = rotate(
                    x,y,z,
                    rotation_x,
                    rotation_y,
                    rotation_z
                )

                points.append(project(*p))

            line3d(
                points,
                mix(color,0.48+energy*0.45)
            )

        for i in range(-4,5):

            latitude = i*math.pi/11

            points = []

            for j in range(segments+1):

                longitude = math.tau*j/segments

                x = sphere*math.cos(latitude)*math.cos(longitude)
                y = sphere*math.sin(latitude)
                z = sphere*math.cos(latitude)*math.sin(longitude)

                p = rotate(
                    x,y,z,
                    rotation_x,
                    rotation_y,
                    rotation_z
                )

                points.append(project(*p))

            line3d(points,mix(color,0.52))

        # Tilted holographic orbital rings

        rings = [
            (0.89,0.45,0.35,0.22),
            (1.00,1.05,0.70,-0.30),
            (1.08,1.28,0.08,0.18),
            (0.80,0.35,1.10,-0.40)
        ]

        for index, values in enumerate(rings):

            size, tilt, angle, speed = values

            size += energy*0.08

            points = []

            for j in range(49):

                a = math.tau*j/48

                x = size*math.cos(a)
                y = size*math.sin(a)
                z = 0

                p = rotate(
                    x,y,z,
                    tilt+0.22*math.sin(t*0.6+index),
                    angle+t*speed,
                    t*speed*0.75
                )

                points.append(project(*p))

            line3d(
                points,
                color if index%2 == 0 else "#168cff",
                2
            )

            # Moving energy beads

            for k in range(3):

                a = t*(0.85+index*0.21)+k*math.tau/3

                p = rotate(
                    size*math.cos(a),
                    size*math.sin(a),
                    0,
                    tilt+0.22*math.sin(t*0.6+index),
                    angle+t*speed,
                    t*speed*0.75
                )

                x,y,z = project(*p)

                bead = 2.5 + (z+1)*1.2 + energy*3

                canvas.create_oval(
                    x-bead-3,y-bead-3,
                    x+bead+3,y+bead+3,
                    outline=mix(color,0.35),
                    width=2
                )

                canvas.create_oval(
                    x-bead,y-bead,
                    x+bead,y+bead,
                    fill=color,
                    outline="#ddffff"
                )

        # Holographic particle cloud

        particle_count = 40 if small else 90

        for a,b,size,speed in self.particles[:particle_count]:

            angle = a+t*speed

            distance = size*(1+energy*0.15)

            x = math.sqrt(1-b*b)*math.cos(angle)*distance
            y = b*distance
            z = math.sqrt(1-b*b)*math.sin(angle)*distance

            x,y,z = project(x,y,z)

            dot = 0.7+(z+1.4)*0.6+energy*1.4

            canvas.create_oval(
                x-dot,y-dot,x+dot,y+dot,
                fill=mix(
                    color,
                    min(1,0.55+z*0.25+energy*0.4)
                ),
                outline=""
            )

        # Outer radial frequency markings

        marks = 72 if small else 120

        for i in range(marks):

            a = math.tau*i/marks + t*0.08

            value = self.wave[
                int(i/marks*(len(self.wave)-1))
            ]

            start = r*1.10

            end = start + (
                4
                + (6 if i%5 == 0 else 0)
                + value*r*0.14
            )

            canvas.create_line(
                cx+math.cos(a)*start,
                cy+math.sin(a)*start,
                cx+math.cos(a)*end,
                cy+math.sin(a)*end,
                fill=color if i%5 == 0 else mix(color,0.48),
                width=2
            )

        # Pulsating central reactor

        core = r*(0.27+0.065*energy)

        for i in range(8,0,-1):

            rad = core+i*3

            circle(
                rad,
                mix(color,0.075*(9-i)),
                2
            )

        canvas.create_oval(
            cx-core,cy-core,
            cx+core,cy+core,
            fill="#03131f",
            outline=color,
            width=2
        )

        for i in range(3):

            rad = core*1.13

            canvas.create_arc(
                cx-rad,cy-rad,
                cx+rad,cy+rad,
                start=(t*40+i*120)%360,
                extent=74,
                outline=color,
                style="arc",
                width=3
            )

        canvas.create_text(
            cx,cy-8,
            text="JARVIS",
            fill="#efffff",
            font=(
                "DejaVu Sans Mono",
                max(9,int(r*0.079)),
                "bold"
            )
        )

        canvas.create_text(
            cx,cy+12,
            text=mode,
            fill=color,
            font=(
                "DejaVu Sans Mono",
                max(6,int(r*0.041)),
                "bold"
            )
        )

    def draw_wave(self,canvas,cx,y,color,mode):

        for i,value in enumerate(self.wave):

            x = cx+(i-40)*4

            if mode == "LISTENING":
                amplitude = 2+value*22

            elif mode == "SPEAKING":

                import time

                amplitude = 3+abs(
                    math.sin(time.monotonic()*9+i*0.35)
                )*10

            else:
                amplitude = 2

            canvas.create_line(
                x,y-amplitude,
                x,y+amplitude,
                fill=color,
                width=2
            )
