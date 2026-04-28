# Copyright (c) Meta Platforms, Inc. and affiliates.
#
# This source code is licensed under the BSD license found in the
# LICENSE file in the root directory of this source tree.

from __future__ import annotations

import dataclasses
import functools
import logging
import typing as T
import xml.etree.ElementTree as ET

from . import exif_read, exiftool_read, geo
from .telemetry import GPSFix, GPSPoint
from .utils import sanitize_serial


MAX_TRACK_ID = 10
EXIFTOOL_NAMESPACES: dict[str, str] = {
    "Keys": "http://ns.exiftool.org/QuickTime/Keys/1.0/",
    "IFD0": "http://ns.exiftool.org/EXIF/IFD0/1.0/",
    "ExifIFD": "http://ns.exiftool.org/EXIF/ExifIFD/1.0/",
    "QuickTime": "http://ns.exiftool.org/QuickTime/QuickTime/1.0/",
    "UserData": "http://ns.exiftool.org/QuickTime/UserData/1.0/",
    "Insta360": "http://ns.exiftool.org/Trailer/Insta360/1.0/",
    "GoPro": "http://ns.exiftool.org/QuickTime/GoPro/1.0/",
    "Ricoh": "http://ns.exiftool.org/MakerNotes/Ricoh/1.0/",
    "XMP-GSpherical": "http://ns.exiftool.org/XMP/XMP-GSpherical/1.0/",
    "XMP-aux": "http://ns.exiftool.org/XMP/XMP-aux/1.0/",
    "DJI": "http://ns.exiftool.org/MakerNotes/DJI/1.0/",
    "XMP-drone-dji": "http://ns.exiftool.org/XMP/XMP-drone-dji/1.0/",
    **{
        f"Track{track_id}": f"http://ns.exiftool.org/QuickTime/Track{track_id}/1.0/"
        for track_id in range(1, MAX_TRACK_ID + 1)
    },
}
LOG = logging.getLogger(__name__)
_FIELD_TYPE = T.TypeVar("_FIELD_TYPE", int, float, str, T.List[str])


expand_tag = functools.partial(exiftool_read.expand_tag, namespaces=EXIFTOOL_NAMESPACES)


def _maybe_float(text: str | None) -> float | None:
    pass


def _index_text_by_tag(elements: T.Iterable[ET.Element]) -> dict[str, list[str]]:
    pass


def _extract_alternative_fields(
    texts_by_tag: dict[str, list[str]],
    fields: T.Sequence[str],
    field_type: T.Type[_FIELD_TYPE],
) -> _FIELD_TYPE | None:
    pass


def _same_gps_point(left: GPSPoint, right: GPSPoint) -> bool:
    """
    >>> left =  GPSPoint(time=56.0, lat=36.741385, lon=29.021274, alt=141.6, angle=1.54, epoch_time=None, fix=None, precision=None, ground_speed=None)
    >>> right = GPSPoint(time=56.0, lat=36.741385, lon=29.021274, alt=142.4, angle=1.54, epoch_time=None, fix=None, precision=None, ground_speed=None)
    >>> _same_gps_point(left, right)
    True
    """
    pass


def _deduplicate_gps_points(
    track: list[GPSPoint], same_gps_point: T.Callable[[GPSPoint, GPSPoint], bool]
) -> list[GPSPoint]:
    pass


def _aggregate_float_values_same_length(
    texts_by_tag: dict[str, list[str]],
    tag: str | None,
    expected_length: int,
) -> list[float | None]:
    pass


def _aggregate_epoch_times(
    texts_by_tag: dict[str, list[str]],
    gps_time_tag: str | None,
    time_tag: str | None,
    timestamps: list[float | None],
    expected_length: int,
) -> list[float | None]:
    """Aggregate GPS epoch times from tags, with fallback to per-point timestamps."""
    pass


def _aggregate_timestamps(
    texts_by_tag: dict[str, list[str]],
    time_tag: str | None,
    expected_length: int,
) -> list[float | None] | None:
    """Aggregate timestamps from the time tag.

    Returns the timestamp list, or None if the lengths don't match
    (caller should return [] in that case).
    """
    pass


def _aggregate_gps_track(
    texts_by_tag: dict[str, list[str]],
    time_tag: str | None,
    lon_tag: str,
    lat_tag: str,
    alt_tag: str | None = None,
    gps_time_tag: str | None = None,
    direction_tag: str | None = None,
    ground_speed_tag: str | None = None,
) -> list[GPSPoint]:
    """
    Aggregate all GPS data by the tags.
    It requires lat, lon to be present, and their lengths must match.
    Some cameras store time information in the SimpleTime tag (and each simple has multiple GPS data points),
    therefore the time_tag is optional. If it is None, then all returned points will have time = 0.0.
    """
    pass


def _aggregate_samples(
    elements: T.Iterable[ET.Element],
    sample_time_tag: str,
    sample_duration_tag: str,
) -> T.Generator[tuple[float, float, list[ET.Element]], None, None]:
    pass


def _aggregate_gps_track_by_sample_time(
    sample_iterator: T.Iterable[tuple[float, float, list[ET.Element]]],
    lon_tag: str,
    lat_tag: str,
    alt_tag: str | None = None,
    gps_time_tag: str | None = None,
    direction_tag: str | None = None,
    ground_speed_tag: str | None = None,
    gps_fix_tag: str | None = None,
    gps_precision_tag: str | None = None,
) -> list[GPSPoint]:
    pass


class ExifToolReadVideo:
    def __init__(
        self,
        etree: ET.ElementTree,
    ) -> None:
        self.etree = etree
        root = self.etree.getroot()
        if root is None:
            raise ValueError("ElementTree root is None")
        self._texts_by_tag = _index_text_by_tag(root)
        self._all_tags = set(self._texts_by_tag.keys())

    def extract_gps_track(self) -> list[geo.Point]:
        # blackvue and many other cameras
        pass

    def _extract_make_and_model(self) -> tuple[str | None, str | None]:
        pass

    def extract_make(self) -> str | None:
        pass

    def extract_model(self) -> str | None:
        pass

    def extract_camera_uuid(self) -> str | None:
        """
        Extract camera unique identifier from serial number tags in video metadata.
        Builds a composite ID from body and lens serial numbers.
        """
        pass

    def _extract_gps_track_from_track(self) -> list[GPSPoint]:
        pass

    def _extract_alternative_fields(
        self,
        fields: T.Sequence[str],
        field_type: T.Type[_FIELD_TYPE],
    ) -> _FIELD_TYPE | None:
        pass

    def _all_tags_exists(self, tags: set[str]) -> bool:
        pass

    def _extract_gps_track_from_quicktime(
        self, namespace: str = "QuickTime"
    ) -> list[GPSPoint]:
        pass
