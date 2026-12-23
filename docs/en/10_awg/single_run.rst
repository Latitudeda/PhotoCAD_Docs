Single Run
==========

A single run calculates the response of one AWG design over a range of
wavelengths. This example uses the :doc:`1 × 16 design <quick_start>`
with 45 array arms. It saves the spectrum, channel metrics and S-parameters
together so that you can compare them at the same wavelengths.

Choose the outputs
------------------

Set ``ModelRunType`` to ``1``. Keep ``OnlyGDSOutputUnlock`` and
``GDSImportUnlock`` off to run the simulation without generating a layout.

* ``AnalysisDataOutputUnlock=True`` with ``OnlyRawDataOutputUnlock=False``
  saves both the sampled powers and the calculated channel metrics.
* ``SparaExtractUnlock=True`` writes the port-to-port response to
  ``SparaMeterFilePath``.
* ``PlotPictureUnlock=False`` turns off the built-in line plot. The script
  uses the raw workbook to draw a channel map instead.

Run the simulation
------------------

Save the block as ``single_run.py`` and run it in the same environment as
:doc:`quick_start`. The script creates a separate folder under ``local``
for every run. Keep the scripts from the next two pages beside
``single_run.py``. They read ``local/last_run.txt`` to find the results.

.. code-block:: python

   from pathlib import Path
   from tempfile import mkdtemp

   import matplotlib.pyplot as plt
   from awg_wizard.AWG_Simulation import AWGSIMA
   import numpy as np
   from openpyxl import load_workbook

   root = Path(__file__).resolve().parent / "local"
   root.mkdir(exist_ok=True)
   output = Path(mkdtemp(prefix="run_", dir=root))

   model = {
       # Symmetric AWG, single run
       "ModelType": 2,
       "StructureType": 2,
       "ModelRunType": 1,
       "NeffGuideType": 2,
       "OrderOfDiffract": 78,
       "NumberOfInputWaveguide": 1,
       "NumberOfOutputWaveguide": 16,
       "NumberOfArrayWaveguide": 45,

       # Wavelengths and lengths in micrometers
       "CenterWavelength": 1.55,
       "ChannelSpacingOfRightRowlandCircle": 0.0008,
       "BandwidthOfSpetrum": 0.0144,
       "SampleNumberOfWavelength": 401,
       "PointNumberPerCenterDistance": 5,

       # Silicon waveguides in silica
       "MaterialOfWaveguide": "Si",
       "MaterialOfCladding": "SiO2",
       "MaterialOfSubstrate": "SiO2",
       "FilmHeight": 0.22,
       "WaveguideWidth": 0.45,
       "ArrayWaveguideWidth": 1.0,
       "InternalIndexUnlock": False,
       "ExternalMaterialPackage": False,

       # Apertures and pitch at the star couplers
       "CenterDistanceOfRightArrayWaveguide": 2.5,
       "ApertureOfRightArrayWaveguide": 2.2,
       "CenterDistanceOfInputWaveguide": 2.5,
       "ApertureOfInputWaveguide": 2.0,
       "CenterDistanceOfOutputWaveguide": 2.5,
       "ApertureOfOutputWaveguide": 2.0,
       "FakeRightArrayWaveguideNumberOfSingleSide": 5,
       "FakeOutputWaveguideNumberOfSingleSide": 3,
       "MaximumAngleOfLeftRowlandSector": 30,
       "MaximumAngleOfRightRowlandSector": 30,
       "MaximumAngleOfLeftHalfRowlandSector": 66,
       "MaximumAngleOfRightHalfRowlandSector": 66,

       # U-shaped array and tapers
       "LowlandCircleCenterDistance": 400,
       "LeastArrayWaveguideLength": 200,
       "RadiusOfBentWaveguide": 10,
       "RadiusOfLinkWaveguide": 10,
       "InternalArrayTaperLength": 10,
       "TaperWaveguideBuffer": 20,
       "LeftArrayTaperWaveguidelength": 20,
       "RightArrayTaperWaveguidelength": 20,
       "InputTaperWaveguidelength": 20,
       "OutputTaperWaveguidelength": 20,

       # Standard placement and a single input taper
       "ReverseRunUnlock": False,
       "PlaceSettingModelUnlock": False,
       "MMIFunctionUnlock": False,
       "MMICouplerWidthIN": 3,
       "MMICouplerLengthIN": 10,
       "MMITaperWidthIN": 0.8,

       # Write the spectra, performance metrics and S-parameters
       "OnlyGDSOutputUnlock": False,
       "OnlyRawDataOutputUnlock": False,
       "AnalysisDataOutputUnlock": True,
       "SparaExtractUnlock": True,
       "PlotPictureUnlock": False,
       "GDSImportUnlock": False,
       "DataOutputFilePathSingle": str(output),
       "SparaMeterFilePath": str(output),
   }


   AWGSIMA(model.copy())

   # Read wavelength and every dBm column from the first input sheet
   file, = output.glob("AWG_raw_data_*.xlsx")
   book = load_workbook(file, read_only=True, data_only=True)
   data = np.array(list(book.active.values)[1:], dtype=float)
   book.close()
   wavelength = data[:, 0] * 1000
   power = data[:, 2::2].T
   channels = np.arange(1, len(power) + 1)

   fig, ax = plt.subplots(figsize=(9, 4.6))
   image = ax.pcolormesh(wavelength, channels, power, shading="nearest",
                         cmap="viridis", vmin=-35, vmax=0)
   ax.set(xlabel="Wavelength (nm)", ylabel="Output channel", yticks=channels)
   fig.colorbar(image, ax=ax, label="Power (dBm)")
   fig.tight_layout()
   fig.savefig(output / "awg_channels.png", dpi=160)

   # Share this run with the two analysis scripts
   (root / "last_run.txt").write_text(output.name)
   print(output)
   plt.show()

Read the channel map
--------------------

.. figure:: image/awg_channels.png
   :width: 680px
   :align: center
   :alt: Sixteen rows of simulated power with the brightest region moving to higher wavelengths as the channel number increases.

   Each row represents one output. Follow a row to find its peak, or
   read down a column to compare all outputs at one wavelength.

The raw workbook has 401 wavelength samples. Its first column gives
wavelength in µm. Each output adds two columns, one in mW and one in dBm.
The slice ``data[:, 2::2]`` selects the dBm columns. The color scale
stops at −35 dBm. The workbook retains values below this limit.

The script prints the run folder. Open ``AWG_raw_parameter_*.xlsx`` to check
the design inputs. Continue to :doc:`spectrum_analysis` to read the
channel metrics or :doc:`s_parameter_export` to inspect the transmission
between two ports.
