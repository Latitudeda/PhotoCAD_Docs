MMI Configuration
=================

A multimode interference (MMI) coupler changes how light enters the
input star coupler. In the 1 × 16 layout, the input taper feeds a
short, wide section before the light reaches the slab.

Set the input dimensions
------------------------

Save this script as ``mmi_configuration.py`` beside ``gds_layout.py``
from :doc:`gds_layout`. It inherits the 20 µm input taper and writes
``local/awg_mmi.gds``. The model runs in layout-only mode.

.. code-block:: python

   import fnpcell.all as fp
   from awg_wizard.AWG_Simulation import AWGSIMA
   from gds_layout import model, output

   output.mkdir(exist_ok=True)
   settings = dict(
       model,
       MMIFunctionUnlock=True, MMISlabMODECalType=2, MMIBetaMODEcalType=2,
       MMILengthDefine=1, MMICouplerLengthIN=10, MMICouplerWidthIN=2.2,
       MMITaperWidthIN=0.8, OutNumberIN=2,
   )
   awg, _ = AWGSIMA(settings)
   print(awg["In_0"].position)
   fp.export_gds(awg, file=output / "awg_mmi.gds")

Read the input layout
---------------------

.. figure:: image/mmi_configuration.png
   :width: 680px
   :align: center
   :alt: Input taper widening to 0.8 micrometers at the entrance to a 2.2 micrometer wide MMI.

   Follow the central waveguide upwards from ``In_0``. The enlarged
   view shows the width change at y = −10 µm.

``MMITaperWidthIN`` sets the width at the wide end of the taper.
``MMICouplerWidthIN`` sets the width of the MMI body. With
``MMILengthDefine=1``, ``MMICouplerLengthIN`` gives its length in µm.
Adding the 10 µm section moves ``In_0`` from y = −52 to −62 µm.

To specify length in multiples of the beat length, use
``MMILengthDefine=2``. For automatic length selection, use
``MMILengthDefine=3``. In that mode, ``OutNumberIN`` gives the target
MMI output count for the length calculation. The AWG still has
``NumberOfOutputWaveguide=16`` output channels.
