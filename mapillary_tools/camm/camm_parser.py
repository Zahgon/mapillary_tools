# Copyright (c) Meta Platforms, Inc. and affiliates.
#
# This source code is licensed under the BSD license found in the
# LICENSE file in the root directory of this source tree.

# pyre-ignore-all-errors[5, 11, 16, 21, 24, 58]
from __future__ import annotations

import abc
import dataclasses
import io
import logging
import typing as T
from enum import Enum

import construct as C
from typing_extensions import TypeIs

from .. import geo, telemetry
from ..mp4.mp4_sample_parser import MovieBoxParser, Sample, TrackBoxParser


LOG = logging.getLogger(__name__)
# All fields are little-endian
_Float = C.Float32l
_Double = C.Float64l


TelemetryMeasurement = T.Union[
    geo.Point,
    telemetry.TimestampedMeasurement,
]


# Camera Motion Metadata Spec https://developers.google.com/streetview/publish/camm-spec
class CAMMType(Enum):
    ANGLE_AXIS = 0
    EXPOSURE_TIME = 1
    GYRO = 2
    ACCELERATION = 3
    POSITION = 4
    MIN_GPS = 5
    GPS = 6
    MAGNETIC_FIELD = 7


TTelemetry = T.TypeVar("TTelemetry", bound=TelemetryMeasurement)


@dataclasses.dataclass
class CAMMInfo:
    # None indicates the data has been extracted,
    # while [] indicates extracetd but no data point found
    mini_gps: list[geo.Point] | None = None
    gps: list[telemetry.CAMMGPSPoint] | None = None
    accl: list[telemetry.AccelerationData] | None = None
    gyro: list[telemetry.GyroscopeData] | None = None
    magn: list[telemetry.MagnetometerData] | None = None
    make: str = ""
    model: str = ""


def extract_camm_info(fp: T.BinaryIO, telemetry_only: bool = False) -> CAMMInfo | None:
    pass


def extract_camera_make_and_model(fp: T.BinaryIO) -> tuple[str, str]:
    pass


class CAMMSampleEntry(abc.ABC, T.Generic[TTelemetry]):
    serialized_camm_type: CAMMType

    telemetry_cls_type: T.Type[TTelemetry]

    construct: C.Struct

    @classmethod
    def serializable(cls, data: T.Any, throw: bool = False) -> TypeIs[TTelemetry]:
        # Use "is" for exact type match, instead of isinstance
        if type(data) is cls.telemetry_cls_type:
            return True

        if throw:
            raise TypeError(
                f"{cls} can not serialize {type(data)}: expect {cls.telemetry_cls_type}"
            )

        return False

    @classmethod
    @abc.abstractmethod
    def serialize(cls, data: TTelemetry) -> bytes:
        raise NotImplementedError

    @classmethod
    @abc.abstractmethod
    def deserialize(cls, sample: Sample, data: T.Any) -> TTelemetry:
        raise NotImplementedError


class MinGPSSampleEntry(CAMMSampleEntry):
    serialized_camm_type = CAMMType.MIN_GPS

    telemetry_cls_type = geo.Point

    construct = _Double[3]  # type: ignore

    @classmethod
    def deserialize(cls, sample: Sample, data: T.Any) -> geo.Point:
        return geo.Point(
            time=sample.exact_time,
            lat=data[0],
            lon=data[1],
            alt=data[2],
            angle=None,
        )

    @classmethod
    def serialize(cls, data: geo.Point) -> bytes:
        cls.serializable(data, throw=True)

        return CAMMSampleData.build(
            {
                "type": cls.serialized_camm_type.value,
                "data": [
                    data.lat,
                    data.lon,
                    -1.0 if data.alt is None else data.alt,
                ],
            }
        )


