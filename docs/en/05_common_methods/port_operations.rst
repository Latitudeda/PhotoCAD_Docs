.. _port_operations:

Port Operations
===============

Create an optical port with ``fp.Port`` to connect a waveguide.
Create an electrical pin with ``fp.Pin`` to connect a metal line.
Both specify a connection point and an outward direction.

Parameters
----------

.. list-table::
   :header-rows: 1
   :widths: 28 20 52

   * - Parameter
     - Applies to
     - Description
   * - ``name``
     - Both
     - Name used to access a terminal, for example ``device["op_0"]``.
   * - ``position``
     - Both
     - Connection point in local coordinates, in µm.
   * - ``degrees`` or ``orientation``
     - Both
     - Outward direction in degrees or radians, respectively. Zero points along the positive x-axis.
   * - ``at``
     - Both
     - Use a ray to supply the position and direction together.
   * - ``shape``
     - Both
     - Optional geometry for the terminal, such as the outline of a metal pad.
   * - ``waveguide_type``
     - ``fp.Port``
     - Waveguide type at the optical connection.
   * - ``metal_line_type``
     - ``fp.Pin``
     - Metal line type at the electrical connection.

Creating a Port and a Pin
-------------------------

Give each terminal a name, a position in µm and an outward direction.
Use ``waveguide_type`` for the optical port and ``metal_line_type`` for
the electrical pin. In ``Terminals.build()``, add both to ``ports``
so that you can access them by name on the PCell.

.. code-block:: python

   import fnpcell.all as fp
   from gpdk.technology import get_technology

   TECH = get_technology()


   class Terminals(fp.PCell):
       def build(self):
           insts, elems, ports = super().build()
           port = fp.Port(
               name="op_0",
               position=(0, 0),
               degrees=180,
               waveguide_type=TECH.WG.FWG.C.WIRE,
           )

           pin = fp.Pin(
               name="ep_0",
               position=(20, 10),
               degrees=90,
               metal_line_type=TECH.METAL.M1.W20,
           )
           ports += port
           ports += pin
           return insts, elems, ports


   device = Terminals()
   fp.plot(device)

.. image:: image/ports_basic.png
   :width: 680px
   :align: center
   :alt: Optical port op_0 at the origin and electrical pin ep_0 at (20, 10).

The optical port ``op_0`` faces left (180°) and the electrical pin
``ep_0`` faces up (90°). Since ``Terminals`` adds no elements or instances,
the view shows only the terminal markers and names. Access them as
``device["op_0"]`` and ``device["ep_0"]``.

Connecting Ports and Pins
-------------------------

In ``ParallelLinks``, ``span`` sets the distance between the left and right
terminals of each pair. The terminals face each other. Use one
``fp.LinkBetween`` for the optical ports and another for the electrical
pins. Add the connections returned by ``fp.create_links()`` to ``insts``.

For more details on routing functions and path control, see
:doc:`../04_Circuit/circuit_waveguide_routing` for optical ports and
:doc:`../04_Circuit/circuit_metal_routing1` for electrical pins under
*Design a circuit*.

Run each example as a separate script. This script exports a GDS file
to the ``local`` folder and opens the PhotoCAD Layout View.

.. code-block:: python

   import fnpcell.all as fp
   from gpdk.technology import get_technology

   TECH = get_technology()


   class ParallelLinks(fp.PCell):
       span: float = fp.PositiveFloatParam(default=80)

       def build(self):
           insts, elems, ports = super().build()
           wg = TECH.WG.FWG.C.WIRE
           metal = TECH.METAL.M1.W20
           x = self.span

           # Connect two optical ports with a waveguide.
           op0 = fp.Port(name="op_0", position=(0, 40), degrees=0, waveguide_type=wg)
           op1 = fp.Port(name="op_1", position=(x, 40), degrees=180, waveguide_type=wg)

           # Connect two electrical pins with a metal line.
           ep0 = fp.Pin(name="ep_0", position=(0, 0), degrees=0, metal_line_type=metal)
           ep1 = fp.Pin(name="ep_1", position=(x, 0), degrees=180, metal_line_type=metal)

           links = fp.create_links(specs=[
               fp.LinkBetween(op0, op1),
               fp.LinkBetween(ep0, ep1),
           ])
           insts += links
           return insts, elems, ports


   result = ParallelLinks()

   library = fp.Library()
   library += result
   fp.export_gds(library, file=TECH.OUTPUT.local_output_file(__file__))
   fp.plot(library)

.. image:: image/ports_links.png
   :width: 680px
   :align: center
   :alt: A straight optical waveguide above a straight M1 metal line.

The upper waveguide connects ``op_0`` to ``op_1`` at y = 40 µm.
The lower metal line connects ``ep_0`` to ``ep_1`` at y = 0.
All four terminals stay internal to ``ParallelLinks``.

