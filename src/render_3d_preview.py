import bpy, math, os, random, sys
from mathutils import Vector

args = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
duration = float(args[args.index("--duration")+1]) if "--duration" in args else 15.0
fps = 24
frames = max(48, int(duration*fps))
outdir = "output/3d-preview/frames"
os.makedirs(outdir, exist_ok=True)
random.seed(23)

# Clean scene
bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)
for datablocks in (bpy.data.materials, bpy.data.curves, bpy.data.meshes, bpy.data.cameras, bpy.data.lights):
    pass
scene = bpy.context.scene
scene.render.engine = "BLENDER_EEVEE_NEXT" if bpy.app.version >= (4,0,0) else "BLENDER_EEVEE"
scene.eevee.taa_render_samples = 16 if hasattr(scene, "eevee") else 16
scene.render.resolution_x = 960
scene.render.resolution_y = 540
scene.render.resolution_percentage = 70
scene.render.fps = fps
scene.frame_start = 1
scene.frame_end = frames
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGB"
scene.render.film_transparent = False
scene.world.color = (0.002, 0.008, 0.02)
scene.view_settings.view_transform = "Standard"

def mat(name, color, metallic=0.0, rough=0.45, emission=None, strength=0.0):
    m=bpy.data.materials.new(name); m.diffuse_color=(*color,1); m.use_nodes=True
    bs=m.node_tree.nodes.get("Principled BSDF")
    bs.inputs["Base Color"].default_value=(*color,1)
    bs.inputs["Metallic"].default_value=metallic
    bs.inputs["Roughness"].default_value=rough
    if emission:
        bs.inputs["Emission Color"].default_value=(*emission,1)
        bs.inputs["Emission Strength"].default_value=strength
    return m

rock=mat("Basalt | deep ocean", (0.018,0.055,0.075), .22, .88)
rock2=mat("Ridge highlights", (0.035,0.105,0.13), .18, .78)
metal=mat("Submersible titanium", (0.42,0.55,0.58), .78, .28)
dark=mat("Carbon black", (0.012,0.025,0.035), .45, .38)
glass=mat("Observation glass", (0.015,0.19,0.27), .62, .12, (0.02,0.18,0.25), .6)
gold=mat("Warning amber", (0.95,0.43,0.08), .4, .3, (1.0,.19,.025), 1.1)
blue=mat("Cold light", (.25,.72,.9), .1, .25, (.12,.55,1.0), 3.0)
particles=mat("Marine snow", (.45,.75,.86), 0, .4, (.15,.35,.5), .5)

def smooth(obj):
    if obj.type=="MESH":
        for p in obj.data.polygons: p.use_smooth=True
    return obj

def uv(name, loc, scale, material):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, location=loc)
    o=bpy.context.object; o.name=name; o.scale=scale; o.data.materials.append(material); smooth(o); return o

def cyl(name, loc, radius, depth, material, rot=(0,0,0)):
    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=radius, depth=depth, location=loc, rotation=rot)
    o=bpy.context.object; o.name=name; o.data.materials.append(material); smooth(o); return o

# Procedural trench floor mesh: steep continental walls and deep central valley
verts=[]; faces=[]
nx, ny = 100, 86
for j in range(ny):
    y=-28 + j*56/(ny-1)
    for i in range(nx):
        x=-34 + i*68/(nx-1)
        valley= -11.5*math.exp(-((x/8.0)**2)) * math.exp(-((y/22.0)**4))
        ridge= 2.0*math.sin(x*.32+y*.17) + 1.15*math.sin(y*.48+x*.12)
        roughness=.35*math.sin(x*1.7+y*2.2)*math.cos(y*1.3)
        z=-7.0 + valley + ridge + roughness
        verts.append((x,y,z))
for j in range(ny-1):
    for i in range(nx-1):
        a=j*nx+i; faces.append((a,a+1,a+1+nx,a+nx))
mesh=bpy.data.meshes.new("Sculpted trench seabed"); mesh.from_pydata(verts,[],faces); mesh.materials.append(rock); mesh.materials.append(rock2)
floor=bpy.data.objects.new("Vast abyss | terrain",mesh); scene.collection.objects.link(floor)
for p in mesh.polygons:
    if random.random()<.12: p.material_index=1
for p in mesh.polygons: p.use_smooth=True
sub=floor.modifiers.new("Geological erosion","SUBSURF"); sub.levels=1

# Distant rock towers along the trench walls
for i in range(24):
    x=random.choice([-1,1])*random.uniform(10,28); y=random.uniform(-22,25)
    z=-5.5 + 1.5*math.sin(y*.2)
    bpy.ops.mesh.primitive_cone_add(vertices=7, radius1=random.uniform(1.2,3.0), radius2=random.uniform(.1,.6), depth=random.uniform(3,9), location=(x,y,z))
    o=bpy.context.object; o.name="Basalt spire"; o.data.materials.append(rock2)

# ROV body with distinct engineering details
rov=uv("Deep-sea ROV | main pressure hull",(0,-8,-1.5),(2.2,.95,.78),metal)
rov.rotation_euler[1]=math.radians(5)
uv("Forward viewport",(0.95,-8.82,-1.35),(.48,.16,.43),glass)
for x in (-1.35,1.35):
    cyl("Thruster housing",(x,-8,-1.55),.34,.65,dark,(0,math.pi/2,0))
    uv("Thruster hub",(x*1.22,-8,-1.55),(.12,.12,.12),gold)
