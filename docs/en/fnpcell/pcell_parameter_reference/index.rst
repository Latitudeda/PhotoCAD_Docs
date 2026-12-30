PCell Parameter Reference
=========================

The entries follow the declaration order in ``fnpcell/lang/params.pyi``.
Each example shows a field in an ``fp.PCell`` class. In the signatures,
``...`` as a default means the argument is unset. The bounds ``min``
and ``max`` are inclusive. Use ``invalid`` to exclude specific values.

The examples use ``import fnpcell.all as fp`` and ``TECH = get_technology()``.
Import ``Sequence`` from ``typing`` and ``pi`` from ``math`` where needed.

BooleanParam
------------

Switch a feature on or off in build().

.. code-block:: python

   def BooleanParam(
       default: Optional[bool] = ...,
       default_factory: Union[str, Callable[[], Any]] = ...,
       locked: bool = False,
       repr: Optional[bool] = None,
       title: Optional[str] = None,
       doc: Optional[str] = None,
   ) -> Any: ...

**Example**

.. code-block:: python

   show_label: bool = fp.BooleanParam(default=True)

LayerParam
----------

Select a drawing layer by its technology object.

.. code-block:: python

   def LayerParam(
       default: Optional[ILayer] = ...,
       default_factory: Union[str, Callable[[], Any]] = ...,
       locked: bool = False,
       repr: Optional[bool] = None,
       title: Optional[str] = None,
       doc: Optional[str] = None,
   ) -> Any: ...

**Example**

.. code-block:: python

   layer: fp.ILayer = fp.LayerParam(default=TECH.LAYER.M1_DRW)

WaveguideTypeParam
------------------

Select the waveguide cross section used along a curve.

.. code-block:: python

   def WaveguideTypeParam(
       type: Type[IWaveguideType] = IWaveguideType,
       default: Optional[IWaveguideType] = ...,
       default_factory: Union[str, Callable[[], Any]] = ...,
       locked: bool = False,
       repr: Optional[bool] = None,
       title: Optional[str] = None,
       doc: Optional[str] = None,
   ) -> Any: ...

**Example**

.. code-block:: python

   wg: fp.IWaveguideType = fp.WaveguideTypeParam(default=TECH.WG.FWG.C.WIRE)

MetalLineTypeParam
------------------

Use one metal line type along the entire trace.

.. code-block:: python

   def MetalLineTypeParam(
       type: Type[IMetalLineType] = IMetalLineType,
       default: Optional[IMetalLineType] = ...,
       default_factory: Union[str, Callable[[], Any]] = ...,
       locked: bool = False,
       repr: Optional[bool] = None,
       title: Optional[str] = None,
       doc: Optional[str] = None,
   ) -> Any: ...

**Example**

.. code-block:: python

   metal: fp.IMetalLineType = fp.MetalLineTypeParam(default=TECH.METAL.M2.W20)

MetalLineTypeSpecParam
----------------------

Specify one metal line type or a sequence of (distance, type) pairs for a route.

.. code-block:: python

   def MetalLineTypeSpecParam(
       type: Optional[Type[IMetalLineType]] = None,
       default: Optional[IMetalLineType] = ...,
       default_factory: Union[str, Callable[[], Any]] = ...,
       locked: bool = False,
       repr: Optional[bool] = None,
       title: Optional[str] = None,
       doc: Optional[str] = None,
   ) -> Any: ...

**Example**

.. code-block:: python

   spec: fp.IMetalLineTypeSpec = fp.MetalLineTypeSpecParam(default=TECH.METAL.M2.W20)

AnchorParam
-----------

Choose which point of a line lies at the local origin.

.. code-block:: python

   def AnchorParam(
       default: Optional[Anchor] = ...,
       default_factory: Union[str, Callable[[], Any]] = ...,
       locked: bool = False,
       repr: Optional[bool] = None,
       title: Optional[str] = None,
       doc: Optional[str] = None,
   ) -> Any: ...

**Example**

.. code-block:: python

   anchor: fp.Anchor = fp.AnchorParam(default=fp.Anchor.START)

PositionParam
-------------

Specify a single point as an (x, y) pair in µm.

.. code-block:: python

   def PositionParam(
       default: Optional[Tuple[float, float]] = ...,
       default_factory: Union[str, Callable[[], Any]] = ...,
       locked: bool = False,
       repr: Optional[bool] = None,
       title: Optional[str] = None,
       doc: Optional[str] = None,
   ) -> Any: ...

**Example**

.. code-block:: python

   start: fp.Point2D = fp.PositionParam(default=(0, 0))

PointsParam
-----------

Supply an ordered sequence of points. Here at least one control point is required.