Adding Ports to a Bend
----------------------

In ``QuarterBend``, add the core to ``elems`` and a port at each end
to ``ports``. Using ``arc.first_point`` and ``arc.last_point`` keeps the
ports at the ends of the bend when you change ``radius``. Both ports
face outwards along the tangent.

.. code-block:: python

   import fnpcell.all as fp
   from gpdk.technology import get_technology

   TECH = get_technology()


   class QuarterBend(fp.PCell):
       radius: float = fp.PositiveFloatParam(default=12)

       def build(self):
           insts, elems, ports = super().build()
           wg = TECH.WG.FWG.C.WIRE
           arc = fp.g.Arc(radius=self.radius, initial_degrees=0, final_degrees=90)
           core = fp.el.Curve(arc, stroke_width=wg.core_width, layer=TECH.LAYER.FWG_COR)
           elems += core

           # The start faces down and the end faces left.
           start = fp.Port(
               name="op_0", position=arc.first_point, degrees=-90, waveguide_type=wg,
           )
           end = fp.Port(
               name="op_1", position=arc.last_point, degrees=180, waveguide_type=wg,
           )
           ports += start
           ports += end
           return insts, elems, ports


   result = QuarterBend()

   library = fp.Library()
   library += result
   fp.export_gds(library, file=TECH.OUTPUT.local_output_file(__file__))
   fp.plot(library)

.. image:: image/ports_optical.png
   :width: 680px
   :align: center
   :alt: Quarter-circle waveguide core with op_0 at the bottom and op_1 at the left.

The lower port ``op_0`` faces down (−90°) at (12, 0). The upper left
port ``op_1`` faces left (180°) at (0, 12). Both use the same waveguide
type as the core.

Connecting Two Pads
-------------------

``ContactPad`` draws a square on M1 and places ``ep_0`` at its center.
The pin takes its outline from ``square.shape``. In ``ConnectedPads``,
place two instances of ``ContactPad`` and connect their pins by name.

.. code-block:: python

   import fnpcell.all as fp
   from gpdk.technology import get_technology

   TECH = get_technology()
   metal = TECH.METAL.M1.W20


   class ContactPad(fp.PCell):
       side: float = fp.PositiveFloatParam(default=50)

       def build(self):
           insts, elems, ports = super().build()
           square = fp.el.Rect(
               width=self.side, height=self.side, center=(0, 0), layer=TECH.LAYER.M1_DRW,
           )
           elems += square
           pin = fp.Pin(
               name="ep_0", position=(0, 0), degrees=0,
               shape=square.shape, metal_line_type=metal,
           )
           ports += pin
           return insts, elems, ports


   class ConnectedPads(fp.PCell):
       def build(self):
           insts, elems, ports = super().build()
           pad = ContactPad()
           other = pad.translated(150, 100)
           insts += pad
           insts += other

           # Approach the second pad from below.
           target = other["ep_0"].with_orientation(degrees=-90)
           links = fp.create_links(specs=[
               fp.LinkBetween(pad["ep_0"], target, metal_line_type=metal),
           ])
           insts += links
           return insts, elems, ports


   result = ConnectedPads()

   library = fp.Library()
   library += result
   fp.export_gds(library, file=TECH.OUTPUT.local_output_file(__file__))
   fp.plot(library)

.. image:: image/ports_electrical.png
   :width: 680px
   :align: center
   :alt: An M1 trace leaves the lower pad to the right and enters the upper pad from below.

The first pin faces right. Calling ``with_orientation(degrees=-90)``
on the second pin gives this connection a downward-facing target.
The pad stays in place. The trace approaches it from below.

Selecting and Sorting Ports
----------------------------

On a 2 × 3 MMI, select the east-facing outputs with ``eastwards``.
The ``y_sorted`` property orders them from bottom to top. Use
``reversed[0]`` to access the top output.

.. code-block:: python

   import fnpcell.all as fp
   from gpdk import all as pdk
   from gpdk.technology import get_technology

   TECH = get_technology()


   class OuterOutputs(fp.PCell):
       lead_length: float = fp.PositiveFloatParam(default=15)

       def build(self):
           insts, elems, ports = super().build()
           mmi = pdk.Mmi(n_inputs=2, n_outputs=3)

           # Read the outputs from bottom to top.
           outputs = mmi.ports.eastwards.y_sorted
           print([port.name for port in outputs])
           top = outputs.reversed[0]
           print(top.name, top.position)

           # Keep only the outputs above and below the centerline.
           p = fp.expr.ImplicitTarget()
           outer = outputs.where(p.y != 0).order_by(p.y)
           lead = pdk.Straight(length=self.lead_length, waveguide_type=TECH.WG.FWG.C.WIRE)
           lines = [fp.place(lead, "op_0", at=port) for port in outer]
           insts += mmi
           insts += lines
           return insts, elems, ports


   result = OuterOutputs()

   library = fp.Library()
   library += result
   fp.export_gds(library, file=TECH.OUTPUT.local_output_file(__file__))
   fp.plot(library)

