AWG
===

PhotoCAD can generate an arrayed waveguide grating (AWG) layout,
simulate how it separates wavelengths and analyze the output channels
from the same Python model. The example below uses a **1 × 16 AWG**
with a center wavelength of 1550 nm and a target channel spacing of
0.8 nm.

The Python excerpts show which settings change at each step. They
assume an existing AWG model with the waveguide geometry, material
properties and output paths already defined.

Layout Generation
-----------------

Set the number of inputs, outputs and array waveguides. To inspect
the layout before running a simulation, generate the AWG cell and
export it directly to GDS.

.. code-block:: python

   import fnpcell.all as fp
   from awg_wizard.AWG_Simulation import AWGSIMA

   model.update(
       NumberOfInputWaveguide=1,
       NumberOfOutputWaveguide=16,
       NumberOfArrayWaveguide=45,
       OnlyGDSOutputUnlock=True,
       GDSImportUnlock=True,
   )
   awg, _ = AWGSIMA(model.copy())
   fp.export_gds(awg, file="awg.gds")

.. image:: image/awg_layout_view.png
   :width: 680px
   :align: center
   :alt: PhotoCAD Layout View of the 45 array waveguides linking the two star couplers.

The 45 array waveguides connect the two star couplers. The input
is on the left and the 16 outputs are on the right. This PhotoCAD
Layout View shows only the waveguide core layer.

Spectrum Simulation
-------------------

To check which wavelengths reach each output, run a wavelength sweep
without regenerating the layout. The model uses micrometers for
wavelength and channel spacing. This sweep samples 401 wavelengths
from 1542.8 to 1557.2 nm.

.. code-block:: python

   model.update(
       ModelRunType=1,
       CenterWavelength=1.55,
       ChannelSpacingOfRightRowlandCircle=0.0008,
       BandwidthOfSpetrum=0.0144,
       SampleNumberOfWavelength=401,
       OnlyGDSOutputUnlock=False,
       GDSImportUnlock=False,
       PlotPictureUnlock=True,
       AnalysisDataOutputUnlock=True,
       OnlyRawDataOutputUnlock=False,
   )
   AWGSIMA(model.copy())

.. image:: image/awg_spectrum.png
   :width: 680px
   :align: center
   :alt: Simulated transmission spectra of 16 AWG outputs around 1550 nm.

Each curve shows the simulated power at one output. The two central
channels peak at 1549.604 nm and 1550.396 nm.

Data Analysis
-------------

PhotoCAD exports the sampled power and calculated channel metrics
to Excel. You can use Python to compare insertion loss, center
wavelength, channel spacing, 3 dB bandwidth and crosstalk across
designs. For example, read the 15 spacings between adjacent channels
from the processed workbook for this run.

.. code-block:: python

   from pathlib import Path
   from statistics import mean
   from openpyxl import load_workbook

   output = Path(model["DataOutputFilePathSingle"])
   file, = output.glob("AWG_process_data_*.xlsx")  # One run in this folder
   book = load_workbook(file, read_only=True, data_only=True)
   rows = book["通道间隔"].iter_rows(min_row=2, max_row=16, values_only=True)
   spacing = [row[1] for row in rows]
   book.close()
   print(f"Mean channel spacing: {mean(spacing):.4f} nm")

.. image:: image/awg_metrics.png
   :width: 680px
   :align: center
   :alt: Insertion loss by channel and spacing between neighboring peaks against the 0.8 nm target.

In this simulation, the mean channel spacing was **0.7968 nm**.
The outer channels showed higher insertion loss than those near the
center.

.. note::

   If you would like to use PhotoCAD for AWG design, simulation or
   data analysis, please contact us.
