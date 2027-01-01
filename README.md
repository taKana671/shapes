![badge](https://img.shields.io/badge/python-3.13-orange.svg)
![badge](https://img.shields.io/badge/Panda3D-1.10.16-green.svg)
![badge](https://img.shields.io/badge/numpy-2.2.6-green.svg)


# 3D shapes

Provides the modules to procedurally generate 3D shape models, which can be used when programming 3D games by panda3D.
In addition to generating basic 3D shapes, you can create many variations by changing parameters.
For example, you can make them hollow inside or cut them like a pie.
Currently, the following 3D shapes can be created, but I plan to add more in the future. 
A model editor [3DModelEditor](https://github.com/taKana671/3DModelEditor) allows you to create a 3D model while seeing how the shape changes as you change the parameters.  
And this repositroy is also the submodule for

* https://github.com/taKana671/VoronoiCity
* https://github.com/taKana671/VoronoiCity2
* https://github.com/taKana671/TerracedTerrainModel
* https://github.com/taKana671/Clipped3DVoronoi
* https://github.com/taKana671/DeliveryCart
* https://github.com/taKana671/VirtualPlanets

<br>

![Image](https://github.com/user-attachments/assets/b4db70b2-81be-4556-b81d-2f1c36a9ffde)
![Image](https://github.com/user-attachments/assets/40ca644a-a478-467d-9f72-1ca3e32b4fc2)
![Image](https://github.com/user-attachments/assets/2da62053-40d0-4938-bec3-13b6ba5424bc)

# Icosphere and Cubesphere

![Image](https://github.com/user-attachments/assets/4cd3331b-5528-4f62-b479-f17457a1ef0a)

Initially, the UV calculations for the icosphere and cubesphere did not work properly, resulting in ziggzagging distortion effect. 
By recalculating the UVs using the following site as a reference, I was able to prevent that effect.

- https://observablehq.com/@mourner/uv-mapping-an-icosphere

![Image](https://github.com/user-attachments/assets/02863980-7981-4996-8ad5-f965df67021d)


# Requirements
* Panda3D 1.10.16
* numpy 2.2.6

# Environment
* Python 3.13
* Windows11
* Ubuntu 24.04.3


# Usage of modules

* There are classes, including Cylinder, Sphere, Box, Torus, Cone, Plane, Capsule, Icosphere, Cubesphere and so on, but they almost all have the same usage.
* Instantiate and call create method.
* When instantiating, change parameters as necessary.
* Returnd model is a NodePath of Panda3D.
```
from shapes import Box

box_maker = Box()
model = box_maker.create() 
```

# Class Diagram

The diagrams below illustrate the inheritance hierarchies and composition relationships across the geometry classes, organized by shape category:
- Solid arrows (<|--): Inheritance from base classes or mixins.
- Dashed arrows (..>): Composition / instantiation of helper part classes (create and use).
- Stereotypes: \<\<abstract\>\> indicates an abstract base class, \<\<abstract mixin\>\> indicates a mixin with abstract methods, and \<\<mixin\>\> indicates a reusable behavior mixin.

## Cylinder

```mermaid
classDiagram
  class _AbstractGeometry_{
    <<abstract>>
    +*create*()
    +*get_geom_node*()
  }

  class ProceduralGeometry{
    <<abstract mixin>>
    +create()
    +create_format()
    +get_stride()
    +create_geom_node()
    +tranform_vertices()
    +add()
    +merge_geom()
  }

  namespace cylinder{
    class CylinderSliceCapGeometry{
      <<mixin>>
      +create_slice_cap_quads()
    }
    
    class CylinderGeometry{
      <<mixin>>
      +create_bottom_cap_triangles()
      +create_bottom_cap_quads()
      +create_mantle_quads()
      +create_top_cap_triangles()
      +create_top_cap_quads()
      +create_cylinder()
    }

    class BasicCylinder{
      <<mixin>>
      +define_variables()
      +create_cap_triangles()
      +create_cap_quad_vertices()
      +create_mantle_quad_vertices()    
      +create_slice_cap_quad_vertices()
    }
    

    class Cylinder{
      +\_\_init\_\_()
      +get_geom_node()
    }
  }

  namespace cylindrical-components{
    class HorizontalRoundedEdge{
      +\_\_init\_\_()
      +define_variables()
      +get_cap_normal()
      +create_cap_triangles()
      +create_cap_quad_vertices()
      +create_mantle_quad_vertices()
      +get_slice_cap_angle()
      +create_slice_cap_quad_vertices()
    }

    class VerticalRoundedEdge{
      +\_\_init\_\_()
      +define_variables()
      +create_cap_triangles()
      +create_cap_quad_vertices()
      +create_mantle_quad_vertices()
    }
  }

  _AbstractGeometry_ <|-- ProceduralGeometry 

  CylinderSliceCapGeometry <|-- BasicCylinder
  CylinderGeometry <|-- BasicCylinder
  CylinderGeometry <|-- VerticalRoundedEdge
  ProceduralGeometry <|-- Cylinder
  BasicCylinder <|-- Cylinder
  BasicCylinder <|-- HorizontalRoundedEdge
  BasicCylinder <|-- Capsule


  BasicRoundedBox ..> VerticalRoundedEdge : create and use
  BasicRoundedBox ..> HorizontalRoundedEdge : create and use
  CylinderGeometry <|-- RandomPolygonalPrism
```

## Sphere

```mermaid
classDiagram
  class ProceduralGeometry{
    <<abstract mixin>>
  }

  namespace sphere{

    class SphereCapGeometry{
      <<mixin>>
      +create_bottom_cap_triangles()
      +create_bottom_cap_quads()
      +create_top_cap_triangles()
      +create_top_cap_quads()
    }
    class SphereGeometry{
      <<mixin>>
      +create_cap_pole()
      +create_bottom_edge_quads()
      +create_bottom_pole_triangles()
      +create_top_edge_quads()
      +create_top_pole_triangles()
    }

    class BasicSphere{
      <<mixin>>
      +define_bottom_cap()
      +define_top_cap()
      +define_variables()
    }

    class Sphere{
      +\_\_init\_\_()
      +define_variables()
      +get_cap_triangle_vertices()
      +get_cap_quad_vertices()
      +get_cap_edge_vertices()
      +create_cap_edge_vertices()
      +create_bottom()
      +create_top()
      +create_mantle_quads()
      +get_thickness_cap_vertices()
      +get_cap_vertices()
      +create_slice_cap()
      +get_geom_node()  
    }
  }

  namespace spherical-component{  
    class BasicHemisphere{
      <<mixin>>
      +define_variables()
      +create_bottom()
      +create_top()
    }

    class CapsuleHemisphere{
      +\_\_init\_\_()
      +get_cap_edge_vertices()
      +create_cap_edge_vertices()
      +create_mantle_quads()
      +get_hollow_cap_inner_vertices()
      +get_closed_cap_inner_vertices()
      +create_slice_cap()
    }


    class QuarteredHemisphereCorner{
      +\_\_init\_\_()
      +define_variables()
      +create_quartered_hemisphere()
      +get_cap_edge_vertices()
      +create_cap_edge_vertices()
      +create_mantle_quads()
    }
  }

  namespace users{
    class Capsule
    class BasicRoundedBox
  }

  SphereCapGeometry <|--  BasicSphere
  SphereGeometry <|--  BasicSphere
  ProceduralGeometry <|-- Sphere
  BasicSphere <|-- Sphere
  BasicSphere <|-- Ellipsoid

  SphereGeometry <|-- BasicHemisphere
  BasicHemisphere <|-- CapsuleHemisphere
  BasicHemisphere <|-- QuarteredHemisphereCorner

  BasicRoundedBox ..> QuarteredHemisphereCorner : create and use
  Capsule ..> CapsuleHemisphere : create and use


```

## Box

```mermaid
classDiagram
  class ProceduralGeometry{
    <<abstract mixin>>
  }

  namespace box {
    class BasicBox{
      <<mixin>>
      +define_vertex_order()
      +create_side()
      +create_thick_side()
      +get_plane_details()
      +define_inner_details()
      +get_outer_detail()
      +define_variables()
      +calc_inner_box_center()
    }

    class Box{
      +\_\_init\_\_()
      +create_sides()
      +define_variables()
      +get_geom_node()
    }
  }


  namespace roundedbox {
    class BasicRoundedBox{
     <<mixin>>
      +create_sides()
      +create_vertical_edge_cylinder()
      +create_horizontal_edge_cylinder()
      +create_corner_sphere()
    }

    class RoundedCornerBox {
      +\_\_init\_\_()
      +create_side_rect()
      +create_rounded_corners()
      +create_rect_corners()
      +create_rect_sides()
      +create_corners()
      +define_variables()
      +get_geom_node()
    }

    class RoundedEdgeBox {
      +\_\_init\_\_()
      +create_rect()
      +create_rounded_corner()
      +create_horizontal_rounded_edge()
      +create_vertical_rounded_edge()
      +create_rect_side()
      +create_rect_edges()
      +create_bottom()
      +create_middle()
      +create_top()
      +define_variables()
      +get_geom_node()
    }

    class CapsulePrism {
      +\_\_init\_\_()
      +create_rounded_corners()
      +create_corners()
      +define_variables()
      +get_geom_node()
    }
  }

  BasicBox <|-- BasicRoundedBox
  BasicRoundedBox ..> VerticalRoundedEdge : create and use
  BasicRoundedBox ..> HorizontalRoundedEdge : create and use
  BasicRoundedBox ..> QuarteredHemisphereCorner : create and use

  ProceduralGeometry <|-- RoundedCornerBox
  BasicRoundedBox <|-- RoundedCornerBox
  RoundedCornerBox ..> Box : create and use

  ProceduralGeometry <|-- RoundedEdgeBox
  BasicRoundedBox <|-- RoundedEdgeBox
  RoundedEdgeBox ..> Box : create and use

  ProceduralGeometry <|-- CapsulePrism
  BasicRoundedBox <|-- CapsulePrism

  ProceduralGeometry <|-- Box
  BasicBox <|-- Box

```

## Cone

```mermaid
classDiagram
  class ProceduralGeometry{
    <<abstract mixin>>
  }
  
  namespace cone {
    class PyramidGeometry {
      <<mixin>>
      +create_bottom_cap_triangles()
      +create_bottom_cap_quads()
      +create_mantle_quads()
      +create_top_cap_triangles()
      +create_top_cap_quads()
      +create_pyramid()

    }

    class PyramidSliceCapGeometry {
      <<mixin>>
      +create_slice_cap_quads()
      +create_slice_cap_quad_vertices()
    }

    class Cone {
      +\_\_init\_\_()
      +define_variables()
      +create_cap_triangles()
      +create_cap_quad_vertices()
      +create_mantle_quad_vertices()
      +get_geom_node()
    }
  }

  ProceduralGeometry <|-- Cone
  PyramidGeometry <|-- Cone 
  PyramidSliceCapGeometry <|-- Cone

  PyramidGeometry <|-- RandomPolygonalPyramid
  
```

## Polyhedron

```mermaid
classDiagram

  class ProceduralGeometry {
    <<abstract mixin>>
  }

  class CylinderGeometry {
    <<mixin>>
  }

  class PyramidGeometry {
    <<mixin>>
  }
 
  namespace polyhedron{
    class TriangleGenerator {
      <<mixin>>
      +calc_midpoints()
      +subdivide()
    }
    
    class _Polyhedron_ {
      <<abstract>>
      +\_\_init\_\_()
      +*generate_triangles*()
      +*create_polyhedron*()
      +generate_divided_tri()
      +create_polyhedron_geom_node()
    }
  }  

  namespace spherical-polyhedron {

    class SphericalVertexData {
      <<mixin>>
      +calc_uv()
      +fix_uv()
    }

    class SphericalPolyhedron {
      <<abstract mixin>>
      +get_uv_coords()
      +create_polyhedron()
    }

    class Icosphere {
      +\_\_init\_\_()
      +generate_triangles()
      +get_geom_node()
    }

    class Cubesphere {
      +\_\_init\_\_()
      +generate_triangles()
      +get_geom_node()
    }
  }

  namespace convex-polyhedron{

    class PolyhedralVertexData {
      <<mixin>>
      +calc_normal_newell()
      +calc_average_normal()
      +cross()
      +calc_triangle_area()
      +calc_outward_normal()
      +project_to_uv()
    }

    class ConvexPolyhedron {
      <<abstract mixin>>
      +create_polyhedron()
    }

    class RandomConvexPolyhedron {
      +\_\_init\_\_()
      +generate_triangles()
      +get_geom_node()
    }

    class Dodecahedron {
      +\_\_init\_\_()
      +generate_triangles()
      +get_geom_node()
    }

    class PrismatoidVertexData {
      <<mixin>>
      +calc_perimeter()
      +calc_center_and_radius()
    }

    class RandomPolygonalPrism {
      +\_\_init\_\_()
      +define_variables()
      +create_cap_triangles()
      +create_cap_quad_vertices()
      +create_mantle_quad_vertices()
      +get_geom_node()
    }

    class RandomPolygonalPyramid {
      +\_\_init\_\_()
      +define_variables()
      +create_cap_triangles()
      +create_cap_quad_vertices()
      +create_mantle_quad_vertices()
      +get_geom_node()
    }    
  }

  namespace composite-solid {

    class ShatteredSphere {
      +\_\_init\_\_()
      +define_variables()
      +is_inside()
      +calc_convex_uv()
      +get_uv_coords()
      +normalize()
      +create_polyhedron()
      +generate_triangles()
      +get_geom_node()
    }
  }

  TriangleGenerator <|-- _Polyhedron_
  ProceduralGeometry <|-- _Polyhedron_

  _Polyhedron_ <|-- ShatteredSphere
  SphericalVertexData <|-- ShatteredSphere
  PolyhedralVertexData <|-- ShatteredSphere

  _Polyhedron_ <|-- SphericalPolyhedron
  SphericalVertexData <|-- SphericalPolyhedron
  SphericalPolyhedron <|-- Cubesphere
  SphericalPolyhedron <|-- Icosphere

  _Polyhedron_ <|-- ConvexPolyhedron
  PolyhedralVertexData <|-- ConvexPolyhedron
  ConvexPolyhedron <|-- RandomConvexPolyhedron
  ConvexPolyhedron <|-- Dodecahedron

  ProceduralGeometry <|-- RandomPolygonalPrism
  PrismatoidVertexData <|-- RandomPolygonalPrism
  CylinderGeometry <|-- RandomPolygonalPrism
  
  ProceduralGeometry <|-- RandomPolygonalPyramid
  PrismatoidVertexData <|-- RandomPolygonalPyramid
  PyramidGeometry <|-- RandomPolygonalPyramid

```

## Plane

```mermaid
classDiagram
  class ProceduralGeometry{
    <<abstract mixin>>
  }
  
  namespace plane {
    class Plane {
      +\_\_init\_\_()
      +get_geom_node()
    }

    class PlaneForTextureAtlas {
      +\_\_init\_\_()
      +get_geom_node()
    }
  }

  ProceduralGeometry <|-- Plane
  ProceduralGeometry <|-- PlaneForTextureAtlas
  
```

## Other Shapes

```mermaid
classDiagram
  class ProceduralGeometry{
    <<abstract mixin>>
  }

  class BasicCylinder {
    <<mixin>>
  }

  class BasicSphere {
    <<mixin>>
  }
  
  namespace shapes {
    class Torus {
      +\_\_init\_\_()
      +create_mantle()
      +create_ring_cap()
      +create_section_cap()
      +get_geom_node()
    }

    class RightTriangularPrism {
      +\_\_init\_\_()
      +create_cap_triangles()
      +create_cap_quad_vertices()
      +create_bottom_cap_triangles()
      +create_bottom_cap_quads()
      +create_mantle_quads()
      +create_top_cap_triangles()
      +create_top_cap_quads()
      +create_slice_cap_quads()
      +calc_radius()
      +define_variables()
      +get_geom_node()
    }

    class EllipticalPrism {
      +\_\_init\_\_()
      +create_cap_triangles()
      +create_cap_quad_vertices()
      +create_bottom_cap_triangles()
      +create_bottom_cap_quads()
      +create_mantle_quads()
      +create_top_cap_triangles()
      +create_top_cap_quads()
      +create_slice_cap_quads()
      +define_variables()
      +get_geom_node()
    }

    class Ellipsoid {
      +\_\_init\_\_()
      +get_cap_axis()
      +create_cap_edge_vertices()
      +get_cap_quad_vertices()
      +get_cap_triangle_vertices()
      +get_cap_edge_vertices()
      +create_bottom()
      +create_top()
      +create_mantle_quads()
      +create_slice_cap()
      +get_thickness_cap_vertices()
      +get_cap_vertices()
      +define_inner_details()
      +define_variables()
      +get_geom_node()
    }

    class Capsule{
      +\_\_init\_\_()
      +create_hemisphere()
      +create_bottom()
      +create_mantle()
      +create_top()
      +get_geom_node()
    }
  }
  
  BasicCylinder <|-- Capsule
  ProceduralGeometry <|-- Capsule
  Capsule ..> CapsuleHemisphere : create and use

  ProceduralGeometry <|-- Ellipsoid
  BasicSphere <|-- Ellipsoid

  ProceduralGeometry <|-- EllipticalPrism
  ProceduralGeometry <|-- Torus
  ProceduralGeometry <|-- RightTriangularPrism
  
```

## Particles

```mermaid
classDiagram
  class _AbstractGeometry_{
    <<abstract>>
    +*create*()
    +*get_geom_node*()
  }

  class ProceduralPoints{
    <<abstract mixin>>
    +create()
    +create_geom_node()
  }
  
  namespace particles {
    class Particles {
      +\_\_init\_\_()
      get_geom_node()
    }
  }

  _AbstractGeometry_  <|-- ProceduralPoints 
  ProceduralPoints <|-- Particles   
```

# Module Structure

The table below outlines the package layout and the roles of the classes within each module, ranging from abstract base classes and mixins to concrete geometry implementations.


| Dir | File Name | Included Classes | Notes |
| :--- | :--- | :--- | :--- |
| `cylinder` | `cylinder.py` | `CylinderGeometry`, `CylinderSliceCapGeometry`, `BasicCylinder`, `Cylinder` | Mixins and concrete class. |
| `cylinder.cylindrical_components` | `quartered_cylindrical_edges.py` | `VerticalRoundedEdge`, `HorizontalRoundedEdge` | Concrete part classes. |
| `polyhedron` | `polyhedron.py` | `TriangleGenerator`, `Polyhedron` | Mixin and abstract base class. | 
| `polyhedron.composite_solid` | `shattered_sphere.py` | `ShatteredSphere` | Concrete class. |
| `polyhedron.convex_polyhedron` | `convex_polyhedron.py` | `PolyhedralVertexData`, `ConvexPolyhedron`, `PrismatoidVertexData` | Mixins and abstract mixin. |
| `polyhedron.convex_polyhedron` | `dodecahedron.py` | `Dodecahedron` | Concrete class. |
| `polyhedron.convex_polyhedron` | `random_convex_polyhedron.py` | `RandomConvexPolyhedron` | Concrete class. |
| `polyhedron.convex_polyhedron` | `random_polygonal_prism.py` | `RandomPolygonalPrism` | Concrete class. |
| `polyhedron.convex_polyhedron` | `random_polygonal_pyramid.py` | `RandomPolygonalPyramid` | Concrete class. |
| `polyhedron.spherical_polyhedron` | `cubesphere.py` | `Cubesphere` | Concrete class. |
| `polyhedron.spherical_polyhedron` | `icosphere.py` | `Icosphere` | Concrete class. |
| `polyhedron.spherical_polyhedron` | `spherical_polyhedron.py` | `SphericalVertexData`, `SphericalPolyhedron` | Mixin and abstract mixin. |
| `rounded_box` | `capsule_prism.py` | `CapsulePrism` | Concrete class. |
| `rounded_box` | `rounded_box.py` | `Sides`, `BasicRoundedBox` | Enum class and mixin. |
| `rounded_box` | `rounded_corner_box.py` | `RoundedCornerBox` | Concrete class. |
| `rounded_box` | `rounded_edge_box.py` | `RoundedEdgeBox`, `MatchSide` | Concrete class and its helper class. |
| `sphere` | `sphere.py` | `SphereGeometry`, `SphereCapGeometry`, `BasicSphere`, `Sphere` | Mixins and concrete class. |
| `sphere.spherical_components` | `capsule_hemisphere.py` | `CapsuleHemisphere` | Concrete part class. |
| `sphere.spherical_components` | `hemisphere.py` | `BasicHemisphere` | Mixin class. |
| `sphere.spherical_components` | `quartered_hemisphere_corner.py` | `QuarteredHemisphereCorner` | Concrete part class. |
| `.` | `box.py` | `BasicBox`, `Box` | Mixin and concrete class. |
| `.` | `capsule.py` | `Capsule` | Concrete class. |
| `.` | `cone.py` | `PyramidGeometry`, `PyramidSliceCapGeometry`, `Cone` | Mixins and concrete class. | 
| `.` | `create_geometry.py` | `AbstractGeometry`, `ProceduralGeometry`, `ProceduralPoints` | Abstract base class and abstract mixins. |
| `.` | `ellipsoid.py` | `Ellipsoid` | Concrete class. |
| `.` | `elliptical_prism.py` | `EllipticalPrism` | Concrete class. |
| `.` | `particles.py` | `Particles` | Concrete class. |
| `.` | `plane.py` | `Plane`, `PlaneForTextureAtlas` | Concrete classes. |
| `.` | `right_triangular_prism.py` | `RightTriangularPrism` | Concrete class. |
| `.` | `torus.py` | `Torus` | Concrete class. |