# top frame rails
for x in (-1.55,1.55):
    cyl("Frame strut",(x,-8,-.55),.09,1.9,gold,(math.pi/2,0,0))
cyl("Top equipment pod",(0,-8,-.48),.35,2.5,dark,(0,math.pi/2,0))
# manipulator arms
for side in (-1,1):
    pts=[(side*1.8,-8.1,-1.8),(side*2.5,-8.4,-2.1),(side*2.9,-8.6,-2.8)]
    for a,b in zip(pts[:-1],pts[1:]):
        mid=(Vector(a)+Vector(b))/2; vec=Vector(b)-Vector(a)
        bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=.075, depth=vec.length, location=mid)
        arm=bpy.context.object; arm.name="Robotic manipulator"; arm.rotation_euler=vec.to_track_quat("Z","Y").to_euler(); arm.data.materials.append(metal)
    uv("Manipulator claw",pts[-1],(.14,.14,.14),gold)
# twin search lamps
for x in (-1.25,1.25):
    uv("LED searchlight",(x,-8.82,-1.2),(.2,.12,.2),blue)
    ld=bpy.data.lights.new("ROV search beam","SPOT"); ld.energy=900; ld.color=(.42,.76,1); ld.spot_size=math.radians(62); ld.spot_blend=.65
    lo=bpy.data.objects.new("ROV search beam",ld); scene.collection.objects.link(lo); lo.location=(x,-8.8,-1.2); lo.rotation_euler=(math.radians(18),0,0)

# Marine snow particles suspended through the water column
for i in range(145):
    x=random.uniform(-22,22); y=random.uniform(-23,23); z=random.uniform(-1,12)
    r=random.uniform(.018,.065)
    o=uv("Suspended marine snow",(x,y,z),(r,r,r),particles)
    o.location.z += random.uniform(-.25,.25)
    o.keyframe_insert(data_path="location",frame=1)
    o.location.z -= random.uniform(.4,1.2)
    o.keyframe_insert(data_path="location",frame=frames)

# A few distant fish silhouettes, with slow motion
fishmat=mat("Abyssal fish silhouette",(.025,.11,.14),.1,.6)
for i in range(7):
    x=random.uniform(-13,13); y=random.uniform(-2,20); z=random.uniform(-3,5)
    f=uv("Distant deep-sea fish",(x,y,z),(.55,.16,.23),fishmat)
    f.keyframe_insert(data_path="location",frame=1)
    f.location.x += random.uniform(-1.4,1.4); f.location.y += random.uniform(1,3)
    f.keyframe_insert(data_path="location",frame=frames)

# Animate ROV descending and moving into the trench
for frame, loc in [(1,(0,-10,1.5)),(int(frames*.48),(0,-1,-3.5)),(frames,(1.1,8,-7.0))]:
    rov.location=loc; rov.keyframe_insert(data_path="location",frame=frame)
    rov.rotation_euler[2]=math.radians(3*math.sin(frame/frames*math.pi))
    rov.keyframe_insert(data_path="rotation_euler",frame=frame)

# Camera, cinematic approach
bpy.ops.object.camera_add(location=(13,-24,12))
cam=bpy.context.object; scene.camera=cam; cam.data.lens=38
target=Vector((0,0,-4))
track=cam.constraints.new(type="TRACK_TO"); track.target=rov; track.track_axis="TRACK_NEGATIVE_Z"; track.up_axis="UP_Y"
for frame, loc in [(1,(13,-25,12)),(int(frames*.5),(9,-17,5)),(frames,(5,-10,1.5))]:
    cam.location=loc; cam.keyframe_insert(data_path="location",frame=frame)

# Lighting and underwater atmosphere
world=bpy.data.worlds.new("Abyssal blue atmosphere") if not bpy.data.worlds else bpy.data.worlds[0]
scene.world=world; world.use_nodes=True
world.node_tree.nodes["Background"].inputs[0].default_value=(.002,.012,.028,1)
world.node_tree.nodes["Background"].inputs[1].default_value=.22
ld=bpy.data.lights.new("Soft ocean fill","AREA"); ld.energy=1800; ld.shape="DISK"; ld.size=18
lo=bpy.data.objects.new("Soft ocean fill",ld); scene.collection.objects.link(lo); lo.location=(0,-4,13)
ld2=bpy.data.lights.new("Abyss rim light","AREA"); ld2.energy=900; ld2.color=(.06,.34,.55); ld2.size=12
lo2=bpy.data.objects.new("Abyss rim light",ld2); scene.collection.objects.link(lo2); lo2.location=(-12,8,-1); lo2.rotation_euler=(math.radians(25),0,math.radians(-35))

# Camera depth-of-field and subtle motion blur
cam.data.dof.use_dof=True; cam.data.dof.focus_object=rov; cam.data.dof.aperture_fstop=5.6
scene.render.image_settings.color_mode="RGB"
scene.render.filepath=os.path.abspath(outdir)+"/frame_"
scene.render.resolution_percentage=70
scene.render.resolution_x=960; scene.render.resolution_y=540
scene.render.film_transparent=False
scene.render.image_settings.file_format="PNG"
scene.render.use_file_extension=True
scene.render.threads_mode="FIXED"; scene.render.threads=4
scene.render.resolution_percentage=70
scene.frame_set(1)
print("3D scene configured:", frames, "frames", duration, "seconds")
bpy.ops.render.render(animation=True)

# Preview renderer revision: trigger cloud 3D render workflow.
