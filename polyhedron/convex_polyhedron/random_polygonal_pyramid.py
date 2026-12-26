import array

import numpy as np
from panda3d.core import Vec3, Point3, Vec2

from ...create_geometry import ProceduralGeometry
from ...cylinder import CylinderGeometry


class RandomPolygonalPyramid(CylinderGeometry, ProceduralGeometry):
    """A class to create a prism from 3D vertex coordinates of a convex polygonal base with height 0.

        Args:
            vertices: (list): a list of numpy.ndarray of double; coordinates of the Voronoi vertices.
            thickness (float):
                radial offset of inner cylinder;
                results in a straight tube with an inner radius equal to radius minus thickness;
                must be in [0., radius] range; default is 0.0.
            height (float): length of the cylinder, greater than 0; default is 1.
            segs_a (int): subdivisions of the mantle along the axis of rotation; minimum is 1; default is 2.
            segs_top_cap (int): radial subdivisions of the top cap; minimum = 0; default is 3.
            segs_bottom_cap (int): radial subdivisions of the bottom cap; minimum = 0; default is 3.
            invert (bool): whether or not the geometry should be rendered inside-out; default is False.
    """

    def __init__(self, vertices, top_ratio=0.5, thickness=0.0, height=1, segs_a=10, segs_top_cap=3, segs_bottom_cap=3, invert=False):
        self.color = (1, 1, 1, 1)
        self.vertices = vertices
        self.segs_c = len(self.vertices)

        center, self.radius = self.calc_center_and_radius(self.vertices)
        self.center = np.append(center, 0)

        self.top_ratio = top_ratio
        self.thickness = self.radius if not thickness else max(0, min(self.radius, thickness))
        self.inner_radius = self.radius - self.thickness

        self.height = height
        self.segs_a = segs_a
        self.segs_tc = segs_top_cap
        self.segs_bc = segs_bottom_cap
        self.invert = invert

        self.shifted_vertices = [v - self.center for v in self.vertices + self.vertices[:1]]
        self.edge_length, self.edge_lengths = self.calc_perimeter()


        top_vertices = np.array(self.vertices) * self.top_ratio
        center, self.top_radius = self.calc_center_and_radius(top_vertices)
        center = np.append(center, 0)
        self.shifted_top_vertices = [v - center for v in top_vertices]
        self.shifted_top_vertices.append(self.shifted_top_vertices[0])
        self.top_thickness = self.top_radius if not thickness else max(0, min(self.top_radius, thickness))
        self.top_inner_radius = self.top_radius - self.top_thickness

    def calc_center_and_radius(self, vertices):
        """Find the center and radius of an irregular polygon
           by determining its greatest inscribed circle.
            Args:
                vertices (Numpy.ndarray):
                    Vertex Coordinates of a Polygon.
                    Numpy.ndarry or list or Numpy.ndarray.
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
            return np.mean(pts, axis=0), 0.0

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

        if abs(np.linalg.det(A3)) > 1e-9:
            sol = np.linalg.solve(A3, b[top3])
            if np.all(normals @ sol[:2] - sol[2] >= b - 1e-9) \
                    and sol[2] >= np.min(dists) - 1e-9:
                return sol[:2], float(sol[2])

        return center, float(np.min(dists))

    def create_cap_triangles(self, vdata_values, bottom=True):
        normal = Vec3(0, 0, 1) if self.invert else Vec3(0, 0, -1)
        segs_cap = self.segs_bc if bottom else self.segs_tc

        if not bottom:
            normal *= -1

        height = 0 if bottom else self.height
        direction = -1 if self.invert else 1
        # r = self.radius / segs_cap
        # r = (self.radius * self.top_ratio) / segs_cap
        vertex_cnt = 0

        radius = self.radius if bottom else self.top_radius
        r = radius / segs_cap
        shifted_vertices = self.shifted_vertices if bottom else self.shifted_top_vertices
        # cap center and triangle vertices
        # for i, shifted_vert in enumerate(self.shifted_vertices):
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
        normal = Vec3(0, 0, 1) if self.invert else Vec3(0, 0, -1)
        segs_cap = self.segs_bc if bottom else self.segs_tc

        if not bottom:
            normal *= -1

        height = 0 if bottom else self.height
        direction = -1 if self.invert else 1

        inner_radius = self.inner_radius if bottom else self.top_inner_radius

        n = 0 if inner_radius else 1
        vertex_cnt = 0


        radius = self.radius if bottom else self.top_radius
        shifted_vertices = self.shifted_vertices if bottom else self.shifted_top_vertices
        thickness = self.thickness if bottom else self.top_thickness 


        # cap quad vertices
        for i in range(n, segs_cap + 1 - n):
            r = inner_radius + thickness * (i + n) / segs_cap

            # for shifted_vert in self.shifted_vertices:
                # _r = r / self.radius
            for shifted_vert in shifted_vertices:
                _r = r / radius
                vertex = Point3(*shifted_vert[:2] * _r, height)
                u = 0.5 + vertex.x / r * 0.5 * _r
                _direction = -direction if bottom else direction
                v = 0.5 + vertex.y / r * 0.5 * _direction * _r

                vdata_values.extend([*vertex, *self.color, *normal, *(u, v)])
                vertex_cnt += 1

        return vertex_cnt

    def create_mantle_quad_vertices(self, vdata_values):
        direction = -1 if self.invert else 1
        vertex_cnt = 0

        top_radius = 0
        delta_radius = top_radius - self.radius

        # mantle quad vertices
        for i in range(self.segs_a + 1):
            delta = 1 - i / self.segs_a
            
            z = self.height * i / self.segs_a
            v = i / self.segs_a
            total_edge_length = 0

            for j, shifted_vert in enumerate(self.shifted_vertices):
                vertex = Point3(*shifted_vert[:2] * delta, z)
                # normal = Vec3(vertex.x, vertex.y, 0.0).normalized() * direction
                _radius = self.radius + delta_radius * i / (self.segs_a + 1)
                normal = Vec3(vertex.x, vertex.y, -_radius * delta_radius / self.height).normalized()

                normal *= direction

                if j > 0:
                    total_edge_length += self.edge_lengths[j - 1] * delta

                # u = total_edge_length / self.edge_length  # * delta
                u = j / len(self.shifted_vertices)                
                uv = Vec2(u, v)
                vdata_values.extend([*vertex, *self.color, *normal, *uv])
                vertex_cnt += 1

        return vertex_cnt

    def calc_perimeter(self):
        edges = np.diff(self.vertices, axis=0, append=[self.vertices[0]])
        edge_lengths = np.sqrt(np.sum(edges ** 2, axis=1))
        edge_length = np.sum(edge_lengths)
        return edge_length, edge_lengths

    def create_cylinder(self, vertex_cnt, vdata_values, prim_indices):
        if self.segs_bc:
            sub_total = vertex_cnt
            vertex_cnt += self.create_bottom_cap_triangles(sub_total, vdata_values, prim_indices)
            vertex_cnt += self.create_bottom_cap_quads(sub_total, vdata_values, prim_indices)

        vertex_cnt += self.create_mantle_quads(vertex_cnt, vdata_values, prim_indices)

        if self.top_ratio and self.segs_tc:
            sub_total = vertex_cnt
            vertex_cnt += self.create_top_cap_triangles(sub_total, vdata_values, prim_indices)
            vertex_cnt += self.create_top_cap_quads(sub_total, vdata_values, prim_indices)

        return vertex_cnt

    def get_geom_node(self):
        # Create an outer cylinder.
        vdata_values = array.array('f', [])
        prim_indices = array.array('I', [])
        vertex_cnt = 0
        vertex_cnt = self.create_cylinder(vertex_cnt, vdata_values, prim_indices)

        # if self.inner_radius:
        #     cylinder_maker = RandomPolygonalPrism(
        #         vertices=[v * (self.inner_radius / self.radius) for v in self.vertices],
        #         thickness=0.0,
        #         height=self.height,
        #         segs_a=self.segs_a,
        #         segs_top_cap=0,
        #         segs_bottom_cap=0,
        #         invert=not self.invert
        #     )

        #     geom_node = cylinder_maker.get_geom_node()
        #     self.add(geom_node, vdata_values, vertex_cnt, prim_indices)
        #     return geom_node

        # Create the geom node.
        geom_node = self.create_geom_node(
            vertex_cnt, vdata_values, prim_indices, self.__class__.__name__.lower())
        return geom_node



