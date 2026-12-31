Path
====

``fp.g.Path`` builds a path from straight segments and existing curves.
GPDK's ``SBendCircular`` uses it to join two arcs into an S-bend.
Metal-routing fitting functions use ``Path.smooth`` for circular bends and
``Path.stubbed`` for chamfered corners.
The class definition is in ``fnpcell`` > ``geometry`` > ``path.pyi``.

Parameters
----------

These fields describe a path's structure and placement. The examples below
build them through ``move()``, ``appended()``, ``smooth()``, and ``stubbed()``.

.. list-table::
   :header-rows: 1
   :widths: 20 20 25 35

   * - Parameter
     - Type
     - Example
     - Description
   * - ``breakpoints``
     - Tuple of ``Point2D``
     - ``((0, 0), (10, 0))``
     - Ordered segment endpoints in local path coordinates.
   * - ``curves``
     - Tuple of ``(ICurve, bool)`` pairs
     - ``((curve, False),)``
     - Curve segments paired with a traversal flag. ``True`` traverses
       the curve in reverse.
   * - ``transform``
     - ``Affine2D``
     - ``fp.rotate(degrees=90)``
     - Transform applied to the path coordinates. Defaults to the identity
       transform.
   * - ``on_grid``
     - ``bool``
     - ``True``
     - Snaps transformed samples to the export grid. Defaults to ``False``.

Methods
-------

The construction methods return a new ``Path``. Chain the calls or assign
their results, as in ``path = path.appended(curve)``.

.. list-table::
   :header-rows: 1
   :widths: 20 35 45

   * - Method
     - Parameters
     - Description
   * - ``Path.move()``
     - ``to=(0, 0)``, ``on_grid=False``
     - Starts a path at ``to``.
   * - ``path.line()``
     - ``to``, ``step=None``
     - Adds a straight segment ending at ``to``. A positive ``step``
       adds evenly spaced samples.
   * - ``path.ray()``
     - ``orientation``, ``length``, ``step=None``
     - Adds a straight segment from the current endpoint. ``orientation``
       is the direction in radians, and ``length`` is in layout units.
   * - ``path.close()``
     - ``step=None``
     - Adds a straight segment back to the first point.
   * - ``path.appended()``
     - ``curve``, ``end_at=None``, ``reverse=False``
     - Adds an existing curve. ``reverse`` controls its traversal direction.
       ``end_at`` explicitly sets the final endpoint.
   * - ``Path.smooth()``
     - ``waypoints``, ``bend_factory``, ``close=False``
     - Fits bends at the waypoint corners using a bend-curve factory.
       ``close`` includes the corner between the last and first sides.
   * - ``Path.stubbed()``
     - ``waypoints``, ``stub_width``, ``stub_right_angle=False``
     - Chamfers acute interior corners. ``stub_width`` sets the chamfer
       segment length. Set ``stub_right_angle=True`` to also chamfer
       right-angle corners.
   * - ``path.quadratic_bezier()``
     - ``to``, ``control=None``
     - Adds a quadratic Bézier segment with an optional control point.
   * - ``path.cubic_bezier()``
     - ``to``, ``control2``, ``control1=None``
     - Adds a cubic Bézier segment. The endpoint and second control point
       are required.
   * - ``path.elliptical_arc()``
     - ``to``, ``radius``, ``rotation=0``, ``large_arc=False``,
       ``clockwise=False``
     - Declared helper for appending an elliptical arc. The implementation
       raises ``TypeError`` for the internal ``initial_angle`` argument.
       The first example appends a separately constructed
       ``fp.g.EllipticalArc``.

``appended()`` uses the curve's existing coordinates. If its starting point
differs from the path's endpoint, a straight connector is added. Use
``end_at`` to correct the endpoint of an already positioned curve, as in
GPDK's S-bend construction.

For ``Path.smooth(..., close=True)``, call ``.close()`` on the result to include
the final straight segment and make the sampled endpoints coincide.

Basic Usage
-----------

