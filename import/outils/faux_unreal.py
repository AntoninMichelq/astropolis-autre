"""Imitation du module « unreal » : chaque classe, méthode, argument et réglage est comparé au stub de l'API (5.6)."""
import re,ast,sys,types,json,os,inspect,pickle
S=os.environ['STUB']  # unreal.py du paquet PyPI unreal-stub 0.3, à extraire sans l'installer
K='/tmp/stub.pkl'
if os.path.exists(K):API=pickle.load(open(K,'rb'))
else:
    API={};c=None
    for l in open(S,encoding='utf-8-sig'):
        m=re.match(r'class (\w+)(?:\((.*)\))?:',l)
        if m:c=API[m[1]]=dict(bases=[x.strip() for x in (m[2] or '').split(',') if x.strip()],props=set(),meth={},enum=set());continue
        m=re.match(r'def (\w+)\((.*)',l)
        if m:API['def '+m[1]]=m[2];c=None;continue
        if c is None:continue
        m=re.match(r'    - ``(\w+)``',l)
        if m:c['props'].add(m[1]);continue
        m=re.match(r'    (\w+): \w+ = \.\.\.',l)
        if m:c['enum'].add(m[1]);continue
        m=re.match(r'    def (\w+)\((.*)',l)
        if m:
            t=re.sub(r'\) ->.*','',m[2])
            while True:
                u=re.sub(r'\[[^\[\]]*\]','',t)
                if u==t:break
                t=u
            c['meth'].setdefault(m[1],[x.split(':')[0].split('=')[0].strip() for x in t.split(',')])
    pickle.dump(API,open(K,'wb'))
def tout(n,k):
    o=set(API[n][k]) if n in API else set()
    for b in API.get(n,{}).get('bases',[]):o|=tout(b,k)
    return o
def meth(n,m):
    if n not in API:return None
    if m in API[n]['meth']:return API[n]['meth'][m]
    for b in API[n]['bases']:
        r=meth(b,m)
        if r is not None:return r
class Obj:
    _n=None
    def __init__(s,*a,**k):s.__dict__['_p']={}
    def get_editor_property(s,n):
        if n not in tout(s._n,'props'):raise Exception(f'{s._n}: Failed to find property {n}')
        if n not in s._p and n in SOUS:s._p[n]=mod(SOUS[n])()
        return s._p.get(n)
    def set_editor_property(s,n,v,notify_mode=None):
        if n not in tout(s._n,'props'):raise Exception(f'{s._n}: Failed to find property {n}')
        s._p[n]=v
SOUS=dict(common_meshes_properties='InterchangeGenericCommonMeshesProperties',common_skeletal_meshes_and_animations_properties='InterchangeGenericCommonSkeletalMeshesAndAnimationsProperties',mesh_pipeline='InterchangeGenericMeshPipeline',animation_pipeline='InterchangeGenericAnimationPipeline',material_pipeline='InterchangeGenericMaterialPipeline',texture_pipeline='InterchangeGenericTexturePipeline',skeletal_mesh_import_data='FbxSkeletalMeshImportData',static_mesh_import_data='FbxStaticMeshImportData',anim_sequence_import_data='FbxAnimSequenceImportData')
U=types.ModuleType('unreal');IMPL={}
class Enum:
    def __init__(s,n):s.n=n
    def __getattr__(s,a):
        if a.startswith('_') or a not in API[s.n]['enum']:raise AttributeError(f'{s.n}.{a}')
        return s.n+'.'+a
def mod(n):
    if n in IMPL:return IMPL[n]
    if n not in API:raise AttributeError(f'unreal.{n} absent du stub')
    if API[n]['enum'] and not API[n]['props']:r=Enum(n)
    else:r=type(n,(Obj,),{'_n':n})
    IMPL[n]=r;return r
U.__getattr__=mod
def impl(c):
    c._n=c.__name__;assert c._n in API,c._n
    for m,f in list(vars(c).items()):
        g=f.__func__ if isinstance(f,(classmethod,staticmethod)) else f
        if m.startswith('_') or not inspect.isfunction(g):continue
        a=meth(c._n,m);assert a is not None,f'{c._n}.{m} absent du stub'
        mien=list(inspect.signature(g).parameters);assert mien==a[:len(mien)],(c._n,m,mien,a)
    IMPL[c._n]=c;return c
D={};LOG=[];AUD={};PANNES={};POSES=[];ACT=[];NIV={};CONTENU='/tmp/contenu_%d/'%os.getpid();ANIM={};INST=[]
def panne(k,n):return n in PANNES.get(k,())
@impl
class Vector(Obj):
    def __init__(s,x=0,y=0,z=0):s.x,s.y,s.z=map(float,(x,y,z))
    def to_tuple(self):return(self.x,self.y,self.z)
