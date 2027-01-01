from abc import ABC, abstractmethod

from panda3d.core import NodePath
from panda3d.core import Geom, GeomNode, GeomTriangles
from panda3d.core import GeomEnums, GeomPoints
from panda3d.core import Mat4, Vec3
from panda3d.core import GeomVertexData
from panda3d.core import GeomVertexFormat, GeomVertexArrayFormat


class AbstractGeometry(ABC):

    @abstractmethod
    def create(self):
        """Must return a NodePath created using GeomNode.
        """
        pass

    @abstractmethod
    def get_geom_node(self):
        """Must return GeomNode.
        """
        pass


class ProceduralGeometry(AbstractGeometry):

    def create(self):
        geom_node = self.get_geom_node()
        model = NodePath(geom_node)
        model.set_two_sided(True)
        return model

    def create_format(self):
        """Return physical layout of the vertex data stored within a Geom
            and the number of floats on each vertex data row.
        """
        arr_format = GeomVertexArrayFormat()
        arr_format.add_column('vertex', 3, Geom.NTFloat32, Geom.CPoint)
        arr_format.add_column('normal', 3, Geom.NTFloat32, Geom.CNormal)
        arr_format.add_column('color', 4, Geom.NTFloat32, Geom.CColor)
        arr_format.add_column('texcoord', 2, Geom.NTFloat32, Geom.CTexcoord)

        fmt = GeomVertexFormat.register_format(arr_format)
        return fmt

    def get_stride(self, fmt):
        cols = fmt.get_columns()
        stride = sum(col.get_num_components() for col in cols)
        return stride

    def create_geom_node(self, vertex_count, vdata_values, prim_indices, name='vertex'):
        """Args:
            vertex_count (int): the number of vertices.
            vdata_values (array.array): vertex information.
            prim_indices (array.array): vertex order.
            name (str): the name of data.
        """
        fmt = self.create_format()
        vdata = GeomVertexData(name, fmt, Geom.UHStatic)
        vdata.unclean_set_num_rows(vertex_count)
        vdata_mem = memoryview(vdata.modify_array(0)).cast('B').cast('f')
        vdata_mem[:] = vdata_values

        prim = GeomTriangles(Geom.UHStatic)

        # force the index type of the primitive to NT_uint32 if indices higher
        # than 65535 are needed (the default is NT_uint16)
        if (type_code := prim_indices.typecode) == 'I':
            prim.set_index_type(Geom.NT_uint32)

        prim_array = prim.modify_vertices()
        prim_array.unclean_set_num_rows(len(prim_indices))
        prim_mem = memoryview(prim_array).cast('B').cast(type_code)
        prim_mem[:] = prim_indices
        geom_node = GeomNode('geomnode')
        geom = Geom(vdata)
        geom.add_primitive(prim)
        geom_node.add_geom(geom)
        return geom_node

    def tranform_vertices(self, vdata, axis_vec, bottom_center, rotation_deg):
        mat = Mat4(Mat4.ident_mat())

        if rotation_deg:
            mat *= Mat4.rotate_mat(rotation_deg, Vec3.up())

        if axis_vec.normalize():
            cross_vec = axis_vec.cross(Vec3.up())
            ref_vec = cross_vec if cross_vec.normalize() else Vec3.right()
            # The angle is positive if the rotation from this vector to other is clockwise
            # when looking in the direction of the ref vector.
            if angle := Vec3.up().signed_angle_deg(axis_vec, ref_vec):
                mat *= Mat4.rotate_mat(angle, ref_vec)

        if any(v for v in bottom_center):
            mat *= Mat4.translate_mat(*bottom_center)

        vdata.transform_vertices(mat)

    def add(self, geom_node, add_vdata, add_vert_cnt, add_prim):
        """Add geometry data to geom node.
            Args:
                geom_node (GeomNode): geom node to which geometry data are added.
                add_vdata (array.array or memoryview): vertices that will be added to the geom node.
                add_vert_cnt (int): the number of vertex data rows that will be added to the geom node.
                add_prim (array.array or memoryview): vertex order that will be added to the geom node.
        """
        geom = geom_node.modify_geom(0)
        vdata = geom.modify_vertex_data()
        old_vert_cnt = vdata.get_num_rows()
        stride = self.get_stride(vdata.get_format())
        old_vert_size = old_vert_cnt * stride
        vdata.set_num_rows(old_vert_cnt + add_vert_cnt)
        vdata_mem = memoryview(vdata.modify_array(0)).cast('B').cast('f')
        vdata_mem[old_vert_size:] = add_vdata

        prim = geom.modify_primitive(0)
        old_prim_cnt = prim.get_num_vertices()
        new_prim_cnt = old_prim_cnt + len(add_prim)
        prim_array = prim.modify_vertices()
        prim_array.set_num_rows(new_prim_cnt)

        type_code = add_prim.typecode
        prim_mem = memoryview(prim_array).cast('B').cast(type_code)

        prim_mem[old_prim_cnt:] = add_prim
        prim.offset_vertices(old_vert_cnt, old_prim_cnt, new_prim_cnt)

    def merge_geom(self, main_geom_nd, new_geom_nd, axis_vec, bottom_center, rotation_deg=0):
        new_geom = new_geom_nd.modify_geom(0)
        new_vdata = new_geom.modify_vertex_data()
        self.tranform_vertices(new_vdata, axis_vec, bottom_center, rotation_deg)
        new_vert_cnt = new_vdata.get_num_rows()
        new_vdata_mem = memoryview(new_vdata.modify_array(0)).cast('B').cast('f')

        new_prim = new_geom.modify_primitive(0)
        new_prim_array = new_prim.modify_vertices()
        new_prim_mem = memoryview(new_prim_array).cast('B').cast('H')
        self.add(main_geom_nd, new_vdata_mem, new_vert_cnt, new_prim_mem)


class ProceduralPoints(AbstractGeometry):

    def create(self):
        geom_node = self.get_geom_node()
        model = NodePath(geom_node)
        return model

    def create_geom_node(self, vertex_count, vdata_values, name='points'):
        fmt = GeomVertexFormat.get_v3()
        vdata = GeomVertexData(name, fmt, Geom.UH_static)
        vdata.unclean_set_num_rows(vertex_count)
        vdata_mem = memoryview(vdata.modify_array(0)).cast('B').cast('f')
        vdata_mem[:] = vdata_values

        prim = GeomPoints(GeomEnums.UH_static)
        prim.add_next_vertices(vertex_count)

        geom = Geom(vdata)
        geom.add_primitive(prim)
        geom_node = GeomNode('geomnode')
        geom_node.add_geom(geom)

        return geom_node