The first example follows GPDK's ``SBendCircular``, joining an arc and its
mirrored copy with ``appended()``. The second follows the metal-routing
fitting function in ``example_linked_elec_layers.py`` and uses a circular
bend factory with ``smooth()``. The last shifts the same waypoints down by
27 layout units and calls ``stubbed()`` with ``stub_right_angle=True`` to
chamfer both 90° corners.

The first figure marks the coordinates from ``curve_points``. Dotted lines
show the input waypoints for the fitted paths. In the second figure,
``PathExamples`` uses the S-bend for a waveguide and ``metal_width``
to set the width of both metal traces.
Save the example as a Python script and run it to export a GDS file in the
``local`` folder next to the script.

.. code-block:: python

   import math

   import fnpcell.all as fp
   import matplotlib.pyplot as plt
   from gpdk.technology import get_technology

   TECH = get_technology()

   # Join two arcs using the construction from GPDK's SBendCircular
   distance, height = 20, 10
   cx, cy = distance / 2, height / 2
   radius = (cx**2 + cy**2) / height
   theta = math.acos((radius - cy) / radius)
   arc = fp.g.EllipticalArc(
       radius=radius,
       initial_degrees=-90,
       final_radians=-math.pi / 2 + theta,
       origin=(-cx, radius - cy),
   )
   s_bend = fp.g.Path.move(to=(-cx, -cy))
   s_bend = s_bend.appended(arc)
   s_bend = s_bend.appended(arc.c_mirrored(), reverse=True, end_at=(cx, cy))

   # Fit circular bends to a sequence of waypoints
   smooth_points = [(25, -8), (45, -8), (45, 8), (65, 8)]
   smooth_path = fp.g.Path.smooth(
       smooth_points,
       bend_factory=fp.g.CircularBendFactory(radius=4),
   )

   # Repeat the route below the smooth path and chamfer both right angles
   stub_points = [(x, y - 27) for x, y in smooth_points]
   stub_path = fp.g.Path.stubbed(
       stub_points,
       stub_width=4,
       stub_right_angle=True,
   )

   # Plot the sampled coordinates and the original waypoints
   examples = (
       ("Appended arcs", s_bend),
       ("Circular smoothing", smooth_path),
       ("Stubbed corners", stub_path),
   )
   fig, ax = plt.subplots(num=2, figsize=(8.8, 6))
   for label, path in examples:
       points = path.curve_points
       x, y = zip(*points)
       ax.plot(x, y, "o-", markersize=2.8, linewidth=1, label=f"{label} ({len(points)} points)")
   ax.plot(*zip(*smooth_points), ":", color="0.65", linewidth=1, label="Input waypoints")
   ax.plot(*zip(*stub_points), ":", color="0.65", linewidth=1)
   ax.set(title="Path sample points", xlabel="X", ylabel="Y", aspect="equal")
   ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.15), ncol=2, fontsize=9)
   fig.tight_layout()


   class PathExamples(fp.PCell):
       s_bend: fp.ICurve = fp.CurveParam()
       smooth_path: fp.ICurve = fp.CurveParam()
       stub_path: fp.ICurve = fp.CurveParam()
       metal_width: float = fp.PositiveFloatParam(default=2)

       def build(self):
           insts, elems, ports = super().build()
           # Generate the S-bend waveguide and two metal traces
           metal_type = TECH.METAL.MT.W20.updated(line_width=self.metal_width)
           insts += TECH.WG.FWG.C.WIRE(curve=self.s_bend)
           insts += metal_type(curve=self.smooth_path)
           insts += metal_type(curve=self.stub_path)
           return insts, elems, ports


   device = PathExamples(
       name="geometry_path_examples",
       s_bend=s_bend, smooth_path=smooth_path, stub_path=stub_path,
   )
   library = fp.Library()
   library += device
   output_file = TECH.OUTPUT.local_output_file(__file__)
   with plt.ion():
       fp.export_gds(library, file=output_file)
       fp.plot(library)
   plt.show()

.. image:: ../image/geo_path_points.png
   :alt: S-bend and two matching routes with rounded corners above and chamfered corners below
   :align: center
   :width: 640px

.. image:: ../image/geo_path_basic.png
   :alt: S-bend waveguide and two metal traces following the same route with circular bends and chamfers
   :align: center
   :width: 640px