@impl
class LinearColor(Obj):
    def __init__(s,r=0,g=0,b=0,a=0):s.c=(r,g,b,a);assert all(-1<=v<=1 for v in s.c)
class Mesh(Obj):pass
@impl
class SkeletalMesh(Mesh):
    def get_imported_bounds(self):return self.b
    def get_all_morph_target_names(self):return self.cles
@impl
class StaticMesh(Mesh):
    def get_bounds(self):return self.b
    def find_socket(self,socket_name):return next((x for x in self.so if x._p['socket_name']==socket_name),None)
    def add_socket(self,socket):self.so.append(socket)
@impl
class SkeletonModifier(Obj):
    def set_skeletal_mesh(self,skeletal_mesh):self.m=skeletal_mesh;return True
    def get_all_bone_names(self):return list(self.m.os_)
    def get_bone_transform(self,bone_name,global_=False):assert global_;return types.SimpleNamespace(translation=Vector(*self.m.os_[bone_name]))
@impl
class EditorAssetLibrary(Obj):
    @classmethod
    def does_asset_exist(cls,asset_path):return asset_path in D
    @classmethod
    def load_asset(cls,asset_path):return mod('Texture2D')() if asset_path=='/Engine/EngineMaterials/DefaultNormal' else D.get(asset_path.split('.')[0])
    @classmethod
    def save_loaded_asset(cls,asset_to_save,only_if_is_dirty=True):assert asset_to_save is not None;return True
    @classmethod
    def save_directory(cls,directory_path,only_if_is_dirty=True,recursive=True):return True
    @classmethod
    def set_metadata_tag(cls,object,tag,value):object.__dict__.setdefault("_tags",{})[tag]=value
    @classmethod
    def get_metadata_tag(cls,object,tag):return object.__dict__.get("_tags",{}).get(tag,"")
    @classmethod
    def rename_loaded_asset(cls,source_asset,destination_asset_path):
        k=next(k for k,v in D.items() if v is source_asset);D[destination_asset_path]=D.pop(k);return True
@impl
class MaterialEditingLibrary(Obj):
    @classmethod
    def create_material_expression(cls,material,expression_class,node_pos_x=0,node_pos_y=0):return expression_class()
    @classmethod
    def connect_material_property(cls,from_expression,from_output_name,property_):return True
    @classmethod
    def connect_material_expressions(cls,from_expression,from_output_name,to_expression,to_input_name):return True
    @classmethod
    def set_material_usage(cls,material,usage):return True
    @classmethod
    def recompile_material(cls,material):pass
    @classmethod
    def set_material_instance_parent(cls,instance,new_parent):instance.pa=new_parent
    @classmethod
    def set_material_instance_vector_parameter_value(cls,instance,parameter_name,value):return True
    @classmethod
    def set_material_instance_scalar_parameter_value(cls,instance,parameter_name,value):float(value);return True
    @classmethod
    def set_material_instance_texture_parameter_value(cls,instance,parameter_name,value):assert value is not None;return True
    @classmethod
    def update_material_instance(cls,instance):pass
def slots(noms,cl):
    o=[]
    for n in noms:s=mod(cl)();s._p.update(imported_material_slot_name=n,material_slot_name=n);o.append(s)
    return o
@impl
class AnimSequence(Obj):
    def get_play_length(self):return self.d
def squel(p):
    op=p.get('options');return (op._p.get('skeleton') if op._n=='FbxImportUI' else op.pi[0]._p['common_skeletal_meshes_and_animations_properties']._p.get('skeleton')) if op else None
