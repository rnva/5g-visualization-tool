"""Exports core-board.blend for the page: the board, the phone and the base stations, each in its own file."""
import bpy,os,sys
HERE=os.path.dirname(os.path.abspath(__file__)); OUT=os.path.join(HERE,'..','tools','build','raw-')
bpy.ops.wm.open_mainfile(filepath=HERE+'/core-board.blend')
for m in bpy.data.materials:
    if not m.node_tree: continue
    n=m.node_tree; o=n.nodes.get('Material Output'); p=n.nodes.get('Principled BSDF')
    if o and p: n.links.new(p.outputs[0],o.inputs[0])
    if p and p.inputs['Roughness'].is_linked:
        n.links.remove(p.inputs['Roughness'].links[0])
    if p and p.inputs['Normal'].is_linked: n.links.remove(p.inputs['Normal'].links[0])
bpy.data.collections['Set'].hide_viewport=True
dg=bpy.context.evaluated_depsgraph_get(); t=0
for i in dg.object_instances:
    if i.object.type in('MESH','CURVE','FONT'):
        me=i.object.to_mesh()
        if me: me.calc_loop_triangles(); t+=len(me.loop_triangles)
print('TRIS',t,'OBJ',len(bpy.data.objects))
# the board without the phone and base stations, which the page shows only during the step-by-step sequences
SEPARATE={'Phone rig':'phone.glb','Radio side':'radio.glb'}
for n in SEPARATE: bpy.data.collections[n].hide_viewport=True
save=lambda f,anim:bpy.ops.export_scene.gltf(filepath=OUT+f,export_format='GLB',use_visible=True,export_apply=True,export_animations=anim,export_animation_mode='SCENE')
save('core-board.glb',True)
for n,f in SEPARATE.items():
    for c in bpy.data.collections: c.hide_viewport=c.name!=n
    save(f,False)
