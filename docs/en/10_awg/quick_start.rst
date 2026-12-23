Quick Start
===========

Run a single simulation of the :doc:`1 × 16 AWG <introduction>` and
export its layout. The script uses the GPDK waveguide type and core layer.
It plots one transmission curve per output channel.

Run the example
---------------

Save the complete block as ``quick_start.py`` in a PhotoCAD project. Select
a Python environment with ``awg_wizard``, ``gpdk``, ``fnpcell``, ``matplotlib``
and ``openpyxl`` installed. Run the file from your IDE or run
``python quick_start.py`` from the script directory.

The model uses micrometers for wavelengths. A center wavelength of
``1.55`` and a span of ``0.0144`` cover 1542.8 to 1557.2 nm. The 401
samples give a step of 0.036 nm, fine enough to resolve the 0.8 nm
channel spacing.

.. code-block:: python

   from pathlib import Path

   import matplotlib.pyplot as plt
   from awg_wizard.AWG_Simulation import AWGSIMA
   from gpdk.technology import get_technology

   TECH = get_technology()
   output = Path(__file__).resolve().parent / "local"
   output.mkdir(exist_ok=True)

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

       # Use the GPDK waveguide and core layer
       "PDK_TYPE": "CUSTOM",
       "ETCH_TYPE": 1,
       "WaveguideType": TECH.WG.SWG.C.WIRE,
       "CoreLayer": TECH.LAYER.SWG_COR,
       "CladdingLayer": None,
       "CLADDING_WIDTH1": 3,
       "CLADDING_WIDTH2": 8,
       "CLADDING_WIDTH3": 9,
       "DRC_Width": 0.2,

       # Standard placement and a single input taper
       "ReverseRunUnlock": False,
       "PlaceSettingModelUnlock": False,
       "MMIFunctionUnlock": False,
       "MMICouplerWidthIN": 3,
       "MMICouplerLengthIN": 10,
       "MMITaperWidthIN": 0.8,

       # Plot the spectrum and save the workbooks and layout
       "OnlyGDSOutputUnlock": False,
       "OnlyRawDataOutputUnlock": False,
       "AnalysisDataOutputUnlock": True,
       "SparaExtractUnlock": False,
       "PlotPictureUnlock": True,
       "GDSImportUnlock": True,
       "DataOutputFilePathSingle": str(output),
       "GDSFileOutFilePath": str(output),
   }

   with plt.ion():
       AWGSIMA(model)

   ax = plt.gca()
   ax.xaxis.set_major_formatter(lambda x, pos: f"{1000 * x:.0f}")
   ax.set(xlabel="Wavelength (nm)", ylabel="Power (dBm)", ylim=(-35, 0))
   ax.set_title("1 × 16 AWG transmission", fontfamily="DejaVu Sans")
   ax.grid(alpha=0.2)
   ax.figure.set_size_inches(9, 4)
   ax.figure.tight_layout()
   ax.figure.savefig(output / "spectrum.png", dpi=160)
   print(output)
   plt.show()

Check the spectrum
------------------

.. figure:: image/awg_spectrum.png
   :alt: Sixteen transmission peaks between 1544 and 1556 nm with a nominal spacing of 0.8 nm.
   :align: center
   :width: 720px

   Simulated output power for the 16 channels. The plot shows the
   upper 35 dB of the response.

Look for 16 peaks. The two central peaks fall on either side of 1550 nm.
In this run the first and last peaks are at 1544.024 and 1555.976 nm.
The average spacing is 0.7968 nm, close to the 0.8 nm design value.

Find the output files
---------------------

The script prints the path to its ``local`` folder. The workbooks and GDS
file include a timestamp in place of ``*``.

``spectrum.png``
   The figure above. Running the script again replaces this image.

``AWG_raw_data_*.xlsx``
   Wavelength in µm and power in mW and dBm for each output channel.

``AWG_raw_parameter_*.xlsx``
   The dimensions and optical parameters used in the simulation.

``AWG_process_data_*.xlsx``
   Insertion loss, 3 dB bandwidth, crosstalk, channel spacing and
   center wavelengths.

``AWGGDS_*.gds``
   The layout with input ``In_0`` and outputs ``Out_0`` through ``Out_15``.

Open the parameter workbook and find ``DifferenceLength``. The model
calculates this value from the design inputs. :doc:`parameters` explains
which inputs determine the geometry.
