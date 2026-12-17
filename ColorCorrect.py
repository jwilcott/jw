"""JW shelf - insert or edit a Redshift color correction."""
import maya.cmds as cmds
import maya.mel as mel


def _jw_color_correct():
    kind = 'RedshiftColorCorrection'
    objects = cmds.ls(selection=True, objectsOnly=True, long=True)
    shapes = cmds.ls(objects, dag=True, shapes=True, noIntermediate=True, long=True) if objects else []
    groups = set(cmds.listConnections(shapes, type='shadingEngine', s=False, d=True) or []) if shapes else set()
    materials = set()
    for group in groups:
        for attr in ('rsSurfaceShader', 'surfaceShader'):
            plug = group + '.' + attr
            if cmds.objExists(plug):
                source = cmds.connectionInfo(plug, sourceFromDestination=True)
                if source:
                    materials.add(source.split('.')[0])
                    break
    materials.difference_update(('lambert1', 'standardSurface1'))
    if not materials:
        cmds.warning('CC - Select geometry with an assigned non-default material.')
        return
    if kind not in cmds.allNodeTypes():
        cmds.warning('CC - Load the Redshift plug-in first.')
        return

    nodes = []
    cmds.undoInfo(openChunk=True, chunkName='JW Color Correction')
    try:
        for mat in sorted(materials):
            dest = next((mat + '.' + a for a in ('base_color', 'diffuse_color', 'baseColor', 'color')
                         if cmds.objExists(mat + '.' + a)), None)
            if not dest or cmds.getAttr(dest, type=True) not in ('float3', 'double3'):
                cmds.warning('CC - No supported color on ' + mat)
                continue
            src = cmds.connectionInfo(dest, sourceFromDestination=True)
            if src and cmds.nodeType(src.split('.')[0]) == kind:
                nodes.append(src.split('.')[0])
                continue
            if cmds.getAttr(dest, lock=True) or (not src and cmds.listConnections(dest, s=True, d=False)):
                cmds.warning('CC - Skipping locked or separately wired channels on ' + mat)
                continue
            node = cmds.shadingNode(kind, asUtility=True, name=mat.split(':')[-1] + '_CC')
            try:
                if src:
                    cmds.connectAttr(src, node + '.input')
                else:
                    cmds.setAttr(node + '.input', *cmds.getAttr(dest)[0], type='double3')
                cmds.connectAttr(node + '.outColor', dest, force=True)
            except RuntimeError as error:
                cmds.delete(node)
                if src and not cmds.connectionInfo(dest, sourceFromDestination=True):
                    cmds.connectAttr(src, dest)
                cmds.warning('CC - ' + str(error))
                continue
            nodes.append(node)
        if nodes:
            cmds.select(nodes, replace=True)
            mel.eval('showEditorExact("' + nodes[-1] + '")')
    finally:
        cmds.undoInfo(closeChunk=True)


_jw_color_correct()
