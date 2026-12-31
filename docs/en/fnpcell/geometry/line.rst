Line
====

``fp.g.Line`` creates a straight centerline along the local positive X axis.
GPDK's ``Straight`` passes this centerline to a waveguide type.
``TaperParabolic`` also sets ``step`` to sample the width variation along
the taper. The class definition is in ``fnpcell`` > ``geometry`` > ``line.pyi``.

Parameters
----------

.. list-table::
   :header-rows: 1
   :widths: 20 20 25 35

   * - Parameter
     - Type
     - Example
     - Description
   * - ``length``
     - ``float``
     - ``20``
     - Nonnegative length in layout units.
   * - ``step``
     - ``float`` or ``None``
     - ``3``
     - Positive requested sampling spacing in layout units. Points are
       distributed evenly, so the actual spacing can be smaller.
       Defaults to ``None``, which returns the two endpoints.
   * - ``anchor``
     - ``fp.Anchor``
     - ``fp.Anchor.CENTER``
     - Selects the start, center, or end as the local origin.
       Defaults to ``fp.Anchor.START``.
   * - ``origin``
     - Coordinate pair or ``None``
     - ``(0, -10)``
     - Translation added after ``transform``. Defaults to ``(0, 0)``.
   * - ``transform``
     - ``Affine2D``
     - ``fp.rotate(degrees=90)``
     - Transform applied to local line coordinates before the translation
       from ``origin``. Defaults to the identity transform.
   * - ``on_grid``
     - ``bool``
     - ``True``
     - Snaps transformed samples to the export grid. Defaults to ``False``.

For a length of 20, ``START`` gives local endpoints at 0 and 20, ``CENTER``
at -10 and 10, and ``END`` at -20 and 0. With ``length=10`` and ``step=3``,
the sampled X coordinates are 0, 2.5, 5, 7.5, and 10.

``fp.g.Line.between(start, end)`` creates a line between two points.
The same function is available as ``fp.g.LineBetween``.

Basic Usage
-----------

The first group creates a line using ``length``. The second uses ``anchor``
and ``origin`` to place the center and end of two more lines. The third adds
samples with ``step``. The last uses a sampled line for a parabolic taper,
following GPDK's ``TaperParabolic``. Smaller sampling intervals provide more
positions at which the waveguide width can vary. The taper uses a wider
waveguide type at its start to make the width variation visible.

The first figure marks the coordinates from ``curve_points``. The black
rings show the three anchor positions. In the second figure, ``LineExamples``
uses ``lines`` for the four straight waveguides and ``taper_curve`` for the
parabolic taper. Save the example as a Python script
and run it to export a GDS file in the ``local`` folder next to the script.

.. code-block:: python

   from typing import Sequence

   import fnpcell.all as fp
   import matplotlib.pyplot as plt
   from gpdk.technology import get_technology

   TECH = get_technology()

   # Create a straight centerline with its start at the origin
   basic = fp.g.Line(length=20)

   # Place the center and end anchors at different origins
   centered = fp.g.Line(length=20, anchor=fp.Anchor.CENTER, origin=(0, -10))
   end_anchored = fp.g.Line(length=20, anchor=fp.Anchor.END, origin=(0, -20))

   # Add equally spaced samples along the straight centerline
   sampled = fp.g.Line(length=10, step=3, origin=(30, 0))

   # Sample a centerline for the parabolic width variation
   taper_curve = fp.g.Line(length=20, step=1, origin=(30, -15))

   examples = (
       ("Start anchor", basic),
       ("Center anchor", centered),
       ("End anchor", end_anchored),
       ("Step = 3", sampled),
       ("Taper, step = 1", taper_curve),
   )

   # Plot the sampled coordinates before generating the waveguides
   fig, ax = plt.subplots(num=2, figsize=(8.8, 4.5))
   for label, curve in examples:
       points = curve.curve_points
       x, y = zip(*points)
       ax.plot(x, y, "o-", markersize=3.5, linewidth=1, label=f"{label} ({len(points)} points)")
   ax.axvline(0, color="0.7", linestyle=":", linewidth=0.8)
   ax.scatter(
       [0, 0, 0], [0, -10, -20],
       s=65, facecolors="none", edgecolors="black", label="Anchor positions", zorder=3,
   )
   ax.set(title="Line sample points", xlabel="X", ylabel="Y", aspect="equal")
   ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.18), ncol=2, fontsize=9)
   fig.tight_layout()


   class LineExamples(fp.PCell):
       lines: Sequence[fp.ICurve] = fp.SequenceParam()
       taper_curve: fp.ICurve = fp.CurveParam()

       def build(self):
           insts, elems, ports = super().build()
           # Use the centerlines for straight and parabolic-taper waveguides
           wire = TECH.WG.FWG.C.WIRE
           for line in self.lines:
               insts += wire(curve=line)

           taper_start = wire.updated(core_width=3.8, cladding_width=9.6)
           parabolic = taper_start.tapered(
               taper_function=fp.TaperFunction.PARABOLIC,
               final_type=wire,
           )
           insts += parabolic(curve=self.taper_curve)
           return insts, elems, ports


   device = LineExamples(
       name="geometry_line_examples",
       lines=[basic, centered, end_anchored, sampled],
       taper_curve=taper_curve,
   )
   library = fp.Library()
   library += device
   output_file = TECH.OUTPUT.local_output_file(__file__)
   with plt.ion():
       fp.export_gds(library, file=output_file)
       fp.plot(library)
   plt.show()

.. image:: ../image/geo_line_points.png
   :alt: Line sample points comparing start, center, and end anchors, with sampled centerlines for a straight waveguide and a taper
   :align: center
   :width: 640px

.. image:: ../image/geo_line_basic.png
   :alt: Four straight waveguides and a parabolic taper generated from Line centerlines
   :align: center
   :width: 640px
