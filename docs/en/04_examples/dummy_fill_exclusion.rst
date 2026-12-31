Dummy Fill Exclusion
====================

Use ``dummy_exclude()`` to remove dummy fill that overlaps a waveguide
or another protected area. Even a small overlap removes the entire
fill polygon. The remaining polygons keep their outlines. The first
example protects one waveguide. The second removes fill squares that
overlap polygons on any of five protected layers in a transceiver.

Parameters
----------

Import ``dummy_exclude`` from ``fnpcell.internal.util.dummy_util``.
The function takes three keyword arguments and returns an
``IPolygonSet`` containing the retained fill.

.. list-table::
   :header-rows: 1
   :widths: 23 22 55

   * - Parameter
     - Type
     - Description
   * - ``obstacles``
     - ``IPolygonSet``
     - Polygons defining the area to keep clear.
   * - ``input_dummies``
     - ``IPolygonSet``
     - Candidate fill polygons to check individually.
   * - ``output_layer``
     - ``ILayer``
     - Layer for the retained polygons.

Clearing Fill Around a Waveguide
--------------------------------

The example places a 15 × 8 array of 5 µm fill squares on an 8 µm pitch
across an S-shaped waveguide. It uses the cladding on ``FWG_CLD`` as
the obstacle, so the exclusion area extends beyond the waveguide core.

Save the example as ``dummy_fill_exclusion.py``. Run it first with
``use_gds = False`` to process the PCell directly and save the original
layout as ``local/fill_before.gds``. Set ``use_gds = True`` to read that
file on the next run. Both paths write ``local/fill_after.gds``.

.. code-block:: python

    from pathlib import Path

    import fnpcell.all as fp
    from fnpcell.internal.util.dummy_util import dummy_exclude
    from gpdk.technology import get_technology

    TECH = get_technology()
    LAYER = TECH.LAYER
    output = Path(__file__).resolve().parent / "local"
    output.mkdir(exist_ok=True)


    class FillExample(fp.PCell):
        def build(self):
            insts, elems, ports = super().build()

            # Route an S-shaped waveguide through the fill area.
            curve = fp.g.Bezier(
                start=(0, 12), controls=[(60, 12), (60, 48)], end=(120, 48)
            )
            insts += TECH.WG.FWG.C.WIRE(curve=curve)

            # Place separate squares on a dedicated temporary layer.
            square = fp.el.Rect(
                width=5, height=5, center=(0, 0), layer=LAYER.FLYLINE_MARK
            )
            elems += square.new_array(
                cols=15, rows=8, col_width=8, row_height=8,
                reposition_origin=fp.Alignment.BOTTOM_LEFT,
            ).translated(1.5, 1.5)
            return insts, elems, ports


    use_gds = False
    if use_gds:
        device = fp.import_from_gds(file=output / "fill_before.gds")
    else:
        device = FillExample()
        fp.export_gds(device, file=output / "fill_before.gds")

    # Preserve each square as a separate polygon.
    dummies = device.polygon_set(layer=LAYER.FLYLINE_MARK, union=False)
    cladding = device.polygon_set(layer=LAYER.FWG_CLD, union=False)
    kept = dummy_exclude(
        obstacles=cladding,
        input_dummies=dummies,
        output_layer=LAYER.ERROR_MARK,
    )
    print(len(dummies.polygons), len(kept.polygons))

    # Export only the updated device.
    filtered = device.with_patches(kept).layers_excluded(
        layers=[LAYER.FLYLINE_MARK]
    )
    library = fp.Library()
    library += filtered
    fp.export_gds(library, file=output / "fill_after.gds")
    # Compare the original layout and the filtered result.
    fp.plot(device)
    fp.plot(library)

.. image:: image/dummy_before.png
   :align: center
   :width: 640px
   :alt: An S-shaped waveguide crossing an array of 120 fill squares on FLYLINE_MARK.

The first Layout View shows all 120 squares on ``FLYLINE_MARK``.
Toggle ``FWG_CLD`` to see which areas the cladding covers.

Checking the Exclusion Boundary
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Pass ``union=False`` to ``polygon_set()`` to keep the candidate polygons
separate. A square that shares only an edge or a point with an obstacle
is retained. For additional clearance, include the required margin in
the obstacle geometry before calling ``dummy_exclude()``.

.. image:: image/dummy_detail.png
   :align: center
   :width: 640px
   :alt: The lower right corner of a fill square overlaps the cladding. The entire square disappears after exclusion.

This enlarged comparison uses the exported GDS polygons. The dashed
box marks the square centered at (28, 20) µm. Only its lower right
corner overlaps the cladding, yet the entire square disappears.

Writing the Filtered Layout
~~~~~~~~~~~~~~~~~~~~~~~~~~~

``with_patches(kept)`` adds the retained fill on ``ERROR_MARK``.
``layers_excluded()`` then removes all elements on ``FLYLINE_MARK``.
Reserve that layer for candidate fill and choose a different output
layer. For an existing GDS, match these layer names to your layout.

.. image:: image/dummy_after.png
   :align: center
   :width: 640px
   :alt: The waveguide passes through a gap in the array of 99 retained squares on ERROR_MARK.

The second Layout View shows 99 squares on ``ERROR_MARK``. The script
prints ``120 99``. The waveguide core and cladding are unchanged.

The new library contains only the filtered device. Using a separate
library keeps the original layout out of the final GDS file.

Protecting Multiple Layers in a Transceiver
-------------------------------------------

