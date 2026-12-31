import array
import math

from panda3d.core import Vec3, Point3, Vec2

from .create_geometry import ProceduralGeometry


class PyramidGeometry:
    """A mixin class for creating pyramids.
    """

    def create_bottom_cap_triangles(self, index_offset, vdata_values, prim_indices):
        vertex_cnt = 0

        # the bottom cap center and triangle vertices
        vertex_cnt += self.create_cap_triangles(vdata_values, bottom=True)

        # the vertex order of the bottom cap triangles
        for i in range(index_offset + 1, index_offset + self.segs_c + 1):
            prim_indices.extend((index_offset, i + 1, i))

        return vertex_cnt

    def create_bottom_cap_quads(self, index_offset, vdata_values, prim_indices):
        vertex_cnt = 0

        # bottom cap quad vertices
        vertex_cnt = self.create_cap_quad_vertices(vdata_values, bottom=True)

        # the vertex order of the bottom cap quads
        index_offset += (self.segs_c + 1) if self.bottom_inner_radius else 1
        n = 0 if self.bottom_inner_radius else 1

        for i in range(n, self.segs_bc):
            for j in range(self.segs_c):
                vi1 = index_offset + i * (self.segs_c + 1) + j
                vi2 = vi1 - self.segs_c - 1
                vi3 = vi2 + 1
                vi4 = vi1 + 1
                prim_indices.extend([*(vi1, vi2, vi3), *(vi1, vi3, vi4)])

        return vertex_cnt

    def create_mantle_quads(self, index_offset, vdata_values, prim_indices):
        # mantle quad vertices
        vertex_cnt = self.create_mantle_quad_vertices(vdata_values)

        # the vertex order of the mantle quads
        n = self.segs_c + 1

        for i in range(1, self.segs_a + 1):
            for j in range(self.segs_c):
                vi1 = index_offset + i * n + j
                vi2 = vi1 - n
                vi3 = vi2 + 1
                vi4 = vi1 + 1
                prim_indices.extend((vi1, vi2, vi4) if self.invert else (vi1, vi2, vi3))
                prim_indices.extend((vi2, vi3, vi4) if self.invert else (vi1, vi3, vi4))

        return vertex_cnt

    def create_top_cap_triangles(self, index_offset, vdata_values, prim_indices):
        vertex_cnt = 0

        # the top cap triangle vertices
        vertex_cnt += self.create_cap_triangles(vdata_values, bottom=False)

        # the vertex order of the top cap triangles
        for i in range(index_offset + 1, index_offset + self.segs_c + 1):
            prim_indices.extend((index_offset, i, i + 1))

        return vertex_cnt

    def create_top_cap_quads(self, index_offset, vdata_values, prim_indices):
        vertex_cnt = 0

        # top cap quad vertices
        vertex_cnt = self.create_cap_quad_vertices(vdata_values, bottom=False)

        # the vertex order of the top cap quads
        index_offset += (self.segs_c + 1) if self.top_inner_radius else 1
        n = 0 if self.top_inner_radius else 1

        for i in range(n, self.segs_tc):
            for j in range(self.segs_c):
                vi1 = index_offset + i * (self.segs_c + 1) + j
                vi2 = vi1 - self.segs_c - 1
                vi3 = vi2 + 1
                vi4 = vi1 + 1
                prim_indices.extend([*(vi1, vi3, vi2), *(vi1, vi4, vi3)])

        return vertex_cnt

    def create_pyramid(self, vertex_cnt, vdata_values, prim_indices):
        if self.segs_bc and self.bottom_radius > 0:
            sub_total = vertex_cnt

            if not self.bottom_inner_radius:
                vertex_cnt += self.create_bottom_cap_triangles(sub_total, vdata_values, prim_indices)

            if self.bottom_thickness:
                vertex_cnt += self.create_bottom_cap_quads(sub_total, vdata_values, prim_indices)

        vertex_cnt += self.create_mantle_quads(vertex_cnt, vdata_values, prim_indices)

        if self.segs_tc and self.top_radius > 0:
            sub_total = vertex_cnt

            if not self.top_inner_radius:
                vertex_cnt += self.create_top_cap_triangles(sub_total, vdata_values, prim_indices)

            if self.top_thickness:
                vertex_cnt += self.create_top_cap_quads(sub_total, vdata_values, prim_indices)

        return vertex_cnt


