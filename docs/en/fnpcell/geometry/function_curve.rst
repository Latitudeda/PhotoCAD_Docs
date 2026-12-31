FunctionCurve
=============

``fp.g.FunctionCurve`` is a base class for curves defined by a function. A
subclass implements ``curve_function(t)`` to return local ``(x, y)`` coordinates
for ``0 <= t <= 1``. GPDK uses this pattern in ``SCosine``, the centerline of
``SBendCosine``, and in ``Cosine``, the centerline of ``BendCosine`` in
``example_cosine_bend.py``.
The class definition is in ``fnpcell`` > ``geometry`` > ``function_curve.pyi``.

Parameters
----------

The ``SCosine`` subclass declares the following fields.

.. list-table::
   :header-rows: 1
   :widths: 20 20 25 35

   * - Parameter
     - Type
     - Example
     - Description
   * - ``distance``
     - ``float``
     - ``100``
     - Horizontal span between the endpoints.
   * - ``height``
     - ``float``
     - ``60``
     - Vertical offset between the endpoints. The S-bend starts at
       ``-height / 2`` and ends at ``height / 2``.
   * - ``transform``
     - ``Affine2D``
     - ``fp.Affine2D.identity()``
     - Transforms the local points and endpoint directions. GPDK declares
       an identity transform by default.

Both GPDK subclasses override ``raw_end_orientations`` to give the exact
outward directions at the endpoints in radians. ``SCosine`` returns
``(math.pi, 0.0)``, which points left at the start and right at the end.

Basic Usage
-----------

The first example follows GPDK's ``SCosine`` implementation and passes
its centerline to ``TECH.WG.FWG.C.WIRE``, as ``SBendCosine`` does. The
second uses the 90-degree ``BendCosine`` from ``example_cosine_bend.py``
and reads its centerline from ``raw_curve``. The first figure plots the
points returned by ``curve_points``. In the second figure, ``CosinePair``
uses the same waveguide type for both bends and moves the 90-degree bend
to the right.

Save the example as a Python script and run it to export a GDS file in the
``local`` folder next to the script.

.. code-block:: python

   import math
   from dataclasses import dataclass
   from typing import Tuple

   import fnpcell.all as fp
   import matplotlib.pyplot as plt
   from gpdk.examples.example_cosine_bend import BendCosine
   from gpdk.technology import get_technology


   @dataclass(frozen=True)
   class SCosine(fp.g.FunctionCurve):
       distance: float
       height: float
       transform: fp.Affine2D = fp.Affine2D.identity()

       def curve_function(self, t: float) -> fp.Point2D:
           t = fp.clamp(t, 0.0, 1.0)
           x = self.distance * t
           y = math.cos(math.pi + t * math.pi) * self.height / 2
           return x, y

       @property
       def raw_end_orientations(self) -> Tuple[float, float]:
           return math.pi, 0.0


   TECH = get_technology()
   wire = TECH.WG.FWG.C.WIRE

   # Build the S-bend centerline used by GPDK's SBendCosine
   s_curve = SCosine(distance=100, height=60)

   # Read the centerline of the 90-degree bend from the GPDK example
   cosine_bend = BendCosine(
       radius_min=50, degrees=90, p=0.5, waveguide_type=wire
   )

   # Plot the two sampled centerlines in their local coordinates
   examples = (
       ("SCosine S-bend", s_curve),
       ("BendCosine, 90 degrees", cosine_bend.raw_curve),
   )
   fig, axes = plt.subplots(1, 2, num=2, figsize=(8.6, 4.3), layout="constrained")
   for ax, (label, curve) in zip(axes, examples):
       x, y = zip(*curve.curve_points)
       ax.plot(x, y, "o-", markersize=1.7, linewidth=0.8)
       ax.set(title=label, xlabel="X", ylabel="Y", aspect="equal")
       ax.grid(alpha=0.25)


   class CosinePair(fp.PCell):
       s_curve: fp.ICurve = fp.CurveParam()
       cosine_bend: BendCosine = fp.DeviceParam(type=BendCosine)

       def build(self):
           insts, elems, ports = super().build()
           # Draw the two bends side by side with the same waveguide type
           wire = self.cosine_bend.waveguide_type
           insts += wire(curve=self.s_curve)
           insts += self.cosine_bend.translated(135, -30)
           return insts, elems, ports


   device = CosinePair(
       name="geometry_function_curve_examples",
       s_curve=s_curve, cosine_bend=cosine_bend,
   )
   library = fp.Library()
   library += device
   output_file = TECH.OUTPUT.local_output_file(__file__)
   with plt.ion():
       fp.export_gds(library, file=output_file)
       fp.plot(library)
   plt.show()

.. image:: ../image/geo_function_curve_points.png
   :alt: Sample points of the GPDK SCosine S-bend and the 90-degree BendCosine centerline
   :align: center
   :width: 640px

.. image:: ../image/geo_function_curve_basic.png
   :alt: GPDK waveguides with the SCosine S-bend on the left and BendCosine on the right
   :align: center
   :width: 640px

