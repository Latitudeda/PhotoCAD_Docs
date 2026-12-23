PCell Integration
=================

A parametric cell (PCell) can expose a new input while keeping all
16 AWG outputs. In this example, ``lead_length`` sets the length of a
straight waveguide attached to ``In_0`` in µm.

Connect the input
-----------------

Save ``pcell_integration.py`` beside ``gds_layout.py`` from
:doc:`gds_layout`. The script builds the AWG in memory and writes
``local/awg_with_input.gds``. You can run it without generating
``awg.gds`` first.

.. code-block:: python

   import fnpcell.all as fp

   from gds_layout import make_awg, output


   class AWGWithInput(fp.PCell):
       lead_length: float = fp.PositiveFloatParam(default=120.0)

       def build(self):
           insts, elems, ports = super().build()
           awg = make_awg()
           pin = awg["In_0"]

           # Start the straight at the AWG input and follow its outward normal.
           lead = pin.waveguide_type(curve=fp.g.Line(length=self.lead_length))
           lead = lead.rotated(degrees=pin.degrees).translated(*pin.position)
           insts += awg
           insts += lead

           # Expose the free end and keep the original output names.
           ports += lead["op_1"].with_name("In_0")
           for port in awg.ports:
               if port.name != "In_0":
                   ports += port.with_name(port.name)
           return insts, elems, ports


   device = AWGWithInput(lead_length=120.0)
   print(device["In_0"].position, device["In_0"].degrees)
   fp.export_gds(device, file=output / "awg_with_input.gds")

Check the connection
--------------------

.. figure:: image/pcell_integration.png
   :width: 680px
   :align: center
   :alt: A straight input extends from y = −52 to −172 micrometers. The enlarged joint shows two aligned cores of equal width.

   The orange straight meets the blue AWG input at y = −52 µm.
   Both cores are 0.45 µm wide. The colors distinguish the two cells
   on the same core layer.

The straight starts at the origin and points along the positive x-axis.
Rotating it by ``pin.degrees`` (−90°) and moving it to ``pin.position``
places ``op_0`` at the AWG input. The free end, ``op_1``, becomes the
new ``In_0``.

With ``lead_length=120.0``, the new input is at (0, −172) µm and faces
−90°. Changing ``lead_length`` moves this input along the y-axis.
The output names and positions stay the same.
