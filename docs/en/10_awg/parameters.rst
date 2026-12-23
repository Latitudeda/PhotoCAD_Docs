Model Parameters
================

The :doc:`quick_start` script passes a single dictionary to ``AWGSIMA``.
The values below apply to that example. Keep the spelling and capitalization of the keys,
including ``BandwidthOfSpetrum`` and ``LowlandCircleCenterDistance``.

Use **µm** for lengths and wavelengths, **degrees** for sector angles and
integers for counts. For example, enter 0.8 nm as ``0.0008`` µm.

Model selection
---------------

``ModelType`` determines which quantities you supply and which the module
calculates. A symmetric design uses the same array geometry on both sides.
It can still have different numbers of inputs and outputs.

.. list-table::
   :header-rows: 1
   :widths: 16 29 55

   * - ModelType
     - Design
     - Main inputs
   * - ``1``
     - Symmetric
     - Arm length difference and Rowland radius
   * - ``2``
     - Symmetric
     - Diffraction order and channel spacing
   * - ``3``
     - Wavelength router
     - Matching input and output arrays
   * - ``4``
     - Asymmetric
     - Arm length difference and independent radii
   * - ``5``
     - Asymmetric
     - Diffraction order and independent channel spacings

Quick Start uses ``ModelType=2``. For this mode, supply the array pitch,
aperture and channel spacing on the right side. The module calculates
the corresponding values on the left.

``ModelRunType`` = ``1``
   Performs one simulation with the supplied parameter values.

``StructureType`` = ``2``
   Uses projected spacing for the array apertures. With ``1``, the
   positions are evenly spaced along the arc.

``NeffGuideType`` = ``2``
   Calculates the effective and group indices at the center wavelength
   and uses them to estimate the wavelength dependence. Mode ``1``
   calculates the effective index at each sampled wavelength.

Wavelengths and sampling
------------------------

.. figure:: image/awg_sampling.png
   :width: 700px
   :align: center
   :alt: The 14.4 nm simulation span and two central peaks about 0.8 nm apart, with dots at each wavelength sample.

   ``BandwidthOfSpetrum`` sets the full span around ``CenterWavelength``
   (dashed line). The right panel enlarges the two central peaks.
   Each dot is one sample, 0.036 nm from the next.

To see more points on each peak, increase ``SampleNumberOfWavelength``
while keeping the span fixed. To change the target distance between peaks,
adjust ``ChannelSpacingOfRightRowlandCircle``.

``CenterWavelength`` = ``1.55``
   Center of the simulated wavelength range, in µm.

``ChannelSpacingOfRightRowlandCircle`` = ``0.0008``
   Target spacing between adjacent output channels. The right side
   is the output side in the original GDS orientation.

``OrderOfDiffract`` = ``78``
   Diffraction order at the center wavelength. For ``ModelType=2`` the
   module uses the order and waveguide effective index to determine
   the length increment between adjacent arms.

``BandwidthOfSpetrum`` = ``0.0144``
   Full wavelength span of the simulation. The 16 channel centers span
   15 intervals of about 0.8 nm each. A 14.4 nm window leaves about
   1.2 nm beyond the outermost center on each side.

``SampleNumberOfWavelength`` = ``401``
   Number of samples including the two endpoints. Divide the full span
   by this count minus one to get the wavelength step.

``PointNumberPerCenterDistance`` = ``5``
   Spatial sampling density for the field calculation.

For this design, the calculated free spectral range is approximately
14.85 nm. The 14.4 nm window captures one set of channel peaks. A wider
window can include peaks from neighboring diffraction orders and interfere
with automatic peak detection.

Waveguides and star couplers
----------------------------

``NumberOfInputWaveguide``, ``NumberOfOutputWaveguide``, ``NumberOfArrayWaveguide``
   The example has 1 input, 16 outputs and 45 arms between the star
   couplers. Only the input and output waveguides provide external ports.

``WaveguideWidth``, ``ArrayWaveguideWidth``, ``FilmHeight``
   The access waveguides and bends are 0.45 µm wide. The straight array
   sections are 1 µm wide. The silicon film is 0.22 µm thick.

``MaterialOfWaveguide``, ``MaterialOfCladding``, ``MaterialOfSubstrate``
   The core is ``"Si"``. The cladding and substrate are both ``"SiO2"``.
   The example uses the built-in material equations with
   ``InternalIndexUnlock=False`` and ``ExternalMaterialPackage=False``.

.. figure:: image/awg_apertures.png
   :width: 680px
   :align: center
   :alt: Centerlines of two array tapers are 2.5 µm apart. Each opening is 2.2 µm wide, leaving a 0.3 µm gap.

   At the center of the array, ``CenterDistanceOfRightArrayWaveguide``
   measures the pitch between dashed centerlines.
   ``ApertureOfRightArrayWaveguide`` measures the width of one taper
   where it meets the star coupler.

The gap at the openings is approximately 2.5 − 2.2 = 0.3 µm.
Increasing the aperture width at a fixed pitch narrows this gap.

