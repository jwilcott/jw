#Reveal Shader in Attribute Editor for selected object
#if redshift shader is plugged into shading group, it will be selected in the attribute editor

import maya.cmds as cmds

def select_shader_from_selection():
    """Selects the shader(s) attached to the currently selected object(s)."""
    # Use long=True to get unique path names
    selected_objects = cmds.ls(selection=True, long=True, type='transform') or []
    selected_shapes = cmds.ls(selection=True, long=True, type='shape') or []
    volume_shapes = [
        shape for shape in selected_shapes
        if cmds.nodeType(shape) == 'RedshiftVolumeShape'
    ]

    if not selected_objects and not volume_shapes:
        cmds.warning("Please select an object.")
        return

    shaders_to_select = []
    shapes = volume_shapes
    for obj in selected_objects:
        shapes.extend(cmds.listRelatives(obj, shapes=True, fullPath=True) or [])

    for shape in dict.fromkeys(shapes):
        if cmds.nodeType(shape) == 'RedshiftVolumeShape':
            shader_inputs = ('rsVolumeShader', 'volumeShader')
        else:
            shader_inputs = ('rsSurfaceShader', 'surfaceShader')

        shading_groups = cmds.listConnections(shape, type='shadingEngine') or []
        for sg in shading_groups:
            for attribute in shader_inputs:
                if not cmds.attributeQuery(attribute, node=sg, exists=True):
                    continue
                shaders = cmds.listConnections(
                    sg + "." + attribute, source=True, destination=False
                )
                if shaders:
                    shaders_to_select.extend(shaders)
                    break

    if shaders_to_select:
        # Ensure the final list is unique before selecting
        cmds.select(list(set(shaders_to_select)), replace=True)
    else:
        cmds.warning("No shaders found attached to the selected object(s).")

select_shader_from_selection()