@impl
class AssetTools(Obj):
    def create_asset(self,asset_name,package_path,asset_class,factory):
        o=asset_class();D[package_path+'/'+asset_name]=o;return o
    def import_asset_tasks(self,import_tasks):
        for t in import_tasks:
            p=t._p;n=os.path.splitext(os.path.basename(p['filename']))[0];assert p['automated']
            if p['filename'].endswith(('.png','.jpg')):D[p['destination_path']+'/'+n]=mod('Texture2D')();continue
            if panne('refus',n):t._p['imported_object_paths']=[];continue
            if n in ANIM:
                o=AnimSequence();o.d=ANIM[n]*(2 if panne('duree',n) else 1);o._p['skeleton']=squel(p);assert squel(p);d=p['destination_path']+'/'+('autre' if panne('nom',n) else n);D[d]=o;t._p['imported_object_paths']=[d+'.x'];continue
            a=AUD[n+'.fbx'];ma=[m for m in a['mail'] if m['nom'][:4]!='UCX_'];mt=sorted({x for m in ma for x in m['mats_utilises']});niv=len(ma);ma=[m for m in ma if m['nom'].endswith('_LOD0')] or ma;ue=lambda q:(q[0],-q[1],q[2])
            lo=[min(m['min'][i] for m in ma) for i in range(3)];hi=[max(m['max'][i] for m in ma) for i in range(3)];c=ue([(x+y)/2 for x,y in zip(lo,hi)]);h=[(y-x)/2 for x,y in zip(lo,hi)]
            k=100 if panne('echelle',n) else 1;c=[k*x for x in c];h=[k*x for x in h]
            if a['os']:
                o=SkeletalMesh();c=(c[0],c[1],c[2]+.45*h[2]);h=(2*h[0],2*h[1],1.55*h[2]);o._p['materials']=slots(mt,'SkeletalMaterial');o.cles=[] if panne('cles',n) else [q[0] for m in ma for q in m.get('cles',[])]
                import numpy as np;from scipy.spatial.transform import Rotation as Ro;W={}
                def monde(b):
                    if b not in W:
                        pa,v=a['os'][b];r=Ro.from_euler('xyz',v[3:],degrees=True);x=np.array(v[:3])
                        if pa in a['os']:R,X=monde(pa);x=X+R.apply(x);r=R*r
                        W[b]=(r,x)
                    return W[b]
                o.os_={b:ue(monde(b)[1]) for b in a['os']}
                if panne('armature',n):o.os_['Armature']=(0,0,0)
                op=p['options'];s=(op._p.get('skeleton') if op._n=='FbxImportUI' else op.pi[0]._p['common_skeletal_meshes_and_animations_properties']._p.get('skeleton')) if op else None
                sk=s or mod('Skeleton')();o._p['skeleton']=sk
            else:
                o=StaticMesh();o._p['static_materials']=slots(mt,'StaticMaterial');o.so=[];o.uc=sum(m['nom'][:4]=='UCX_' for m in a['mail']);o.niv=niv
                if not panne('prises',n):
                    for q in a['nuls']:z=mod('StaticMeshSocket')();z._p.update(socket_name=q[0][7:],relative_location=Vector(*ue(q[2])));o.so.append(z)
            o.b=types.SimpleNamespace(origin=Vector(*c),box_extent=Vector(*h));o.nom=n;d=p['destination_path']+'/'+('autre' if panne('nom',n) else n);D[d]=o;t._p['imported_object_paths']=[d+'.x']
@impl
class AssetToolsHelpers(Obj):
    @classmethod
    def get_asset_tools(cls):return AssetTools()
@impl
class InterchangePipelineStackOverride(Obj):
    def __init__(s):super().__init__();s.pi=[]
    def add_pipeline(self,pipeline_base):self.pi.append(pipeline_base)
@impl
class StaticMeshEditorSubsystem(Obj):
    def get_convex_collision_count(self,static_mesh):return static_mesh.uc
    def get_simple_collision_count(self,static_mesh):return 0
    def get_lod_count(self,static_mesh):return static_mesh.niv
    def set_lod_screen_sizes(self,static_mesh,screen_sizes):assert len(screen_sizes)==static_mesh.niv;return True
    def has_vertex_colors(self,static_mesh):return True
    def set_lods(self,static_mesh,reduction_options):return len(reduction_options._p['reduction_settings'])
@impl
class SkeletalMeshEditorSubsystem(Obj):
    @classmethod
    def import_lod(cls,base_mesh,lod_index,source_filename):assert os.path.exists(source_filename);return lod_index
    @classmethod
    def regenerate_lod(cls,skeletal_mesh,new_lod_count=0):return True
@impl
class EditorActorSubsystem(Obj):
    def spawn_actor_from_object(self,object_to_use,location,rotation=None):assert object_to_use;a=Actor();ACT.append(a);a.m=object_to_use;POSES.append((object_to_use,location,rotation));return a
    def spawn_actor_from_class(self,actor_class,location,rotation=None):assert location;a=Actor();ACT.append(a);a.m=None;return a
    def get_all_level_actors(self):return list(ACT)
    def destroy_actor(self,actor_to_destroy):ACT.remove(actor_to_destroy);return True
@impl
class Rotator(Obj):
    def __init__(s,roll=0,pitch=0,yaw=0):s.yaw=yaw;s.pitch=pitch