.. code-block:: python

   def PointsParam(
       min_count: Optional[int] = None,
       default: Optional[Sequence[Point2D]] = ...,
       default_factory: Union[str, Callable[[], Any]] = ...,
       locked: bool = False,
       repr: Optional[bool] = None,
       title: Optional[str] = None,
       doc: Optional[str] = None,
   ) -> Any: ...

**Example**

.. code-block:: python

   controls: Sequence[fp.Point2D] = fp.PointsParam(min_count=1, default=[(12, 10)])

PortOptionsParam
----------------

Assign a name to each port or use None to disable a port while retaining its position in the sequence.

.. code-block:: python

   def PortOptionsParam(
       count: Optional[int] = None,
       default: Optional[IPortOptions] = ...,
       default_factory: Union[str, Callable[[], Any]] = ...,
       locked: bool = False,
       repr: bool = False,
       title: Optional[str] = None,
       doc: Optional[str] = None,
   ) -> Any: ...

**Example**

.. code-block:: python

   names: fp.IPortOptions = fp.PortOptionsParam(count=2, default=("input", None))

TransformParam
--------------

Deprecated. PCell already provides transform. Use the identity transform if an explicit default is needed.

.. code-block:: python

   def TransformParam() -> Any: ...

**Example**

.. code-block:: python

   transform: fp.Affine2D = fp.Affine2D.identity()

TextParam
---------

Store text such as a label caption.

.. code-block:: python

   def TextParam(
       default: Optional[str] = ...,
       default_factory: Union[str, Callable[[], Any]] = ...,
       locked: bool = False,
       repr: Optional[bool] = None,
       title: Optional[str] = None,
       doc: Optional[str] = None,
   ) -> Any: ...

**Example**

.. code-block:: python

   caption: str = fp.TextParam(default="A")

NameParam
---------

Set the default cell name.

.. code-block:: python

   def NameParam(
       default: Optional[str] = ...,
       default_factory: Union[str, Callable[[], Any]] = ...,
       repr: Optional[bool] = None,
       locked: bool = False,
       title: Optional[str] = None,
       doc: Optional[str] = None,
   ) -> Any: ...

**Example**

.. code-block:: python

   name: str = fp.NameParam(default="pad_a")

NameListParam
-------------

Select two existing ports by name.

.. code-block:: python

   def NameListParam(
       min_count: Optional[int] = None,
       max_count: Optional[int] = None,
       count: Optional[int] = None,
       default: Optional[Sequence[str]] = ...,
       default_factory: Union[str, Callable[[], Any]] = ...,
       locked: bool = False,
       repr: Optional[bool] = None,
       title: Optional[str] = None,
       doc: Optional[str] = None,
   ) -> Any: ...

**Example**

.. code-block:: python

   selected: Sequence[str] = fp.NameListParam(count=2, default=("op_1", "op_3"))

CurveParam
----------

Accept a curve as the centerline of a trace.

.. code-block:: python

   def CurveParam(
       default: Optional[str] = ...,
       default_factory: Union[str, Callable[[], Any]] = ...,
       repr: Optional[bool] = None,
       locked: bool = False,
       title: Optional[str] = None,
       doc: Optional[str] = None,
   ) -> Any: ...

**Example**

.. code-block:: python

   centerline: fp.ICurve = fp.CurveParam()

ShapeParam
----------

Accept a closed shape such as a pad outline.

.. code-block:: python

   def ShapeParam(
       default: Optional[str] = ...,
       default_factory: Union[str, Callable[[], Any]] = ...,
       repr: Optional[bool] = None,
       locked: bool = False,
       title: Optional[str] = None,
       doc: Optional[str] = None,
   ) -> Any: ...

**Example**

.. code-block:: python

   outline: fp.IShape = fp.ShapeParam()

DeviceParam
-----------

Require a device with two optical ports. Use pin_count to check electrical pins separately.

.. code-block:: python

   def DeviceParam(
       type: Optional[_Type] = ICellRef,
       factory: Optional[Type[ICellRef]] = None,
       port_count: Optional[int] = None,
       pin_count: Optional[int] = None,
       default: Optional[ICellRef] = ...,
       default_factory: Union[str, Callable[[], Any]] = ...,
       locked: bool = False,
       repr: Optional[bool] = None,
       title: Optional[str] = None,
       doc: Optional[str] = None,
   ) -> Any: ...

**Example**

.. code-block:: python

   device: fp.IDevice = fp.DeviceParam(port_count=2)

PathControlParam
----------------

Guide a route with waypoints or constraints such as fp.until_x(40).

.. code-block:: python

   def PathControlParam(
       default: Optional[IPathControl] = (),
       default_factory: Union[str, Callable[[], Any]] = ...,
       locked: bool = False,
       repr: Optional[bool] = None,
       title: Optional[str] = None,
       doc: Optional[str] = None,
   ) -> Any: ...

**Example**

.. code-block:: python

   path_control: fp.IPathControl = fp.PathControlParam()

FloatParam
----------

