bl_info = {
	'name': 'WoW Tools',
	'author': 'Suncurio, Freeman',
	'version': (1, 0, 1),
	'blender': (3, 0, 0),
	'location': 'File -> Import/Export',
	'description': 'Tools to work with M2I format',
	'warning': '',
	'wiki_url': 'https://forums.darknestfantasyerotica.com/index.php?threads/m2mod-4-8-13-for-legion.36223/',
	'tracker_url': 'https://forums.darknestfantasyerotica.com/index.php?threads/m2mod-4-8-13-for-legion.36223/',
	'support': 'COMMUNITY',
	'category': 'Import-Export'}

import bpy
import os
import re

from bpy.app.handlers import persistent

from .io_export_wow_m2i import M2IExporter
from .io_import_wow_m2i import M2IImporter
from .wow_tools import (
	OBJECT_PT_WoW,
	OBJECT_OP_Hide_All, OBJECT_OP_Hide_Attach, OBJECT_OP_Hide_Armature,
	OBJECT_OP_Hide_Camera, OBJECT_OP_Hide_Face, OBJECT_OP_Hide_Hair,
	OBJECT_OP_Hide_Accessory, OBJECT_OP_Hide_Armors, OBJECT_OP_Hide_Cloak, OBJECT_OP_Hide_Body,
	OBJECT_OP_Show_All, OBJECT_OP_Show_Attach, OBJECT_OP_Show_Armature,
	OBJECT_OP_Show_Camera, OBJECT_OP_Show_Face, OBJECT_OP_Show_Hair,
	OBJECT_OP_Show_Accessory, OBJECT_OP_Show_Armors, OBJECT_OP_Show_Cloak, OBJECT_OP_Show_Body,
	OBJECT_OP_Next_Facial, OBJECT_OP_Next_Hair, OBJECT_OP_Next_Accessory,
	Wow_Mesh_Props, Wow_Camera_Props, Wow_EditBone_Props, Wow_Scene_Props,
	DATA_PT_wowproperties_mesh_props, DATA_OT_wowtools_transfer_old_properties,
	BoneMigratePanel, OpOpenBoneFile, OpDoMigrateVertexGroups,
)
from .wow_pose_tools import (
	OBJECT_OP_Create_Modifiers, OBJECT_OP_Apply_Modifiers, OBJECT_OP_Apply_Pose,
	DATA_PT_wowtools_vertex_props, DATA_OT_wowtools_cleanup_weights,
	DATA_OT_wowtools_remove_unused_bones, OBJECT_PT_WoW_Pose,
)

# PropertyGroups must be registered first
classes = [
	Wow_Mesh_Props,
	Wow_Camera_Props,
	Wow_EditBone_Props,
	Wow_Scene_Props,
	# Operators
	M2IImporter,
	M2IExporter,
	OBJECT_OP_Hide_All, OBJECT_OP_Hide_Attach, OBJECT_OP_Hide_Armature,
	OBJECT_OP_Hide_Camera, OBJECT_OP_Hide_Face, OBJECT_OP_Hide_Hair,
	OBJECT_OP_Hide_Accessory, OBJECT_OP_Hide_Armors, OBJECT_OP_Hide_Cloak, OBJECT_OP_Hide_Body,
	OBJECT_OP_Show_All, OBJECT_OP_Show_Attach, OBJECT_OP_Show_Armature,
	OBJECT_OP_Show_Camera, OBJECT_OP_Show_Face, OBJECT_OP_Show_Hair,
	OBJECT_OP_Show_Accessory, OBJECT_OP_Show_Armors, OBJECT_OP_Show_Cloak, OBJECT_OP_Show_Body,
	OBJECT_OP_Next_Facial, OBJECT_OP_Next_Hair, OBJECT_OP_Next_Accessory,
	DATA_OT_wowtools_transfer_old_properties,
	OpOpenBoneFile, OpDoMigrateVertexGroups,
	OBJECT_OP_Create_Modifiers, OBJECT_OP_Apply_Modifiers, OBJECT_OP_Apply_Pose,
	DATA_OT_wowtools_cleanup_weights, DATA_OT_wowtools_remove_unused_bones,
	# Panels
	OBJECT_PT_WoW,
	DATA_PT_wowproperties_mesh_props,
	BoneMigratePanel,
	DATA_PT_wowtools_vertex_props,
	OBJECT_PT_WoW_Pose,
]

@persistent
def SetupFromOldProperties(props):
	if props.HasCustomTexture:
		props.HasCustomTexture = False
		props.TextureType0 = '0'
		props.TextureName0 = props.CustomTexture
		props.BlendMode = props.TextureStyle
		props.RenderFlags = {'3'}

	if props.HasGloss:
		props.HasGloss = False
		props.ShaderId = '32769'
		props.TextureType1 = '0'
		props.TextureName1 = props.GlossTexture

@persistent
def convert_properties(dummy):
	for obj in bpy.data.objects:
		if obj.type != "MESH":
			continue
		props = obj.data.wow_props
		SetupFromOldProperties(props)

def menu_import_func(self, context):
	default_path = os.path.splitext(bpy.data.filepath)[0] + '.m2i'
	self.layout.operator(M2IImporter.bl_idname, text='M2 Intermediate (.m2i)').filepath = default_path

def menu_export_func(self, context):
	default_path = os.path.splitext(bpy.data.filepath)[0] + '.m2i'
	self.layout.operator(M2IExporter.bl_idname, text='M2 Intermediate (.m2i)').filepath = default_path

def register():
	for cls in classes:
		bpy.utils.register_class(cls)

	# Register the WindowManager property for pose tools
	bpy.types.WindowManager.iWowTools_WeightThreshold = bpy.props.FloatProperty(
		name="iWowTools_WeightThreshold",
		description="maximum vertex weight to be cleared",
		default=0.001,
		subtype='FACTOR',
		unit='NONE',
		min=0.0,
		max=1.0,
		soft_max=1.0)

	# Blender 2.80+ uses TOPBAR_MT_file_import / TOPBAR_MT_file_export
	bpy.types.TOPBAR_MT_file_import.prepend(menu_import_func)
	bpy.types.TOPBAR_MT_file_export.prepend(menu_export_func)

	bpy.app.handlers.load_post.append(convert_properties)

def unregister():
	bpy.types.TOPBAR_MT_file_import.remove(menu_import_func)
	bpy.types.TOPBAR_MT_file_export.remove(menu_export_func)

	if hasattr(bpy.types.WindowManager, 'iWowTools_WeightThreshold'):
		del bpy.types.WindowManager.iWowTools_WeightThreshold

	bpy.app.handlers.load_post.remove(convert_properties)

	for cls in reversed(classes):
		bpy.utils.unregister_class(cls)

if __name__ == '__main__':
	register()