.. image:: image/ports_selection.png
   :width: 680px
   :align: center
   :alt: Straight waveguides extend the lower and upper outputs of a 2 by 3 MMI.

The sorted outputs are ``op_2``, ``op_3`` and ``op_4``. In the filter,
``p`` represents each output in turn. This MMI is centered at y = 0,
so ``where(p.y != 0)`` skips the middle output. The two remaining ports
receive a 15 µm straight waveguide each.

Reusing and Renaming Ports
--------------------------

In ``Splitter``, a straight waveguide feeds a 1 × 2 MMI. Add both
instances to ``insts`` and only their three free ends to ``ports``.
Use ``with_name()`` to name each port on the parent PCell.

.. code-block:: python

   import fnpcell.all as fp
   from gpdk import all as pdk
   from gpdk.technology import get_technology

   TECH = get_technology()


   class Splitter(fp.PCell):
       lead_length: float = fp.PositiveFloatParam(default=15)

       def build(self):
           insts, elems, ports = super().build()
           mmi = pdk.Mmi1x2()
           lead = pdk.Straight(length=self.lead_length, waveguide_type=TECH.WG.FWG.C.WIRE)
           feed = fp.place(lead, "op_1", at=mmi["op_0"])
           insts += feed
           insts += mmi

           # Expose only the three outer ports on the parent.
           ports += feed["op_0"].with_name("input")
           ports += mmi["op_1"].with_name("lower")
           ports += mmi["op_2"].with_name("upper")
           return insts, elems, ports


   result = Splitter()
   print([port.name for port in result.ports])

   library = fp.Library()
   library += result
   fp.export_gds(library, file=TECH.OUTPUT.local_output_file(__file__))
   fp.plot(library)

.. image:: image/ports_inherit.png
   :width: 680px
   :align: center
   :alt: The parent splitter exposes one input on the left and two outputs on the right.

Inside ``build()``, the input is ``feed["op_0"]``. On the parent,
access it as ``result["input"]``. The connection between the straight
waveguide and the MMI stays internal.

Changing the Waveguide Type of a Port
-------------------------------------

The port returned by ``device["op_0"]`` belongs to the instance.
Call ``detached()`` to get an independent port at the same position
and orientation. Then use ``updated(waveguide_type=...)`` to assign
a different waveguide type to the new port.

.. code-block:: python

   import fnpcell.all as fp
   from gpdk import all as pdk
   from gpdk.technology import get_technology

   TECH = get_technology()


   class ExpandedInput(fp.PCell):
       def build(self):
           insts, elems, ports = super().build()
           wg = TECH.WG.FWG.C
           device = pdk.Straight(length=15, waveguide_type=wg.WIRE).translated(10, 5)
           insts += device

           port = device["op_0"].detached().updated(waveguide_type=wg.EXPANDED)
           ports += port
           ports += device["op_1"]
           print(device["op_0"].waveguide_type.core_width)  # 0.55
           return insts, elems, ports


   result = ExpandedInput()
   print(result["op_0"].waveguide_type.core_width)  # 0.9

The input of ``ExpandedInput`` uses ``EXPANDED`` with a core width of 0.9 µm.
The original port still uses ``WIRE`` with a core width of 0.55 µm.
Changing the port type leaves the straight waveguide unchanged
and does not add a taper.

Hiding a Port
-------------

Use ``fp.Hidden()`` when you need to access a port in code but want
to omit its marker from the layout.

.. code-block:: python

   import fnpcell.all as fp
   from gpdk import all as pdk
   from gpdk.technology import get_technology

   TECH = get_technology()


   class HiddenOutput(fp.PCell):
       def build(self):
           insts, elems, ports = super().build()
           wire = pdk.Straight(
               length=20, waveguide_type=TECH.WG.FWG.C.WIRE,
               port_names=["op_0", fp.Hidden("op_1")],
           )
           insts += wire
           ports += wire["op_0"]
           ports += wire["op_1"]
           return insts, elems, ports


   result = HiddenOutput()
   print(result["op_1"].position)

   library = fp.Library()
   library += result
   output_file = TECH.OUTPUT.local_output_file(__file__)
   fp.export_gds(library, file=output_file, max_port_depth=1)
   fp.plot(library)

.. image:: image/ports_hidden.png
   :width: 680px
   :align: center
   :alt: A straight waveguide with only the left port marked.

``HiddenOutput`` exposes both ports of ``wire``. Only ``op_0`` is marked,
but ``result["op_1"]`` still gives the output position at (20, 0) µm.

The export uses ``max_port_depth=1`` to avoid writing a second marker
for ``op_0`` from the child waveguide. See *Controlling Port Depth* in
:doc:`gds_export`.
