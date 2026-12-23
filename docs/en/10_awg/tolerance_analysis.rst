Tolerance Analysis
==================

How far can a channel peak move when the fabricated width and film
thickness vary? Use ``ModelRunType=3`` to repeat the simulation with
different dimensions. This example follows channel 8 of the 1 × 16 AWG.

Choose the source of variation
------------------------------

``ErrorAnalysisType`` controls how width errors are shared by the
array arms. Film thickness is common to the arms within each trial.

* **1** applies one width error to all arms. This is useful for
  examining a shift of the transmission spectrum.
* **2** allows individual arm widths to vary. Differences between
  arms can disturb their relative phases and change the peak shape.
* **3** combines the common and individual width errors.

Run three trials
----------------

Save ``tolerance_analysis.py`` beside ``gds_layout.py`` from
:doc:`gds_layout`. Set ``ErrorAnalysisgNumber`` to the number of trials.
The common width and thickness error settings, ``ErrorWidth`` and
``ErrorHeight``, are in nm. ``VarWidth`` controls arm-to-arm variation
in modes 2 and 3.

.. code-block:: python

   from pathlib import Path
   import random
   from tempfile import mkdtemp

   import numpy as np
   from openpyxl import load_workbook
   from awg_wizard.AWG_Simulation import AWGSIMA
   from gds_layout import model, output

   output.mkdir(exist_ok=True)
   folder = Path(mkdtemp(prefix="tolerance_", dir=output))
   random.seed(42)
   np.random.seed(42)

   settings = dict(
       model,
       ModelRunType=3, OnlyGDSOutputUnlock=False, GDSImportUnlock=False,
       OnlyRawDataOutputUnlock=True, ErrorAnalysisgNumber=3, ErrorAnalysisType=1,
       ErrorWidth=2, VarWidth=1, ErrorHeight=1, DataOutputFilePathError=str(folder),
   )
   AWGSIMA(settings)
   print(folder)

   # Read channel 8 from the first input sheet of each trial.
   files = sorted(folder.glob("AWGRawData_ErrorAnalysisData_RunNumber_*.xlsx"))
   for file in files:
       book = load_workbook(file, read_only=True, data_only=True)
       rows = np.array(list(book.active.values)[1:], dtype=float)
       book.close()
       power = rows[:, 16]
       peak = rows[power.argmax(), 0] * 1000
       print(file.stem, f"{peak:.3f} nm")

Compare the sampled peaks
-------------------------

.. figure:: image/tolerance_analysis.png
   :width: 680px
   :align: center
   :alt: Three channel 8 spectra with two peaks near 1549.5 nm and one near 1550.4 nm.

   Each marker identifies the highest sampled power in one trial.
   The legend gives the corresponding wavelength.

Each run creates a new folder under ``local``. Open the ``input1`` sheet
of each trial workbook. Column A contains wavelengths in µm, followed
by a pair of power columns for each channel. Channel 8 uses column Q
for dBm, or index 16 in the NumPy array.

With the seeds shown above, the three peaks occur at 1549.568,
1550.360 and 1549.460 nm. The wavelength grid has a 0.036 nm step.
These three trials illustrate how to read the workbooks. Estimating
yield requires more trials and a defined acceptance range.
