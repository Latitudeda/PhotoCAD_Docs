Installation
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

To run the examples in this manual, install **PhotoCAD**, configure your license and choose a Python IDE. For detailed installation and activation steps, follow the user guide supplied of **PhotoCAD**.

System Requirements
--------------------------------------------

**PhotoCAD** requires a 64-bit operating system. The examples in this manual use Windows and Python 3.10. The following hardware specifications are provided for reference. Also check the system requirements of your Python IDE.

+----------------+---------------------+---------------------+
|                |Minimum              | Recommend           |
+================+=====================+=====================+
|RAM             |4GB RAM              | 16GB RAM            |
+----------------+---------------------+---------------------+
|CPU             |Main Stream CPU      | Multi-core CPU      |
+----------------+---------------------+---------------------+
| SSD            | 3GB                 |    5GB              |
+----------------+---------------------+---------------------+
|Display         | 1024x768            | 1920x1080           |
+----------------+---------------------+---------------------+
|Operating System| Windows 10/         | Latest 64-bit OS:   |
|                | macOS 10.13/        | Windows/            |
|                | Linux with Gnome/KDE| macOS/              |
|                |                     | Linux with Gnome/KDE|
+----------------+---------------------+---------------------+

Install a Python IDE
--------------------------------------------

The PhotoCAD Launcher supports `PyCharm <https://www.jetbrains.com/pycharm/>`_ and `Visual Studio Code <https://code.visualstudio.com/>`_. Install either IDE if you do not already have one. It is recommended that users use PyCharm as the IDE for **PhotoCAD**, which is available in the free Community Edition of PyCharm. This manual example and software interface is based on PyCharm 2026.1 (Community Edition) for Windows 11.

Install PhotoCAD and Configure the License
--------------------------------------------

Follow the installation instructions in the **PhotoCAD** user guide. Once the installation is complete, open **PIC Studio** to configure your license.

If you received a license file, import it as described in the user guide. Check the license information in **PIC Studio** to confirm that **PhotoCAD** is listed as a licensed product and that the license has not expired.

.. note::

   If a license error occurs, restart **PhotoCAD**. If the error persists, contact :doc:`technical support <../AboutUS>`.

PhotoCAD Workspace
--------------------------------------------

In the Launcher, select your IDE and create a workspace. See :doc:`Quick Start <../02_QuickStart/index>` for instructions on configuring the IDE, creating a workspace and running ``welcome.py`` to check the installation.

Each workspace has its own Python virtual environment. On Windows, you can find the following packages under ``Lib\site-packages`` in the workspace's virtual environment folder.

* ``fnpcell`` provides the functions and classes for defining PCells, placing components, routing connections and exporting layouts.
* ``gpdk`` is the generic process design kit. It includes technology definitions, photonic components and example scripts.

For example, if the workspace is named ``demo`` and its virtual environment is named ``.venv_demo``, the gpdk examples are in ``demo\.venv_demo\Lib\site-packages\gpdk\examples``.