class PyramidSliceCapGeometry:
    """A mixin class for creating cross-sectional views of a pyramid.
    """

    def create_slice_cap_quads(self, index_offset, vdata_values, prim_indices):
        max_radius = max(self.bottom_radius, self.top_radius)
        delta_inner_radius = self.top_inner_radius - self.bottom_inner_radius
        direction = -1. if self.invert else 1.
        vertex_cnt = 0

        for is_start in (True, False):
            vertex_cnt += self.create_slice_cap_quad_vertices(
                vdata_values, is_start, direction, delta_inner_radius, max_radius)

            for _ in range(self.segs_sc_a):
                for j in range(self.segs_sc_r):
                    vi1 = index_offset + j
                    vi2 = vi1 + self.segs_sc_r + 1
                    vi3 = vi1 + 1
                    vi4 = vi2 + 1

                    if is_start:
                        prim_indices.extend((vi1, vi3, vi2) if self.invert else (vi1, vi2, vi3))
                        prim_indices.extend((vi2, vi3, vi4) if self.invert else (vi2, vi4, vi3))
                    else:
                        prim_indices.extend((vi1, vi2, vi3) if self.invert else (vi1, vi3, vi2))
                        prim_indices.extend((vi2, vi4, vi3) if self.invert else (vi2, vi3, vi4))

                index_offset += self.segs_sc_r + 1
            index_offset += self.segs_sc_r + 1

        return vertex_cnt

    def create_slice_cap_quad_vertices(self, vdata_values, is_start, direction,
                                       delta_inner_radius, max_radius):
        vertex_cnt = 0

        if is_start:
            normal = Vec3(0, direction, 0)
        else:
            angle = self.delta_rad * self.segs_c
            c = math.cos(angle)
            s = -math.sin(angle)
            normal = Vec3(s, -c, 0.) * direction

        for i in range(self.segs_sc_a + 1):
            f = i / self.segs_sc_a
            radius = self.bottom_radius + self.delta_radius * f
            inner_radius = self.bottom_inner_radius + delta_inner_radius * f
            z = self.height * f

            for j in range(self.segs_sc_r + 1):
                r = inner_radius + (radius - inner_radius) * j / self.segs_sc_r
                vertex = Point3(r, 0., z) if is_start else Point3(r * c, r * s, z)

                coef = .5 if is_start else -.5
                u = .5 + coef * r / max_radius * -1 * direction
                uv = Vec2(u, f)

                vdata_values.extend([*vertex, *self.color, *normal, *uv])
                vertex_cnt += 1

        return vertex_cnt


