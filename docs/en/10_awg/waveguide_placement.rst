Waveguide Placement
===================

Use ``PlaceSettingModelUnlock`` to adjust the positions of waveguides
where they meet a star coupler. The example uses ``ModelType=5`` so
that the two sides can be specified independently. It keeps the pitches
and apertures equal on both sides and shifts only the output group.

Choose a placement mode
-----------------------

Each group has a pair of settings. For example,
``OutputWaveguidePlaceSettingType`` selects the mode and
``OutputWaveguidePlaceSetting`` supplies its value. The same convention
applies to ``Input``, ``LeftArray`` and ``RightArray``.

.. list-table::
   :header-rows: 1
   :widths: 25 75

   * - Mode
     - Value for the output group in this design
   * - 1 · Normal
     - Use the positions calculated from the pitch.
   * - 2 · Absolute
     - Supply 22 positions, including three dummy tapers at each end.
   * - 3 · Relative
     - Supply one offset for each of the 16 active outputs.
   * - 4 · Shift
     - Supply one number to shift the whole group.

Compare the output ports
------------------------

Save ``waveguide_placement.py`` beside ``gds_layout.py`` from
:doc:`gds_layout`. The script writes ``awg_reference.gds`` and
``awg_shifted.gds`` to ``local`` and prints the position of ``Out_0``
for each layout.

.. code-block:: python

   import fnpcell.all as fp
   from awg_wizard.AWG_Simulation import AWGSIMA
   from gds_layout import model, output

   output.mkdir(exist_ok=True)
   settings = dict(
       model,
       ModelType=5, ChannelSpacingOfLeftRowlandCircle=0.0008,
       CenterDistanceOfLeftArrayWaveguide=2.5, ApertureOfLeftArrayWaveguide=2.2,
       FakeLeftArrayWaveguideNumberOfSingleSide=5,
       FakeInputWaveguideNumberOfSingleSide=3,
       PlaceSettingModelUnlock=True,
       LeftArrayWaveguidePlaceSettingType=1, LeftArrayWaveguidePlaceSetting=0,
       RightArrayWaveguidePlaceSettingType=1, RightArrayWaveguidePlaceSetting=0,
       InputWaveguidePlaceSettingType=1, InputWaveguidePlaceSetting=0,
       OutputWaveguidePlaceSettingType=4, OutputWaveguidePlaceSetting=0.0,
   )

   # Compare two placements with the same star coupler geometry.
   for label, shift in [("reference", 0.0), ("shifted", 0.5)]:
       case = dict(settings, OutputWaveguidePlaceSetting=shift)
       awg, _ = AWGSIMA(case)
       print(label, awg["Out_0"].position)
       fp.export_gds(awg, file=output / f"awg_{label}.gds")

.. figure:: image/waveguide_placement.png
   :width: 680px
   :align: center
   :alt: Two output layouts overlaid, with all sixteen end ports shifting about 0.70 micrometers to the left.

   Blue shows the zero-shift reference. Orange shows the result for
   a shift of 0.5. The right panel subtracts the reference x coordinate
   from the shifted coordinate at each port.

The placement value applies at the star coupler. The waveguides fan out
before they reach the ports. Here the x coordinate of ``Out_0`` changes
from 426.528 to 425.828 µm, while y stays at −52 µm. Use the returned
port positions when connecting the AWG to other components.
