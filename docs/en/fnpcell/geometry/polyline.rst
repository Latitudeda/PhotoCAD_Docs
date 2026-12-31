Polyline
========

``fp.g.Polyline`` creates a piecewise straight curve from an ordered sequence
of points. GPDK uses it for metal routes, smooths it for optical waveguide
connections, and samples it to place repeated layout elements.
The class definition is in ``fnpcell`` > ``geometry`` > ``polyline.pyi``.

Parameters
----------

.. list-table::
   :header-rows: 1
   :widths: 20 20 25 35

   * - Parameter
     - Type
     - Example
     - Description
   * - ``raw_points``
     - Sequence of coordinate pairs
     - ``points``
     - At least two local points, connected in the supplied order.
   * - ``raw_end_orientations``
     - Pair of angles or ``None``
     - ``None``
     - Outward start and end directions in radians. Defaults to ``None``,
       which infers them from the first and last segments.
   * - ``origin``
     - Coordinate pair or ``None``
     - ``(50, 0)``
     - Additional translation after ``transform``. Defaults to ``(0, 0)``.
   * - ``transform``
     - ``Affine2D``
     - ``fp.rotate(degrees=90)``
     - Transform applied to the local points before the translation from
       ``origin``. Defaults to the identity transform.
   * - ``on_grid``
     - ``bool``
     - ``True``
     - Snaps the local input points to the export grid before transformation.
       Defaults to ``False``.

Supplying ``raw_end_orientations`` inserts tangent helper points at both
ends, which can change the point sequence and its length. When grid
snapping is enabled, these helper points are added after snapping.
The transform and origin translation are then applied to the points.

``curve_points`` gives the resulting coordinates, and ``curve_length`` gives
the total length. ``smooth(bend_factory=...)`` returns a new, smoothed
``Polyline``. ``sample_at(distance)`` returns a position and direction at an
arc-length distance from the start. GPDK's ``SamplerPeriodic`` uses this
method repeatedly to sample a curve at regular distances.

``split_at(distance)`` splits at a positive distance strictly inside the
curve. The call ``split_at(-5)`` raises ``IndexError``.

Basic Usage
-----------

The first example passes an ordered point sequence to a metal-line type.
The second follows ``example_linked_manual.py``, using an Euler bend factory
with ``smooth()`` before creating a waveguide. The last follows
``example_sampler_periodic.py``, using ``SamplerPeriodic`` to place square
markers every 3 layout units while reserving 5 units at each end.

The first figure shows the input vertices, the smoothed curve points, and
the periodic sample positions. The second previews the metal route at the
upper left, the optical waveguide at the upper right, and the sampled metal
route below. ``PolylineExamples`` uses ``with_patches()`` to place an M1
square at each sample position on the lower trace.
Save the example as a Python script and run it to export a GDS file in the
``local`` folder next to the script.

.. code-block:: python

   from typing import Sequence

   import fnpcell.all as fp
   import matplotlib.pyplot as plt
   from gpdk.geometry.sampler_periodic import SamplerPeriodic
   from gpdk.technology import get_technology

   TECH = get_technology()

   # Use a point sequence as the centerline of a metal trace
   points = [(0, 0), (30, 0), (30, 20), (15, 30)]
   polyline = fp.g.Polyline(raw_points=points)


   # Supply Euler bends as in GPDK's manual waveguide connection
   def bend_factory(central_angle):
       bend = fp.g.EulerBend(radius_min=5, radians=central_angle)
       return bend, bend.radius_eff


   smooth_path = polyline.smooth(bend_factory=bend_factory).translated(50, 0)

   # Sample a translated copy at regular distances along the curve
   sampling_path = polyline.translated(0, -50)
   sampler = SamplerPeriodic(period=3, reserved_ends=(5, 5))
   samples = sampler(sampling_path)

   # Plot the vertices, smoothed points, and periodic sample positions
   fig, ax = plt.subplots(num=2, figsize=(8.8, 7.4))
   for label, curve in (("Point sequence", polyline), ("Euler smoothing", smooth_path)):
       vertices = curve.curve_points
       x, y = zip(*vertices)
       ax.plot(x, y, "o-", markersize=2.8, linewidth=1, label=f"{label} ({len(vertices)} points)")
   route_x, route_y = zip(*sampling_path.curve_points)
   ax.plot(route_x, route_y, "--", color="0.65", linewidth=1, label="Sampling path")
   sample_x, sample_y = zip(*(sample.position for sample in samples))
   ax.plot(sample_x, sample_y, "s", markersize=3.5, label=f"Periodic samples ({len(samples)})")
   ax.set(title="Polyline sample points", xlabel="X", ylabel="Y", aspect="equal")
   ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.12), ncol=2, fontsize=9)
   fig.tight_layout()


   class PolylineExamples(fp.PCell):
       polyline: fp.ICurve = fp.CurveParam()
       smooth_path: fp.ICurve = fp.CurveParam()
       sampling_path: fp.ICurve = fp.CurveParam()
       marker_positions: Sequence[fp.Point2D] = fp.PointsParam()

       def build(self):
           insts, elems, ports = super().build()
           # Generate the two metal traces and the smoothed optical waveguide
           metal_type = TECH.METAL.MT.W20.updated(line_width=2)
           markers = [
               fp.el.Rect(width=2, height=2, center=point, layer=TECH.LAYER.M1_DRW)
               for point in self.marker_positions
           ]
           sampled_metal = metal_type(curve=self.sampling_path).with_patches(markers)
           insts += metal_type(curve=self.polyline)
           insts += TECH.WG.FWG.C.WIRE(curve=self.smooth_path)
           insts += sampled_metal
           return insts, elems, ports


   device = PolylineExamples(
       name="geometry_polyline_examples",
       polyline=polyline,
       smooth_path=smooth_path,
       sampling_path=sampling_path,
       marker_positions=[tuple(sample.position) for sample in samples],
   )
   library = fp.Library()
   library += device
   output_file = TECH.OUTPUT.local_output_file(__file__)
   with plt.ion():
       fp.export_gds(library, file=output_file)
       fp.plot(library)
   plt.show()

.. image:: ../image/geo_polyline_points.png
   :alt: Polyline vertices, Euler-smoothed curve points, and periodic samples along the curve
   :align: center
   :width: 640px

.. image:: ../image/geo_polyline_basic.png
   :alt: A metal route, an Euler-smoothed optical waveguide, and a metal route with periodic square markers
   :align: center
   :width: 640px
