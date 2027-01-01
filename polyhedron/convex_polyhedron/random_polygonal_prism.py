import array

import numpy as np
from panda3d.core import Vec3, Point3, Vec2

from .convex_polyhedron import PrismatoidVertexData
from ...create_geometry import ProceduralGeometry
from ...cylinder import CylinderGeometry


class RandomPolygonalPrism(CylinderGeometry, PrismatoidVertexData, ProceduralGeometry):
    """A class that generates a random polygonal prism based on the specified
       vertex coordinates of a base plane.

        Args:
            vertices: (list):
                Vertex coordinates of the convex polygon forming the base.
                The following specifications are possible
                    1. Numpy.ndarray        : array([[x1, y1, 0], [x2, y2, 0],...,[xn, yn, 0]])
                    2. list                 : [[x1, y1, 0], [x2, y2, 0], ..., [xn, yn, 0]]
                    3. list of Numpy.ndarray: [array([x1, y1, 0]), array([x2, y2, 0]),...,array([xn, yn, 0])]
            thickness_ratio:
                Specify, on a scale of 0 to 1, what percentage of the radius should be the thickness; default is 1.
                The radius is calculated dynamically based on the specified vertices.
                If a value less than 0 is specified, default to 0; if a value greater than 1 is specified, default to 1.
            height (float): The height of the prism; must be greater than 0; default is 1.
            segs_a (int): Subdivisions of the mantle along the axis of rotation; minimum is 1; default is 2.
            segs_top_cap (int): Radial subdivisions of the top cap; minimum = 0; default is 3.
            segs_bottom_cap (int): Radial subdivisions of the bottom cap; minimum = 0; default is 3.
            invert (bool): Whether or not the geometry should be rendered inside-out; default is False.
    """

    def __init__(self, vertices, thickness_ratio=1., height=1., segs_a=2,
                 segs_top_cap=3, segs_bottom_cap=3, invert=False):
        self.color = (1, 1, 1, 1)
        self.vertices = vertices
        self.thickness_ratio = thickness_ratio
        self.height = height
        self.segs_a = segs_a
        self.segs_tc = segs_top_cap
        self.segs_bc = segs_bottom_cap
        self.invert = invert

    def define_variables(self):
        self.segs_c = len(self.vertices)
        vertices = np.array(self.vertices)

        center, self.radius = self.calc_center_and_radius(vertices)
        self.center = np.append(center, 0)

        self.thickness = self.radius * max(0, min(1, self.thickness_ratio))
        self.inner_radius = self.radius - self.thickness

        self.shifted_vertices = vertices - self.center
        self.shifted_vertices = np.vstack([self.shifted_vertices, self.shifted_vertices[0]])
        self.edge_length = self.calc_perimeter(self.shifted_vertices)

    def create_cap_triangles(self, vdata_values, bottom=True):
        normal = Vec3(0, 0, 1) if self.invert else Vec3(0, 0, -1)
        segs_cap = self.segs_bc if bottom else self.segs_tc

        if not bottom:
            normal *= -1

        height = 0 if bottom else self.height
        direction = -1 if self.invert else 1
        r = self.radius / segs_cap
        vertex_cnt = 0

        # cap center and triangle vertices
        for i, shifted_vert in enumerate(self.shifted_vertices):
            if i == 0:
                vertex = Point3(0, 0, height)
                uv = Vec2(0.5, 0.5)
                vdata_values.extend([*vertex, *normal, *self.color, *uv])
                vertex_cnt += 1

            vertex = Point3(*shifted_vert[:2] / segs_cap, height)
            u = 0.5 + vertex.x / r * 0.5 / segs_cap
            _direction = -direction if bottom else direction
            v = 0.5 + vertex.y / r * 0.5 * _direction / segs_cap

            vdata_values.extend([*vertex, *normal, *self.color, *(u, v)])
            vertex_cnt += 1

        return vertex_cnt

    def create_cap_quad_vertices(self, vdata_values, bottom=True):
        normal = Vec3(0, 0, 1) if self.invert else Vec3(0, 0, -1)
        segs_cap = self.segs_bc if bottom else self.segs_tc

        if not bottom:
            normal *= -1

        height = 0 if bottom else self.height
        direction = -1 if self.invert else 1
        n = 0 if self.inner_radius else 1
        vertex_cnt = 0

        # cap quad vertices
        for i in range(n, segs_cap + 1 - n):
            r = self.inner_radius + self.thickness * (i + n) / segs_cap

            for shifted_vert in self.shifted_vertices:
                _r = r / self.radius
                vertex = Point3(*shifted_vert[:2] * _r, height)
                u = 0.5 + vertex.x / r * 0.5 * _r
                _direction = -direction if bottom else direction
                v = 0.5 + vertex.y / r * 0.5 * _direction * _r

                vdata_values.extend([*vertex, *normal, *self.color, *(u, v)])
                vertex_cnt += 1

        return vertex_cnt

    def create_mantle_quad_vertices(self, vdata_values):
        direction = -1 if self.invert else 1
        vertex_cnt = 0

        # mantle quad vertices
        for i in range(self.segs_a + 1):
            f = i / self.segs_a
            z = self.height * f
            v = f

            for j, shifted_vert in enumerate(self.shifted_vertices):
                vertex = Point3(*shifted_vert[:2], z)
                normal = Vec3(vertex.x, vertex.y, 0.0).normalized() * direction

                u = j / self.segs_c
                uv = Vec2(u, v)

                vdata_values.extend([*vertex, *normal, *self.color, *uv])
                vertex_cnt += 1

        return vertex_cnt

    def get_geom_node(self):
        self.define_variables()

        # Create an outer cylinder.
        vdata_values = array.array('f', [])
        prim_indices = array.array('I', [])
        vertex_cnt = 0
        vertex_cnt = self.create_cylinder(vertex_cnt, vdata_values, prim_indices)

        if self.inner_radius:
            cylinder_maker = RandomPolygonalPrism(
                vertices=np.array(self.vertices) * (self.inner_radius / self.radius),
                thickness_ratio=1.0,
                height=self.height,
                segs_a=self.segs_a,
                segs_top_cap=0,
                segs_bottom_cap=0,
                invert=not self.invert
            )

            geom_node = cylinder_maker.get_geom_node()
            self.add(geom_node, vdata_values, vertex_cnt, prim_indices)
            return geom_node

        # Create the geom node.
        geom_node = self.create_geom_node(
            vertex_cnt, vdata_values, prim_indices, self.__class__.__name__.lower())
        return geom_node