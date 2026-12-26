import FreeCAD as F,Part,Mesh,json,os,math
from pathlib import Path
from FreeCAD import Vector as V
R=Path(__file__).resolve().parent/'generated'; R.mkdir(exist_ok=True)
def box(x,y,z,a,b,c):return Part.makeBox(a,b,c,V(x,y,z))
def cy(x,y,z,r,h):return Part.makeCylinder(r,h,V(x,y,z))
def mirror_x(s):return s.mirror(V(24,0,0),V(1,0,0))
def move(s,p):
 s=s.copy();s.translate(V(*p));return s
def poly_extrude(points,y,width):
 vs=[V(x,y,z) for x,z in points];vs.append(vs[0]);return Part.Face(Part.makePolygon(vs)).extrude(V(0,width,0))
def make_shell(proj=.40):
 base=box(-2.5,-62.5,0,53,65,8.0).cut(box(-.5,-60.5,1.8,49,61,6.4))
 lid=box(-2.5,-62.5,8.0,53,65,4.6).cut(box(-.5,-60.5,7.95,49,61,2.85))
 holes=[(3.5,-3.5),(44.5,-3.5),(3.5,-56.5),(44.5,-56.5)]
 for x,y in holes:
  base=base.fuse(cy(x,y,1.8,2.35,1.2)).fuse(cy(x,y,2.95,.86,1.90))
  lid=lid.fuse(cy(x,y,4.8,2.0,6.15).cut(cy(x,y,4.70,1.16,.55)))
 usbcut=box(10.65,-1.1,4.6,12.7,4.1,5.9);base=base.cut(usbcut);lid=lid.cut(usbcut)
 lid=lid.cut(cy(35.97,-7,5.5,2.70,8))
 collar=cy(35.97,-7,7.1,3.85,3.85).cut(cy(35.97,-7,7.05,2.72,4.0));lid=lid.fuse(collar)
 cablecut=Part.makeCylinder(2.45,4,V(9.5,-59.6,7),V(0,-1,0));base=base.cut(cablecut);lid=lid.cut(cablecut)
 # Strain relief A4: flared full-depth base extension, root overlaps rear wall.
 # No separate tongue joint; force returns through floor and two triangular ribs.
 pts=[(-1.0,-61.45),(20.0,-61.45),(20.0,-63.5),(17.6,-69.9),(16.7,-70.5),(2.3,-70.5),(1.4,-69.9),(-1.0,-63.5)]
 verts=[V(x,y,0) for x,y in pts];verts.append(verts[0]);saddle=Part.Face(Part.makePolygon(verts)).extrude(V(0,0,5.35))
 # Round footprint corners, avoiding the wall-overlap seam. If kernel rejects fillet, retain chamfered geometry.
 vertical=[e for e in saddle.Edges if abs(e.Vertexes[0].Point.z-e.Vertexes[-1].Point.z)>5.0]
 try:saddle=saddle.makeFillet(.8,vertical)
 except Exception:pass
 # Broad load-path webs; sloped top avoids sharp protrusions and open-air overhangs.
 for x in (1.6,15.0):
  rib_pts=[V(x,-61.45,4.8),V(x,-61.45,7.75),V(x,-63.4,7.75),V(x,-68.9,5.25),V(x,-68.9,4.8),V(x,-61.45,4.8)]
  rib=Part.Face(Part.makePolygon(rib_pts)).extrude(V(2.4,0,0));saddle=saddle.fuse(rib)
 # Tie slots are through-printed, and the shallow underside relief captures the strap flush to floor.
 for x in (5.0,12.3):saddle=saddle.cut(box(x,-68.6,-.1,1.8,4.4,6))
 saddle=saddle.cut(box(4.9,-67.2,-.01,9.3,3.0,.85))
 # 4.9mm passage from the rear wall, no lid clamping; straight nominal 3.3mm cable.
 saddle=saddle.cut(Part.makeCylinder(2.1,11,V(9.5,-60.8,7),V(0,-1,0)))
 base=base.fuse(saddle).cut(cablecut)
 # base-integrated full-height horizontal cantilever arms: printable from first layer, outward deflection.
 # arm thickness 1.2mm = three 0.4mm lines; relieved slot 0.95mm; R0.6 rounded root.
 info=[]
 for a in (-55,-28):
  start=a+2.4;end=a+22.0
  slot=box(-1.3,start,-.1,.95,end-start+.08,8.25).fuse(cy(-.70,start,-.1,.60,8.25))
  # end clearance for shallow tool; vertical cut open to build plate.
  tipclear=box(-2.6,end,-.1,2.25,1.2,8.25)
  # Inward base hook ramp, 0.40mm projection nominal; underside shoulder partially chamfered.
  tipx=-1.3+proj
  hook=poly_extrude([(-1.33,6.15),(-1.13,6.35),(tipx,6.35),(tipx,6.65),(-1.33,7.55)],end-3.2,3.0)
  # lid keeper: outer projecting shoulder, thin tab connected directly to roof skirt.
  keeperstem=box(-.75,end-3.15,5.10,.75,2.9,3.30)
  attach=box(-1.05,end-3.15,7.95,1.05,2.9,.55)
  lip=poly_extrude([(-.73,5.10),(-1.20,5.55),(-1.20,6.10),(-.73,6.10)],end-3.05,2.70)
  keeper=keeperstem.fuse(attach).fuse(lip)
  # recess on outer face of arm makes a nonmetal pick able to pull outward, confined near tip, away from PCB.
  recess=box(-2.6,end-4.2,4.35,.55,3.0,1.15)
  for side in ('L','R'):
   def tr(s):return s if side=='L' else mirror_x(s)
   base=base.cut(tr(slot)).cut(tr(tipclear)).fuse(tr(hook)).cut(tr(recess))
   lid=lid.fuse(tr(keeper))
   info.append((side,a,tr(hook),tr(keeper),tr(slot),tr(tipclear)))
 # End registration tabs at opposite ends
 for x in (5.5,39.5):
  for y in (-.30,-60.10):
   tab=box(x,y-.35,7.05,4,.7,1.15)
   bridge=box(x,-.40,8.00,4,1.2,.4) if y>-1 else box(x,-61,8,4,1.3,.4)
   lid=lid.fuse(tab).fuse(bridge)
 lid=lid.cut(Part.makeCylinder(2.45,5.5,V(9.5,-58.3,7),V(0,-1,0)))
 base=base.removeSplitter();lid=lid.removeSplitter()
 return base,lid,info

base,lid,clips=make_shell(.40)
d=F.newDocument('ShimmerTrigger_A4_Enclosure')
objects=[]
for n,shape in [('base',base),('lid',lid)]:
 assert shape.isValid() and len(shape.Solids)==1
 o=d.addObject('Part::Feature',n);o.Shape=shape;objects.append(o)
 Part.export([o],str(R/(n+'.step')))
 q=shape.copy()
 if n=='lid':q.rotate(V(),V(1,0,0),180)
 bb=q.BoundBox;q.translate(V(-bb.XMin,-bb.YMin,-bb.ZMin))
 pr=d.addObject('Part::Feature','Print_'+n);pr.Shape=q
 Mesh.export([pr],str(R/(n+'.stl')))
d.recompute();Part.export(objects,str(R/'Enclosure.step'));d.saveAs(str(R/'Enclosure.FCStd'))