class GPSSampleEntry(CAMMSampleEntry):
    serialized_camm_type: CAMMType = CAMMType.GPS

    telemetry_cls_type = telemetry.CAMMGPSPoint

    construct = C.Struct(
        "time_gps_epoch" / _Double,  # type: ignore
        "gps_fix_type" / C.Int32sl,  # type: ignore
        "latitude" / _Double,  # type: ignore
        "longitude" / _Double,  # type: ignore
        "altitude" / _Float,  # type: ignore
        "horizontal_accuracy" / _Float,  # type: ignore
        "vertical_accuracy" / _Float,  # type: ignore
        "velocity_east" / _Float,  # type: ignore
        "velocity_north" / _Float,  # type: ignore
        "velocity_up" / _Float,  # type: ignore
        "speed_accuracy" / _Float,  # type: ignore
    )

    @classmethod
    def deserialize(cls, sample: Sample, data: T.Any) -> telemetry.CAMMGPSPoint:
        return telemetry.CAMMGPSPoint(
            time=sample.exact_time,
            lat=data.latitude,
            lon=data.longitude,
            alt=data.altitude,
            angle=None,
            time_gps_epoch=data.time_gps_epoch,
            gps_fix_type=data.gps_fix_type,
            horizontal_accuracy=data.horizontal_accuracy,
            vertical_accuracy=data.vertical_accuracy,
            velocity_east=data.velocity_east,
            velocity_north=data.velocity_north,
            velocity_up=data.velocity_up,
            speed_accuracy=data.speed_accuracy,
        )

    @classmethod
    def serialize(cls, data: telemetry.CAMMGPSPoint) -> bytes:
        cls.serializable(data, throw=True)

        return CAMMSampleData.build(
            {
                "type": cls.serialized_camm_type.value,
                "data": {
                    "time_gps_epoch": data.time_gps_epoch,
                    "gps_fix_type": data.gps_fix_type,
                    "latitude": data.lat,
                    "longitude": data.lon,
                    "altitude": -1.0 if data.alt is None else data.alt,
                    "horizontal_accuracy": data.horizontal_accuracy,
                    "vertical_accuracy": data.vertical_accuracy,
                    "velocity_east": data.velocity_east,
                    "velocity_north": data.velocity_north,
                    "velocity_up": data.velocity_up,
                    "speed_accuracy": data.speed_accuracy,
                },
            }
        )


class GoProGPSSampleEntry(CAMMSampleEntry):
    serialized_camm_type: CAMMType = CAMMType.MIN_GPS

    telemetry_cls_type = telemetry.GPSPoint

    construct = _Double[3]  # type: ignore

    @classmethod
    def deserialize(cls, sample: Sample, data: T.Any) -> telemetry.GPSPoint:
        raise NotImplementedError("Deserializing GoPro GPS Point is not supported")

    @classmethod
    def serialize(cls, data: telemetry.GPSPoint) -> bytes:
        cls.serializable(data, throw=True)

        return CAMMSampleData.build(
            {
                "type": cls.serialized_camm_type.value,
                "data": [
                    data.lat,
                    data.lon,
                    -1.0 if data.alt is None else data.alt,
                ],
            }
        )


class AccelerationSampleEntry(CAMMSampleEntry):
    serialized_camm_type: CAMMType = CAMMType.ACCELERATION

    telemetry_cls_type = telemetry.AccelerationData

    construct: C.Struct = _Float[3]  # type: ignore

    @classmethod
    def deserialize(cls, sample: Sample, data: T.Any) -> telemetry.AccelerationData:
        return telemetry.AccelerationData(
            time=sample.exact_time,
            x=data[0],
            y=data[1],
            z=data[2],
        )

    @classmethod
    def serialize(cls, data: telemetry.AccelerationData) -> bytes:
        cls.serializable(data, throw=True)

        return CAMMSampleData.build(
            {
                "type": cls.serialized_camm_type.value,
                "data": [data.x, data.y, data.z],
            }
        )


class GyroscopeSampleEntry(CAMMSampleEntry):
    serialized_camm_type: CAMMType = CAMMType.GYRO

    telemetry_cls_type = telemetry.GyroscopeData

    construct: C.Struct = _Float[3]  # type: ignore

    @classmethod
    def deserialize(cls, sample: Sample, data: T.Any) -> telemetry.GyroscopeData:
        return telemetry.GyroscopeData(
            time=sample.exact_time,
            x=data[0],
            y=data[1],
            z=data[2],
        )

    @classmethod
    def serialize(cls, data: telemetry.GyroscopeData) -> bytes:
        cls.serializable(data)

        return CAMMSampleData.build(
            {
                "type": cls.serialized_camm_type.value,
                "data": [data.x, data.y, data.z],
            }
        )


