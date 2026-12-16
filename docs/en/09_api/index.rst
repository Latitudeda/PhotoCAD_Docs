API
===

This chapter mainly documents the APIs provided by FNPCELL.

Elements
--------

The ``fp.el`` API mainly provides functions for drawing common layout graphics
and performing Boolean operations.

The element constructors listed here accept ``properties`` as an optional
iterable of ``fp.Property`` objects. See the :doc:`Rect example <elem_rect>`
for element metadata.

.. toctree::
   :maxdepth: 1

   elem_arc
   elem_rect
   elem_circle
   elem_curve
   elem_curve_paint
   elem_polygon
   elem_ring
   elem_regular_polygon
   elem_line
   elem_label
   elem_polyline
   elem_elliptical_ring
   elem_elliptical_arc
   elem_text

Geometry
--------

The ``fp.g`` API provides geometric curves, shapes, and regions that can be
used to construct layout elements.

.. toctree::
   :maxdepth: 1

   geometry/arc
   geometry/bezier
   geometry/circle
   geometry/collapsed_curve
   geometry/cosine_bend
   geometry/circular_bend
   geometry/circular_bend_factory
   geometry/elliptical_arc
   geometry/elliptical_ring
   geometry/euler_bend
   geometry/fake_curve
   geometry/function_curve
   geometry/line
   geometry/path
   geometry/polyline
   geometry/rect
   geometry/region
   geometry/regular_polygon
   geometry/ring
   geometry/polygon