class Cone(PyramidGeometry, PyramidSliceCapGeometry, ProceduralGeometry):
    """A class for creating cones by increasing the number of corners at the base of a pyramid,
       which has a regular polyhedron as its base, to make it more circular.

        Args:
            height (float): Height of the cone; default is 2.
            segs_c (int): Subdivisions of the mantle along a circular cross-section; mininum is 3; default is 40.
            segs_a (int): Subdivisions of the mantle along the axis of rotation; minimum is 1; default is 2.
            segs_bottom_cap (int): Radial subdivisions of the bottom cap; 0 (no cap); default is 2.
            segs_top_cap(int): Radial subdivisions of the top cap; 0 (no cap); default is 2.
            slice_deg (float):
                The angle of the pie slice removed from the cone, in degrees; default is 0.
                0 <= slice_deg <= 360
            bottom_radius (float):
                The bottom radius of the cone; greater than 0; default is 1.
                If both bottom_radius and top_radius are 0 or less, both default to 1.0.
            top_radius (float):
                The top radius of the cone; greater than or equal to 0; default is 0.
                If both bottom_radius and top_radius are 0 or less, both default to 1.0.
            bottom_inner_radius (float):
                The bottom inner radius of the cone.
                0 <= bottom_inner_radius <= bottom_radius; default is 0.
            top_inner_radius (float)
                The top inner radius of the cone.
                0 <= top_inner_radius <= top_radius; default is 0.
            slice_caps_radial (int): Subdivisions of both slice caps, along the radius; 0 (no cap); default is 2.
            slice_caps_axial (int): Subdivisions of both slice caps, along the axis of rotation; ; default is 2.
            invert (bool): Whether or not the geometry should be rendered inside-out; default is False.
    """

    def __init__(self, height=2., segs_c=40, segs_a=2, segs_bottom_cap=2, segs_top_cap=2, slice_deg=0.,
                 bottom_radius=1., top_radius=0., bottom_inner_radius=0., top_inner_radius=0.,
                 slice_caps_radial=2, slice_caps_axial=2, invert=False):
        self.color = (1, 1, 1, 1)
        self.height = height
        self.segs_c = segs_c
        self.segs_a = segs_a
        self.segs_bc = segs_bottom_cap
        self.segs_tc = segs_top_cap
        self.slice_deg = slice_deg

        self.bottom_radius = bottom_radius
        self.bottom_inner_radius = bottom_inner_radius
        self.top_radius = top_radius
        self.top_inner_radius = top_inner_radius

        self.segs_sc_r = slice_caps_radial
        self.segs_sc_a = slice_caps_axial
        self.invert = invert

    def define_variables(self):
        self.bottom_radius = max(0.0, self.bottom_radius)
        self.top_radius = max(0.0, self.top_radius)

        if self.bottom_radius == 0.0 and self.top_radius == 0.0:
            self.bottom_radius = 1.0
            self.top_radius = 1.0

        self.bottom_inner_radius = min(self.bottom_radius, max(0.0, self.bottom_inner_radius))
        self.top_inner_radius = min(self.top_radius, max(0.0, self.top_inner_radius))

        self.bottom_thickness = self.bottom_radius - self.bottom_inner_radius
        self.top_thickness = self.top_radius - self.top_inner_radius
        self.delta_radius = self.top_radius - self.bottom_radius
        self.slice_rad = math.pi * self.slice_deg / 180
        self.delta_rad = math.pi * ((360. - self.slice_deg) / 180.) / self.segs_c

    def create_cap_triangles(self, vdata_values, bottom=True):
        # cap triangle vertices
        direction = -1. if self.invert else 1.
        normal = Vec3(0., 0., 1.) if self.invert else Vec3(0., 0., -1.)

        if bottom:
            height = 0
            segs_cap = self.segs_bc
            cap_radius = self.bottom_radius
        else:
            normal *= -1
            height = self.height
            segs_cap = self.segs_tc
            cap_radius = self.top_radius

        radius = cap_radius / segs_cap
        vertex_cnt = 0

        for i in range(self.segs_c + 1):
            if i == 0:
                uv = Vec2(.5, .5)
                vertex = Point3(0, 0, height)
                vdata_values.extend([*vertex, *self.color, *normal, *uv])
                vertex_cnt += 1

            angle = self.delta_rad * i + (0. if self.invert else self.slice_rad)
            c = math.cos(angle)
            s = math.sin(angle) * direction
            vertex = Point3(radius * c, radius * s, height)

            u = .5 + .5 * c / segs_cap
            v = .5 + .5 * s * -direction / segs_cap
            uv = Vec2(u, v)

            vdata_values.extend([*vertex, *self.color, *normal, *uv])
            vertex_cnt += 1

        return vertex_cnt

    def create_cap_quad_vertices(self, vdata_values, bottom=True):
        direction = -1 if self.invert else 1
        normal = Vec3(0., 0., 1.) if self.invert else Vec3(0., 0., -1.)

        if bottom:
            height = 0
            segs_cap = self.segs_bc
            cap_radius = self.bottom_radius
            cap_inner_radius = self.bottom_inner_radius
            cap_thickness = self.bottom_thickness
        else:
            normal *= -1
            height = self.height
            cap_radius = self.top_radius
            segs_cap = self.segs_tc
            cap_inner_radius = self.top_inner_radius
            cap_thickness = self.top_thickness

        # the cap quad vertices
        n = 0 if cap_inner_radius else 1
        vertex_cnt = 0

        for i in range(n, segs_cap + 1 - n):
            tmp_radius = cap_inner_radius + cap_thickness * (i + n) / segs_cap

            for j in range(self.segs_c + 1):
                angle = self.delta_rad * j + (0 if self.invert else self.slice_rad)
                c = math.cos(angle)
                s = math.sin(angle) * direction
                vertex = Point3(tmp_radius * c, tmp_radius * s, height)

                r = tmp_radius / cap_radius
                u = .5 + .5 * c * r
                v = .5 + .5 * s * -direction * r
                uv = Vec2(u, v)

                vdata_values.extend([*vertex, *self.color, *normal, *uv])
                vertex_cnt += 1

        return vertex_cnt

    def create_mantle_quad_vertices(self, vdata_values):
        direction = -1. if self.invert else 1.
        delta_radius = self.top_radius - self.bottom_radius
        vertex_cnt = 0

        # the mantle quad vertices
        for i in range(self.segs_a + 1):
            radius = self.bottom_radius + delta_radius * i / self.segs_a
            z = self.height * i / self.segs_a
            v = i / self.segs_a

            for j in range(self.segs_c + 1):
                angle = self.delta_rad * j + (0. if self.invert else self.slice_rad)
                c = math.cos(angle)
                s = math.sin(angle) * direction
                vertex = Point3(radius * c, radius * s, z)

                normal = Vec3(c, s, -delta_radius / self.height).normalized()
                normal *= direction

                u = j / self.segs_c
                uv = Vec2(u, v)

                vdata_values.extend([*vertex, *self.color, *normal, *uv])
                vertex_cnt += 1

        return vertex_cnt

    def get_geom_node(self):
        self.define_variables()

        vdata_values = array.array('f', [])
        prim_indices = array.array('H', [])
        vertex_cnt = 0

        # Create an outer cone.
        vertex_cnt = self.create_pyramid(vertex_cnt, vdata_values, prim_indices)

        if self.segs_sc_r and self.segs_sc_a and self.slice_deg \
                and (self.bottom_thickness or self.top_thickness):
            vertex_cnt += self.create_slice_cap_quads(vertex_cnt, vdata_values, prim_indices)

        # Create an inner cone (only mantle).
        if self.bottom_inner_radius or self.top_inner_radius:
            cone_maker = Cone(
                height=self.height,
                segs_c=self.segs_c,
                segs_a=self.segs_a,
                segs_bottom_cap=0,
                segs_top_cap=0,
                slice_deg=self.slice_deg,
                bottom_radius=self.bottom_inner_radius,
                top_radius=self.top_inner_radius,
                bottom_inner_radius=0,
                top_inner_radius=0,
                slice_caps_radial=0,
                slice_caps_axial=0,
                invert=not self.invert
            )

            geom_node = cone_maker.get_geom_node()
            self.add(geom_node, vdata_values, vertex_cnt, prim_indices)
            return geom_node

        # Create the geom node.
        geom_node = self.create_geom_node(
            vertex_cnt, vdata_values, prim_indices, self.__class__.__name__.lower())
        return geom_node