@impl
class PointLightComponent(Obj):
    def set_mobility(self,new_mobility):pass
    def set_intensity_units(self,new_intensity_units):pass
    def set_intensity(self,new_intensity):assert new_intensity>0
    def set_light_color(self,new_light_color,srgb=True):assert isinstance(new_light_color,LinearColor)
    def set_attenuation_radius(self,new_radius):pass
    def set_cast_shadows(self,new_value):pass
@impl
class DirectionalLightComponent(Obj):
    def set_mobility(self,new_mobility):pass
    def set_intensity(self,new_intensity):assert new_intensity>0
    def set_light_color(self,new_light_color,srgb=True):assert isinstance(new_light_color,LinearColor)
    def set_atmosphere_sun_light(self,new_value):pass
@impl
class SkyLightComponent(Obj):
    def set_mobility(self,new_mobility):pass
    def set_real_time_capture(self,real_time_capture):pass
@impl
class MeshComponent(Obj):
    def set_material_by_name(self,material_slot_name,material):
        assert material and material_slot_name in [x._p['material_slot_name'] for x in self.m._p.get('static_materials') or self.m._p['materials']],material_slot_name
@impl
class LevelEditorSubsystem(Obj):
    def new_level(self,asset_path):D[asset_path]=Obj();NIV['ici']=asset_path;ACT.clear();return True
    def load_level(self,asset_path):assert asset_path in D;NIV['ici']=asset_path;ACT[:]=NIV.get(asset_path,[]);return True
    def save_current_level(self):
        k=NIV['ici'];NIV[k]=list(ACT);f=CONTENU+k[5:]+'.umap';os.makedirs(os.path.dirname(f),exist_ok=True);open(f,'w').write(str(len(ACT))+str(NIV.setdefault('n',0)));return True
@impl
class EditorLoadingAndSavingUtils(Obj):
    @classmethod
    def get_dirty_map_packages(cls):return []
@impl
class Transform(Obj):
    def __init__(s,location=None,rotation=None,scale=None):s.t=(location,rotation)
@impl
class HierarchicalInstancedStaticMeshComponent(Obj):
    def set_mobility(self,new_mobility):pass
    def set_static_mesh(self,new_mesh):assert new_mesh;self.m=new_mesh;self.n=0;return True
    def set_material_by_name(self,material_slot_name,material):MeshComponent.set_material_by_name(self,material_slot_name,material)
    def add_instances(self,instance_transforms,should_return_indices,world_space=False,update_navigation=True):self.n+=len(instance_transforms);INST.extend((self.m,x.t) for x in instance_transforms);return []
    def get_instance_count(self):return self.n
@impl
class SubobjectDataSubsystem(Obj):
    def k2_gather_subobject_data_for_instance(self,context):return ['racine']
    def add_new_subobject(self,params):assert params._p['parent_handle']=='racine';return params._p['new_class'](),''
    def k2_find_subobject_data_from_handle(self,handle):return handle
@impl
class SubobjectDataBlueprintFunctionLibrary(Obj):
    @classmethod
    def get_associated_object(cls,data):return data
@impl
class Actor(Obj):
    def set_actor_label(self,new_actor_label):assert new_actor_label
    def get_component_by_class(self,component_class=None):c=component_class();c.m=self.m;return c
    def set_folder_path(self,new_folder_path):self.fo=new_folder_path
    def get_folder_path(self):return self.fo
@impl
class ScopedSlowTask(Obj):
    def __init__(self,work,desc=''):pass
    def __enter__(s):return s
    def __exit__(s,*a):return False
    def make_dialog(self,can_cancel=False):pass
    def should_cancel(self):return False
    def enter_progress_frame(self,work=1.0,desc=''):pass
@impl
class SystemLibrary(Obj):
    @classmethod
    def get_engine_version(cls):return 'faux 5.6'
    @classmethod
    def get_console_variable_bool_value(cls,variable_name):return True
    @classmethod
    def execute_console_command(cls,world_context_object,command):LOG.append(command)
    @classmethod
    def collect_garbage(cls):pass
@impl
class Paths(Obj):
    @classmethod
    def project_saved_dir(cls):return '/tmp/saved_%d/'%os.getpid()
    @classmethod
    def project_content_dir(cls):return CONTENU
    @classmethod
    def convert_relative_path_to_full(cls,path):return path
def fonction(n):assert 'def '+n in API,n
for n,f in dict(log=lambda a:print('LOG',a),log_warning=lambda a:print('WARN',a),log_error=lambda a:print('ERR',a),new_object=lambda type,outer=None:type(),get_editor_subsystem=lambda s:s(),get_engine_subsystem=lambda s:s()).items():fonction(n);setattr(U,n,f)
sys.modules['unreal']=U
