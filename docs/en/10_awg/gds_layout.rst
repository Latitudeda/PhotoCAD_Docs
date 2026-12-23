GDS Layout Generation
=====================

Use the 1 × 16 design from :doc:`quick_start` to generate a layout without
running the wavelength sweep. Set ``OnlyGDSOutputUnlock`` to ``True`` and
keep ``GDSImportUnlock`` enabled. The first value returned by ``AWGSIMA``
is the AWG cell. You can export it directly or place it in a larger circuit.

Export the AWG
--------------

Save the script as ``gds_layout.py`` and run it to write ``local/awg.gds``.
The model uses ``TECH.WG.SWG.C.WIRE`` for the ports and
``TECH.LAYER.SWG_COR`` for the core geometry. The call to ``model.copy()``
keeps the original settings available for the next call to ``make_awg()``.

.. code-block:: python

   from pathlib import Path

   import fnpcell.all as fp
   from awg_wizard.AWG_Simulation import AWGSIMA
   from gpdk.technology import get_technology

   TECH = get_technology()
   output = Path(__file__).resolve().parent / "local"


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

       # Generate the layout only
       "OnlyGDSOutputUnlock": True,
       "OnlyRawDataOutputUnlock": False,
       "AnalysisDataOutputUnlock": False,
       "SparaExtractUnlock": False,
       "PlotPictureUnlock": False,
       "GDSImportUnlock": True,
       "DataOutputFilePathSingle": str(output),
       "GDSFileOutFilePath": str(output),
   }

   def make_awg():
       output.mkdir(exist_ok=True)
       awg, _ = AWGSIMA(model.copy())
       return awg


   if __name__ == "__main__":
       awg = make_awg()
       print([port.name for port in awg.ports])
       fp.export_gds(awg, file=output / "awg.gds")

Locate the ports
----------------

.. figure:: image/gds_layout.png
   :width: 680px
   :align: center
   :alt: U-shaped AWG with the input on the left and a detail of the sixteen output ports numbered from right to left.

   The two star couplers connect through 45 array waveguides. Orange dots
   mark the port positions in the exported layout.

The script prints one input, ``In_0``, followed by ``Out_0`` through
``Out_15``. In this orientation, ``Out_0`` is the rightmost output.
The shorter tapers on either side of the output group have no ports.

In :doc:`pcell_integration`, you will import ``make_awg`` and connect a
straight waveguide to ``In_0``.
