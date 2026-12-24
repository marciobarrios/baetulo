"""blender -b casa-dofins.blend -P render.py -- <cámara 1-6> <salida.png> [escala %] [muestras] [opciones: sintejado,evidencia,fase2,exp=N]"""
import bpy,sys,os
a=sys.argv[sys.argv.index('--')+1:]; S=bpy.context.scene
S.camera=next(o for o in bpy.data.objects if o.type=='CAMERA' and o.name.startswith(a[0]))
S.render.filepath=os.path.abspath(a[1]); S.render.resolution_percentage=int(a[2]) if len(a)>2 else 100; S.cycles.samples=int(a[3]) if len(a)>3 else 96
S.view_settings.exposure=S.camera.get('exposicion',.2); op=a[4].split(',') if len(a)>4 else []; C=bpy.data.collections
if 'sintejado' in op:
    C['Cubiertas'].hide_render=True
    for o in bpy.data.objects:
        if o.name.startswith(('Viga','Brochal','Arquitrabe')): o.hide_render=True
if 'fase2' in op: C['Fase 2'].hide_render=False; C['Fase 1'].hide_render=True
for o in op:
    if o.startswith('exp='): S.view_settings.exposure=float(o[4:])
if 'evidencia' in op:
    C['Pinturas'].hide_render=True; C['Mobiliario'].hide_render=True; C['Jardin'].hide_render=False
    for o in bpy.data.objects: # solo zócalos: lo que hay encima es siempre hipótesis
        if '· ' in o.name and not any(k in o.name for k in('zócalo','umbral')): o.hide_render=True
    ms=[]
    for i,c in enumerate(((.62,.09,.04),(.78,.42,.10),(.50,.54,.58))):
        m=bpy.data.materials.new('ev%d'%i); m.use_nodes=True; b=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=.9; ms.append(m)
    for o in bpy.data.objects:
        if o.type=='MESH' and 'evidencia' in o:
            for s in o.material_slots: s.material=ms[o['evidencia']]
if a[0]=='0': S.render.resolution_x=S.render.resolution_y=1000
S.render.image_settings.file_format='PNG'; S.render.metadata_input='SCENE'
for p in S.render.bl_rna.properties: # sin rutas ni datos del equipo en la imagen
    if p.identifier.startswith('use_stamp') and p.type=='BOOLEAN' and not p.is_readonly: setattr(S.render,p.identifier,False)
bpy.ops.render.render(write_still=True)