.. list-table::
   :header-rows: 1
   :widths: 22 78

   * - Location
     - Pitch and aperture width
   * - Array
     - ``CenterDistanceOfRightArrayWaveguide`` = ``2.5``

       ``ApertureOfRightArrayWaveguide`` = ``2.2``
   * - Input
     - ``CenterDistanceOfInputWaveguide`` = ``2.5``

       ``ApertureOfInputWaveguide`` = ``2.0``
   * - Output
     - ``CenterDistanceOfOutputWaveguide`` = ``2.5``

       ``ApertureOfOutputWaveguide`` = ``2.0``

``FakeRightArrayWaveguideNumberOfSingleSide`` and ``FakeOutputWaveguideNumberOfSingleSide``
   Add 5 dummy tapers at each edge of the array and 3 at each edge of
   the output group. In this symmetric example the input side uses the
   same counts.

``MaximumAngleOfLeftRowlandSector`` and ``MaximumAngleOfRightRowlandSector``
   Set the sector angle limits to 30 degrees on both sides.
   ``MaximumAngleOfLeftHalfRowlandSector`` and
   ``MaximumAngleOfRightHalfRowlandSector`` set the corresponding
   half-Rowland sector limits to 66 degrees.

Array layout
------------

.. figure:: image/awg_bend.png
   :width: 680px
   :align: center
   :alt: A 0.45 µm waveguide bends through 90 degrees and widens to 1 µm over a 10 µm taper.

   Detail of the innermost arm. The dashed lines meet at the center
   of the bend. ``RadiusOfBentWaveguide`` measures the distance from
   that point to the waveguide centerline.

Follow the bend into the straight section. The width changes from
``WaveguideWidth`` (0.45 µm) to ``ArrayWaveguideWidth`` (1 µm) over
``InternalArrayTaperLength`` (10 µm). The taper length and bend radius
are independent, even though both are 10 µm here.

``LowlandCircleCenterDistance`` = ``400``
   Distance between the centers of the two Rowland circles.

``LeastArrayWaveguideLength`` = ``200``
   Minimum array waveguide length. Successive arms increase in length
   by ``DifferenceLength``.

``RadiusOfBentWaveguide`` and ``RadiusOfLinkWaveguide``
   Set the bend radii in the U-shaped array and in the connections
   to the star couplers. Both are 10 µm.

``InternalArrayTaperLength`` and ``TaperWaveguideBuffer``
   A 10 µm taper connects the straight array section to the narrower
   bend. A 20 µm straight section separates the star coupler taper
   from the connecting bend.

``LeftArrayTaperWaveguidelength`` and ``RightArrayTaperWaveguidelength``
   Lengths of the array tapers at the two star couplers. Both are 20 µm.

``InputTaperWaveguidelength`` and ``OutputTaperWaveguidelength``
   Lengths of the input and output access tapers. Both are 20 µm.

Technology and optional features
--------------------------------

``PDK_TYPE`` = ``"CUSTOM"``
   Takes ``WaveguideType`` and ``CoreLayer`` directly from the technology.
   The example uses ``TECH.WG.SWG.C.WIRE`` and ``TECH.LAYER.SWG_COR``.
   With ``CladdingLayer=None``, the layout has no separate cladding layer.

``ETCH_TYPE`` = ``1``
   Selects the etch configuration for this layout. Keep the three
   cladding width settings (``CLADDING_WIDTH1``, ``CLADDING_WIDTH2``,
   ``CLADDING_WIDTH3``) and the width setting ``DRC_Width`` in the
   dictionary. The layout generator reads these keys even when the
   cladding layer is omitted.

``ReverseRunUnlock`` and ``PlaceSettingModelUnlock``
   Both are ``False`` for forward propagation and automatic waveguide
   placement.

``MMIFunctionUnlock`` = ``False``
   Uses a single input taper. The layout generator still reads
   ``MMICouplerWidthIN``, ``MMICouplerLengthIN`` and ``MMITaperWidthIN``,
   so keep these entries even when the MMI is disabled.

Output settings
---------------

``AnalysisDataOutputUnlock`` and ``OnlyRawDataOutputUnlock``
   Set the first to ``True`` and the second to ``False`` to write both raw
   spectra and channel metrics to ``DataOutputFilePathSingle``.

``PlotPictureUnlock`` and ``SparaExtractUnlock``
   The example enables the spectrum plot and leaves S-parameter
   extraction off. The script saves the plotted figure with Matplotlib.

``GDSImportUnlock`` and ``OnlyGDSOutputUnlock``
   In the single run, ``GDSImportUnlock=True`` writes a GDS file to
   ``GDSFileOutFilePath``. Leave ``OnlyGDSOutputUnlock=False`` to run
   the simulation as well. With the latter set to ``True``, the call
   returns the AWG cell and model data for use in a layout.

Calculated values
-----------------

``AWGSIMA`` updates the model dictionary during the calculation. For the
symmetric design in Quick Start, the parameter workbook reports the
following values.

.. list-table::
   :header-rows: 1
   :widths: 51 49

   * - Key
     - Calculated value
   * - ``DifferenceLength``
     - 43.916 µm between adjacent arms
   * - ``RadiusOfLeftRowlandCircle``
     - 213.256 µm on the input side
   * - ``RadiusOfRightRowlandCircle``
     - 213.256 µm on the output side
   * - ``FreeSpetrumRange``
     - 0.014848 µm (about 14.85 nm)
