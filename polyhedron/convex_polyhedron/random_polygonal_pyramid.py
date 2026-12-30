import array
import math

import numpy as np
from panda3d.core import Vec3, Point3, Vec2

from ...create_geometry import ProceduralGeometry
from ...cone import PyramidGeometry

# PrismatoidData または PrismatoidVertexDataをRandomPolygonalPrismとのmixinにする。

class RandomPolygonalPyramid(PyramidGeometry, ProceduralGeometry):
    """A class that generates a random polygonal pyramid based on the
       vertex coordinates of a specified base plane

        Args:
            vertices: (list or Numpy.ndarray):
                Vertex coordinates of the convex polygon forming the base.
                The following specifications are possible
                    1. Numpy.ndarray        : array([[x1, y1, 0], [x2, y2, 0],......,[xn, yn, 0]])
                    2. list                 : [[x1, y1, 0], [x2, y2, 0], ...., [xn, yn, 0]]
                    3. list of Numpy.ndarray: [array([x1, y1, 0]), array([x2, y2, 0]),......,array([xn, yn, 0])]
            height (float): length of the pyramid, must be greater than 0; default is 2.
            bottom_ratio (float):
                Specifies how much to scale the original base area; must be 0 or greater.
                If both bottom_ratio and top_ratio are 0, both default to 1.0.
            top_ratio (float):
                Specifies how much to scale the original top area; must be 0 or greater.
                If both bottom_ratio and top_ratio are 0, both default to 1.0.
            bottom_thickness_ratio (float):
                Specify, on a scale of 0 to 1, what percentage of the bottom radius should be the thickness.
                If the value is greater than 0 but less than 1, a cavity will form.
                The bottom radius is calculated dynamically based on the specified vertices.
            top_thickness_ratio (float):
                Specify, on a scale of 0 to 1, what percentage of the top radius should be the thickness.
                If the value is greater than 0 but less than 1, a cavity will form.
                The top radius is calculated dynamically based on the specified vertices.
            segs_a (int): Subdivisions of the mantle along the axis of rotation; minimum is 1; default is 2.
            segs_top_cap (int): Radial subdivisions of the top cap; minimum = 0; default is 3.
            segs_bottom_cap (int): Radial subdivisions of the bottom cap; minimum = 0; default is 3.
            invert (bool): Whether or not the geometry should be rendered inside-out; default is False.
    """

    def __init__(self, vertices, height=2, bottom_ratio=1., top_ratio=0., bottom_thickness_ratio=1.,
                 top_thickness_ratio=1., segs_a=2, segs_top_cap=3, segs_bottom_cap=3, invert=False):
        self.color = (1, 1, 1, 1)
        self.vertices = vertices
        self.height = height
        self.bottom_ratio = bottom_ratio
        self.top_ratio = top_ratio
        self.b_thickness_ratio = bottom_thickness_ratio
        self.t_thickness_ratio = top_thickness_ratio
        self.segs_a = segs_a
        self.segs_tc = segs_top_cap
        self.segs_bc = segs_bottom_cap
        self.invert = invert

    def define_variables(self):
        self.segs_c = len(self.vertices)
        vertices = np.array(self.vertices)

        self.bottom_ratio = max(0.0, self.bottom_ratio)
        self.top_ratio = max(0.0, self.top_ratio)

        if self.bottom_ratio == 0.0 and self.top_ratio == 0.0:
            self.bottom_ratio = 1.0
            self.top_ratio = 1.0

        # define bottom variables
        bottom_vertices = vertices * self.bottom_ratio
        # When bottom_ratio is 0.0, bottom_vertices becomes an array of zeros.
        # In this case, calc_center_and_radius returns (center=[0, 0], radius=0.0), since the edge lengths are zero,
        # the condition len(pts) < 3 is satisfied.
        bottom_center, self.bottom_radius = self.calc_center_and_radius(bottom_vertices)
        # Set the center of the vertices of the original convex polygon as the center of the pyramid.
        self.center = np.append(bottom_center, 0.0)

        self.bottom_thickness = self.bottom_radius * max(0, min(1, self.b_thickness_ratio))
        self.bottom_inner_radius = self.bottom_radius - self.bottom_thickness

        self.b_shifted_vertices = bottom_vertices - self.center
        self.b_shifted_vertices = np.vstack([self.b_shifted_vertices, self.b_shifted_vertices[0]])
        self.bottom_edge_length = self.calc_perimeter(self.b_shifted_vertices)

        # define top variables
        top_vertices = vertices * self.top_ratio
        top_center, self.top_radius = self.calc_center_and_radius(top_vertices)
        top_center = np.append(top_center, 0.0)

        self.top_thickness = self.top_radius * max(0, min(1, self.t_thickness_ratio))
        self.top_inner_radius = self.top_radius - self.top_thickness

        self.t_shifted_vertices = top_vertices - top_center
        self.t_shifted_vertices = np.vstack([self.t_shifted_vertices, self.t_shifted_vertices[0]])

    def calc_center_and_radius(self, vertices, normal_tol=1e-9):
        """Find the center and radius of an irregular polygon
           by determining its greatest inscribed circle.
            Args:
                vertices (Numpy.ndarray):
                    Vertex Coordinates of a Polygon.
                    Numpy.ndarry or list or Numpy.ndarray.
                normal_tol (float):
                    Tolerance for checking the determinant of the normal matrix.
                    Default is 1e-9.
            Returns:
                Numpy.ndarry: Center Coordinates. array([x, y])
                float: radius
        """
        pts = np.array(vertices, dtype=float)[:, :2]
        if len(pts) == 0:
            return np.zeros(2, dtype=float), 0.0

        # If it's clockwise, align it counterclockwise
        next_pts = np.roll(pts, -1, axis=0)
        if np.sum(pts[:, 0] * next_pts[:, 1] - pts[:, 1] * next_pts[:, 0]) < 0:
            pts = pts[::-1]
            next_pts = np.roll(pts, -1, axis=0)

        edges = next_pts - pts
        lengths = np.linalg.norm(edges, axis=1)
        valid = lengths > 1e-12
        pts, edges, lengths = pts[valid], edges[valid], lengths[valid]

        if len(pts) < 3:
            center = np.mean(pts, axis=0) if len(pts) > 0 else np.zeros(2, dtype=float)
            return center, 0.0

        normals = np.column_stack([-edges[:, 1], edges[:, 0]]) / lengths[:, None]
        b = np.einsum('ij,ij->i', normals, pts)

        center = np.mean(pts, axis=0)
        step = np.max(np.ptp(pts, axis=0)) * 0.25

        for _ in range(180):
            dists = normals @ center - b
            center += step * normals[np.argmin(dists)]
            step *= 0.945

        dists = normals @ center - b
        top3 = np.argsort(dists)[:3]
        A3 = np.column_stack([normals[top3], -np.ones(3)])

        if abs(np.linalg.det(A3)) > normal_tol:
            sol = np.linalg.solve(A3, b[top3])
            if np.all(normals @ sol[:2] - sol[2] >= b - 1e-9) \
                    and sol[2] >= np.min(dists) - 1e-9:
                return sol[:2], float(sol[2])

        return center, float(np.min(dists))

    def create_cap_triangles(self, vdata_values, bottom=True):
        direction = -1 if self.invert else 1
        normal = Vec3(0, 0, 1) if self.invert else Vec3(0, 0, -1)

        if bottom:
            height = 0
            segs_cap = self.segs_bc
            cap_radius = self.bottom_radius
            shifted_vertices = self.b_shifted_vertices
        else:
            normal *= -1
            height = self.height
            segs_cap = self.segs_tc
            cap_radius = self.top_radius
            shifted_vertices = self.t_shifted_vertices

        r = cap_radius / segs_cap
        vertex_cnt = 0

        # cap center and triangle vertices
        for i, shifted_vert in enumerate(shifted_vertices):
            if i == 0:
                vertex = Point3(0, 0, height)
                uv = Vec2(0.5, 0.5)
                vdata_values.extend([*vertex, *self.color, *normal, *uv])
                vertex_cnt += 1

            vertex = Point3(*shifted_vert[:2] / segs_cap, height)

            u = 0.5 + vertex.x / r * 0.5 / segs_cap
            _direction = -direction if bottom else direction
            v = 0.5 + vertex.y / r * 0.5 * _direction / segs_cap

            vdata_values.extend([*vertex, *self.color, *normal, *(u, v)])
            vertex_cnt += 1

        return vertex_cnt

    def create_cap_quad_vertices(self, vdata_values, bottom=True):
        direction = -1 if self.invert else 1
        normal = Vec3(0, 0, 1) if self.invert else Vec3(0, 0, -1)

        if bottom:
            height = 0
            segs_cap = self.segs_bc
            cap_radius = self.bottom_radius
            cap_inner_radius = self.bottom_inner_radius
            cap_thickness = self.bottom_thickness
            shifted_vertices = self.b_shifted_vertices
        else:
            normal *= -1
            height = self.height
            segs_cap = self.segs_tc
            cap_radius = self.top_radius
            cap_inner_radius = self.top_inner_radius
            cap_thickness = self.top_thickness
            shifted_vertices = self.t_shifted_vertices

        n = 0 if cap_inner_radius else 1
        vertex_cnt = 0

        # cap quad vertices
        for i in range(n, segs_cap + 1 - n):
            r = cap_inner_radius + cap_thickness * (i + n) / segs_cap

            for shifted_vert in shifted_vertices:
                _r = r / cap_radius
                vertex = Point3(*shifted_vert[:2] * _r, height)
                u = 0.5 + vertex.x / r * 0.5 * _r
                _direction = -direction if bottom else direction
                v = 0.5 + vertex.y / r * 0.5 * _direction * _r

                vdata_values.extend([*vertex, *self.color, *normal, *(u, v)])
                vertex_cnt += 1

        return vertex_cnt

    def create_mantle_quad_vertices(self, vdata_values):
        direction = -1 if self.invert else 1
        delta_radius = self.top_radius - self.bottom_radius
        vertex_cnt = 0

        # the mantle quad vertices
        for i in range(self.segs_a + 1):
            f = i / self.segs_a
            z = self.height * f
            v = f

            for j, (b_vert, t_vert) in enumerate(zip(self.b_shifted_vertices, self.t_shifted_vertices)):
                xy = b_vert[:2] * (1.0 - f) + t_vert[:2] * f
                vertex = Point3(*xy, z)

                ref = b_vert[:2] if self.bottom_ratio >= self.top_ratio else t_vert[:2]
                r_xy = math.hypot(ref[0], ref[1])
                ratio = max(self.bottom_ratio, self.top_ratio)
                # By dividing delta_radius by ratio, ensure a consistent scale ratio and calculate
                # a normal vector that matches the slope angle regardless of the magnification or orientation.
                normal = Vec3(ref[0], ref[1], -r_xy * (delta_radius / ratio) / self.height).normalized()
                normal *= direction

                u = j / self.segs_c
                uv = Vec2(u, v)
                vdata_values.extend([*vertex, *self.color, *normal, *uv])
                vertex_cnt += 1

        return vertex_cnt

    def calc_perimeter(self, vertices):
        edges = np.diff(vertices, axis=0, append=[vertices[0]])
        edge_lengths = np.sqrt(np.sum(edges ** 2, axis=1))
        edge_length = np.sum(edge_lengths)
        return edge_length

    def get_geom_node(self):
        self.define_variables()

        # Create an outer random polygonal pyramid.
        vdata_values = array.array('f', [])
        prim_indices = array.array('I', [])
        vertex_cnt = 0
        vertex_cnt += self.create_pyramid(vertex_cnt, vdata_values, prim_indices)

        # Create an innter random polygonal pyramid (only mantle).
        if self.bottom_inner_radius or self.top_inner_radius:
            bottom_hole = self.bottom_ratio * (1. - self.b_thickness_ratio)
            top_hole = self.top_ratio * (1. - self.t_thickness_ratio)

            pyramid_maker = RandomPolygonalPyramid(
                vertices=self.vertices,
                height=self.height,
                bottom_ratio=bottom_hole,
                top_ratio=top_hole,
                bottom_thickness_ratio=1.,
                top_thickness_ratio=1.,
                segs_a=self.segs_a,
                segs_top_cap=0,
                segs_bottom_cap=0,
                invert=not self.invert
            )

            geom_node = pyramid_maker.get_geom_node()
            self.add(geom_node, vdata_values, vertex_cnt, prim_indices)
            return geom_node

        # Create the geom node.
        geom_node = self.create_geom_node(
            vertex_cnt, vdata_values, prim_indices, self.__class__.__name__.lower())
        return geom_node