class MagnetometerSampleEntry(CAMMSampleEntry):
    serialized_camm_type: CAMMType = CAMMType.MAGNETIC_FIELD

    telemetry_cls_type = telemetry.MagnetometerData

    construct: C.Struct = _Float[3]  # type: ignore

    @classmethod
    def deserialize(cls, sample: Sample, data: T.Any) -> telemetry.MagnetometerData:
        return telemetry.MagnetometerData(
            time=sample.exact_time,
            x=data[0],
            y=data[1],
            z=data[2],
        )

    @classmethod
    def serialize(cls, data: telemetry.MagnetometerData) -> bytes:
        cls.serializable(data)

        return CAMMSampleData.build(
            {
                "type": cls.serialized_camm_type.value,
                "data": [data.x, data.y, data.z],
            }
        )


SAMPLE_ENTRY_CLS_BY_CAMM_TYPE = {
    sample_entry_cls.serialized_camm_type: sample_entry_cls
    for sample_entry_cls in CAMMSampleEntry.__subclasses__()
    if sample_entry_cls not in [GoProGPSSampleEntry]
}
assert len(SAMPLE_ENTRY_CLS_BY_CAMM_TYPE) == 5, SAMPLE_ENTRY_CLS_BY_CAMM_TYPE.keys()


_SWITCH: dict[int, C.Struct] = {
    # Angle_axis
    CAMMType.ANGLE_AXIS.value: _Float[3],  # type: ignore
    # Exposure time
    CAMMType.EXPOSURE_TIME.value: C.Struct(
        "pixel_exposure_time" / C.Int32sl,  # type: ignore
        "rolling_shutter_skew_time" / C.Int32sl,  # type: ignore
    ),
    # Position
    CAMMType.POSITION.value: _Float[3],  # type: ignore
    # Serializable types
    **{t.value: cls.construct for t, cls in SAMPLE_ENTRY_CLS_BY_CAMM_TYPE.items()},
}


def _construct_with_selected_camm_types(
    selected_camm_types: T.Container[CAMMType] | None = None,
) -> C.Struct:
    if selected_camm_types is None:
        switch = _SWITCH
    else:
        switch = {
            k: v for k, v in _SWITCH.items() if CAMMType(k) in selected_camm_types
        }

    return C.Struct(
        C.Padding(2),
        "type" / C.Int16ul,
        "data" / C.Switch(C.this.type, switch),
    )


CAMMSampleData = _construct_with_selected_camm_types()


def _parse_telemetry_from_sample(
    fp: T.BinaryIO,
    sample: Sample,
    construct: C.Struct | None = None,
) -> TelemetryMeasurement | None:
    pass


def _filter_telemetry_by_elst_segments(
    measurements: T.Iterable[TelemetryMeasurement],
    elst: T.Sequence[tuple[float, float]],
) -> T.Generator[TelemetryMeasurement, None, None]:
    pass


def elst_entry_to_seconds(
    entry: dict, movie_timescale: int, media_timescale: int
) -> tuple[float, float]:
    pass


def _is_camm_description(description: dict) -> bool:
    pass


def _contains_camm_description(track: TrackBoxParser) -> bool:
    pass


def _filter_telemetry_by_track_elst(
    moov: MovieBoxParser,
    track: TrackBoxParser,
    measurements: T.Iterable[TelemetryMeasurement],
) -> list[TelemetryMeasurement]:
    pass


_MakeOrModel = C.Struct(
    "size" / C.Int16ub,
    C.Padding(2),
    "data" / C.FixedSized(C.this.size, C.GreedyBytes),
)


def _decode_quietly(data: bytes, type: bytes) -> str:
    pass


def _parse_quietly(data: bytes, type: bytes) -> bytes:
    pass


def _extract_camera_make_and_model_from_utda_boxdata(
    utda_boxdata: dict,
) -> tuple[str, str]:
    pass