Allow a vertical offset from −5 to 5 µm, including zero.

.. code-block:: python

   def FloatParam(
       min: Optional[float] = None,
       max: Optional[float] = None,
       invalid: Optional[Collection[float]] = None,
       default: Optional[float] = ...,
       default_factory: Union[str, Callable[[], Any]] = ...,
       locked: bool = False,
       repr: Optional[bool] = None,
       title: Optional[str] = None,
       doc: Optional[str] = None,
   ) -> Any: ...

**Example**

.. code-block:: python

   offset: float = fp.FloatParam(default=0, min=-5, max=5)

IntParam
--------

Allow steps of −2, −1, 1 or 2. The ``invalid`` list excludes zero.

.. code-block:: python

   def IntParam(
       min: Optional[int] = None,
       max: Optional[int] = None,
       invalid: Optional[Collection[int]] = None,
       default: Optional[int] = ...,
       default_factory: Union[str, Callable[[], Any]] = ...,
       locked: bool = False,
       repr: Optional[bool] = None,
       title: Optional[str] = None,
       doc: Optional[str] = None,
   ) -> Any: ...

**Example**

.. code-block:: python

   step: int = fp.IntParam(default=1, min=-2, max=2, invalid=[0])

PositiveFloatParam
------------------

Require a pad size greater than zero.

.. code-block:: python

   def PositiveFloatParam(
       min: Optional[float] = None,
       max: Optional[float] = None,
       invalid: Optional[Collection[float]] = None,
       default: Optional[float] = ...,
       default_factory: Union[str, Callable[[], Any]] = ...,
       locked: bool = False,
       repr: Optional[bool] = None,
       title: Optional[str] = None,
       doc: Optional[str] = None,
   ) -> Any: ...

**Example**

.. code-block:: python

   size: float = fp.PositiveFloatParam(default=10)

NonNegFloatParam
----------------

Allow adjacent pads to touch when the gap is zero.

.. code-block:: python

   def NonNegFloatParam(
       min: float = 0,
       max: Optional[float] = None,
       invalid: Optional[Collection[float]] = None,
       default: Optional[float] = ...,
       default_factory: Union[str, Callable[[], Any]] = ...,
       locked: bool = False,
       repr: Optional[bool] = None,
       title: Optional[str] = None,
       doc: Optional[str] = None,
   ) -> Any: ...

**Example**

.. code-block:: python

   gap: float = fp.NonNegFloatParam(default=0)

PositiveIntParam
----------------

Require at least one column of contacts.

.. code-block:: python

   def PositiveIntParam(
       min: Optional[int] = None,
       max: Optional[int] = None,
       invalid: Optional[Collection[int]] = None,
       default: Optional[int] = ...,
       default_factory: Union[str, Callable[[], Any]] = ...,
       locked: bool = False,
       repr: Optional[bool] = None,
       title: Optional[str] = None,
       doc: Optional[str] = None,
   ) -> Any: ...

**Example**

.. code-block:: python

   columns: int = fp.PositiveIntParam(default=4)

NonNegIntParam
--------------

Allow zero extra rows when the base array is sufficient.

.. code-block:: python

   def NonNegIntParam(
       min: int = 0,
       max: Optional[int] = None,
       invalid: Optional[Collection[int]] = None,
       default: Optional[int] = ...,
       default_factory: Union[str, Callable[[], Any]] = ...,
       locked: bool = False,
       repr: Optional[bool] = None,
       title: Optional[str] = None,
       doc: Optional[str] = None,
   ) -> Any: ...

**Example**

.. code-block:: python

   extra_rows: int = fp.NonNegIntParam(default=0)

DegreeParam
-----------

Specify an angle and its bounds in degrees.

.. code-block:: python

   def DegreeParam(
       min: Optional[float] = None,
       max: Optional[float] = None,
       invalid: Optional[Collection[float]] = None,
       default: Optional[float] = ...,
       default_factory: Union[str, Callable[[], Any]] = ...,
       locked: bool = False,
       repr: Optional[bool] = None,
       title: Optional[str] = None,
       doc: Optional[str] = None,
   ) -> Any: ...

**Example**

.. code-block:: python

   angle: float = fp.DegreeParam(default=90, min=30, max=180)

RadiansParam
------------

Specify an angle and its bounds in radians.

.. code-block:: python

   def RadiansParam(
       min: Optional[float] = None,
       max: Optional[float] = None,
       invalid: Optional[Collection[float]] = None,
       default: Optional[float] = ...,
       default_factory: Union[str, Callable[[], Any]] = ...,
       locked: bool = False,
       repr: Optional[bool] = None,
       title: Optional[str] = None,
       doc: Optional[str] = None,
   ) -> Any: ...

**Example**

.. code-block:: python

   angle: float = fp.RadiansParam(default=pi / 2, min=pi / 6, max=pi)
