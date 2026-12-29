"""Camera and light. The camera numbers come from timeline.py; C3 is tuned here in 3D."""
import math, os, bpy
from mathutils import Vector as V
import kit as K
import timeline as T

# the wide view was tuned in 3D: a little higher and more to the left, rather than a fanned bench
TUNE = dict(C3=((-.15, -3.36, 1.62), (.17, -.55, .90)))
T.CAMS.update(TUNE)


def light(kind, loc, energy, hexc, size, to):
    l = bpy.data.lights.new('l', kind); l.energy = energy; l.color = K.lin(hexc)
    if kind == 'AREA': l.size = size
    if kind == 'SUN': l.angle = math.radians(size)
    o = K.link(bpy.data.objects.new('l', l)); o.location = loc
    o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = (V(to) - V(loc)).to_track_quat('-Z', 'Y')
    o.visible_camera = False
    return o


class Rig:
    def __init__(s):
        c = bpy.data.cameras.new('cam'); s.cam = K.link(bpy.data.objects.new('cam', c))
        bpy.context.scene.camera = s.cam
        c.sensor_fit = 'VERTICAL'; s.cam.rotation_mode = 'QUATERNION'; c.clip_start = .05; c.clip_end = 200
        w = bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True
        s.bg = w.node_tree.nodes['Background']
        s.bg.inputs['Color'].default_value = (*K.lin('CFE6EA'), 1)
        s.L = dict(key=(light('AREA', (0, -1.15, 1.60), 17, 'FFEDD6', 1.0, (0, 0, 1.0)), 17),
                   lens=(light('AREA', (0, -2.0, 1.55), 6, 'FFF2E0', .5, (0, 0, 1.1)), 6),
                   fill=(light('AREA', (.1, -3.2, 1.55), 14, 'FFEDD6', 1.6, (0, -.8, .7)), 14),
                   back=(light('AREA', (0, .50, 1.50), 5, 'FFF0D0', .7, (0, -.6, .9)), 5),
                   sun=(light('SUN', (3, 4, 3.2), 3.5, 'FFDCA3', 3, (0, 0, 1)), 3.5))

        s.street_lamp = light('AREA', (0, 2, 2), 0, 'FFF2E0', .8, (0, 3, 1))

    def set(s, t, focus=None, fstop=None):
        p, q, sx = T.camera(t)
        s.cam.location = p
        s.cam.rotation_quaternion = (V(q) - V(p)).to_track_quat('-Z', 'Y')
        c = s.cam.data
        c.angle = math.radians(T.fov(t)); c.shift_x = -sx / 1920.
        c.dof.use_dof = fstop is not None
        if fstop:
            c.dof.focus_distance = (V(focus) - V(p)).length; c.dof.aperture_fstop = fstop
        s.L['lens'][0].location = (p[0], p[1] + .25, p[2] + .25)
        f = T.light(t); day = T.day(t)
        m = T.mas(t)                                                  # a soft lamp on him once he stands outside
        s.street_lamp.data.energy = 45 if m['out'] else 0
        if m['out']:
            h = V(m['head']); s.street_lamp.location = h + V((-.4, -1.0, .5))
            s.street_lamp.rotation_quaternion = (h - s.street_lamp.location).to_track_quat('-Z', 'Y')
        for k, (o, e) in s.L.items():
            o.data.energy = e * f * ((.6 if day == 2 else 1.2 if day == 3 else 1.) if k == 'sun' else 1.)
        s.bg.inputs['Strength'].default_value = .85 * f


def setup(engine, pct, samples):
    sc = bpy.context.scene
    r = sc.render; r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, pct
    r.image_settings.file_format = 'PNG'
    sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
    if engine == 'CYCLES':
        sc.render.engine = 'CYCLES'
        pr = bpy.context.preferences.addons['cycles'].preferences
        dev = os.environ.get('CYCLES_DEVICE', 'METAL')
        if dev != 'NONE':
            pr.compute_device_type = dev; pr.get_devices()
            for d in pr.devices: d.use = d.type == dev
            if not any(d.use for d in pr.devices): raise SystemExit('NO GPU for ' + dev)
        sc.cycles.device = 'CPU' if dev == 'NONE' else 'GPU'; sc.cycles.samples = samples; sc.cycles.use_denoising = True
        sc.cycles.max_bounces = 6; sc.cycles.sample_clamp_indirect = 4
        sc.cycles.denoising_use_gpu = os.environ.get('DNGPU', '1') == '1'; r.use_persistent_data = True
        sc.cycles.max_bounces = int(os.environ.get('BOUNCES', '6')); sc.cycles.adaptive_threshold = float(os.environ.get('ADAPT', '.01'))
        sc.view_settings.exposure = .28                                  # Cycles comes out darker than EEVEE
    else:
        sc.render.engine = 'BLENDER_EEVEE_NEXT'
        e = sc.eevee; e.taa_render_samples = samples; e.use_raytracing = True; e.use_shadows = True
        e.shadow_ray_count = 2; e.shadow_step_count = 8