A fill square that clears the waveguide cladding can still overlap a metal
trace. ``FilledTransceiver`` places the transceiver and the fill grid
in one cell. Each call to ``dummy_exclude()`` passes the remaining
squares to the next check. The loop checks the cladding first,
then the top metal, M1, the fiber alignment target and the M1 keep-out area.

Run this example as a separate script. It saves the original layout to
``local/tx_before.gds`` and the filtered layout to ``local/tx_after.gds``.
``FillPreview`` clips the selected layers and fill to a small window
for each Layout View. Both GDS files contain the full layout.

.. code-block:: python

    from pathlib import Path
    from typing import Sequence

    import fnpcell.all as fp
    from fnpcell.internal.util.dummy_util import dummy_exclude
    from gpdk.examples.circuits.example_ringmod_transceiver import Transceiver
    from gpdk.technology import get_technology

    L = get_technology().LAYER
    output = Path(__file__).resolve().parent / "local"
    output.mkdir(exist_ok=True)


    class FilledTransceiver(fp.PCell):
        def build(self):
            insts, elems, ports = super().build()
            insts += Transceiver()

            # Add a 10 µm square every 20 µm across the transceiver.
            square = fp.el.Rect(width=10, height=10, center=(0, 0), layer=L.FLYLINE_MARK)
            grid = square.new_array(
                cols=430, rows=52, col_width=20, row_height=20,
                reposition_origin=fp.Alignment.BOTTOM_LEFT,
            ).translated(-300, -100)
            elems += grid
            return insts, elems, ports


    layout = FilledTransceiver(name="transceiver_fill")
    fp.export_gds(layout, file=output / "tx_before.gds")
    device = fp.import_from_gds(file=output / "tx_before.gds")

    # Check the remaining squares against the obstacles on the next layer.
    layers = [L.FWG_CLD, L.MT_DRW, L.M1_DRW, L.FIBTGT_NOTE, L.M1KO_DRW]
    fill = device.polygon_set(layer=L.FLYLINE_MARK, union=False)
    target = L.ERROR_MARK
    for layer in layers:
        obstacles = device.polygon_set(layer=layer, union=False)
        fill = dummy_exclude(
            obstacles=obstacles, input_dummies=fill, output_layer=target
        )
        print(layer, len(fill.polygons))
        if layer == L.FWG_CLD:
            cladding_only = fill
        target = L.FLYLINE_MARK if target == L.ERROR_MARK else L.ERROR_MARK

    # Five passes leave the retained squares on ERROR_MARK.
    filtered = device.layers_excluded(layers=[L.FLYLINE_MARK]).with_patches(fill)
    fp.export_gds(filtered, file=output / "tx_after.gds")


    # Clip only the previews, keeping the full layout in the GDS.
    class FillPreview(fp.PCell):
        device: fp.IDevice = fp.DeviceParam()
        visible: Sequence[fp.ILayer] = fp.SequenceParam()
        squares: fp.IPolygonSet = fp.Param()
        center: fp.Point2D = fp.PositionParam()
        width: float = fp.PositiveFloatParam(default=320)
        height: float = fp.PositiveFloatParam(default=200)

        def build(self):
            insts, elems, ports = super().build()
            window = fp.el.Rect(
                width=self.width, height=self.height, center=self.center, layer=L.ERROR_MARK,
            )
            for layer in self.visible:
                source = self.device.polygon_set(layer=layer)
                clipped = fp.el.PolygonSet.boolean_and(source, window, layer=layer)
                elems += fp.el.Group(clipped)
            squares = fp.el.PolygonSet.boolean_and(
                self.squares, window, layer=L.ERROR_MARK,
            )
            elems += fp.el.Group(squares)
            return insts, elems, ports


    metal = [L.MT_DRW, L.M1_DRW]
    for name, squares in [("cladding_only", cladding_only), ("metal_clear", fill)]:
        fp.plot(FillPreview(
            name=name, device=device, visible=metal, squares=squares, center=(2200, 400),
        ))

    # Inspect the last ring modulator and its three bond pads.
    ring_layers = metal + [L.VIA1_DRW, L.FWG_CLD, L.FWG_COR]
    fp.plot(FillPreview(
        name="ring_modulator", device=device, visible=ring_layers, squares=fill,
        center=(3490, 635), width=420, height=320,
    ))

To use your own GDS file, start at ``fp.import_from_gds()`` and update
``layers``. Reserve ``FLYLINE_MARK`` and ``ERROR_MARK`` for fill. The loop
alternates between them, so the final fill is on ``ERROR_MARK`` for an
odd number of layers and ``FLYLINE_MARK`` for an even number.

Inspecting the Metal Routing
~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. image:: image/dummy_metal_before.png
   :align: center
   :width: 640px
   :alt: Fill squares overlap four horizontal MT traces and a vertical M1 trace.

After the cladding pass, follow the column of squares centered at
x = 2,145 µm. It runs directly over the vertical M1 trace.

.. image:: image/dummy_metal_after.png
   :align: center
   :width: 640px
   :alt: The same crossing with gaps in the fill along the MT and M1 traces.

After all five passes, the column is gone. Four horizontal gaps
also follow the MT traces. Squares between the traces remain.

Inspecting the Ring Modulator
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. image:: image/dummy_ring.png
   :align: center
   :width: 640px
   :alt: Three bond pads above a ring modulator with a bent waveguide on the left and metal traces below.

Follow the waveguide as it bends down between the left and center
pads. The fill stops along the bend and resumes in the open space
beside it. Below the ring, the diagonal MT trace and the vertical
M1 trace leave two distinct gaps in the array.
