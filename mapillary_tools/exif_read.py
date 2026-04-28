# Copyright (c) Meta Platforms, Inc. and affiliates.
#
# This source code is licensed under the BSD license found in the
# LICENSE file in the root directory of this source tree.

from __future__ import annotations

import abc
import datetime
import io
import logging
import re
import struct
import typing as T
import xml.etree.ElementTree as et
from fractions import Fraction
from pathlib import Path

import exifread
from exifread.utils import Ratio

from .utils import sanitize_serial


LOG = logging.getLogger(__name__)
XMP_NAMESPACES = {
    "exif": "http://ns.adobe.com/exif/1.0/",
    "tiff": "http://ns.adobe.com/tiff/1.0/",
    "exifEX": "http://cipa.jp/exif/1.0/",
    "xmp": "http://ns.adobe.com/xap/1.0/",
    "rdf": "http://www.w3.org/1999/02/22-rdf-syntax-ns#",
    "x": "adobe:ns:meta/",
    "GPano": "http://ns.google.com/photos/1.0/panorama/",
    "aux": "http://ns.adobe.com/exif/1.0/aux/",
}
# https://github.com/ianare/exif-py/issues/167
EXIFREAD_LOG = logging.getLogger("exifread")
EXIFREAD_LOG.setLevel(logging.ERROR)
SIGN_BY_DIRECTION = {None: 1, "N": 1, "S": -1, "E": 1, "W": -1}
ADOBE_FORMAT_REGEX = re.compile(r"(\d+),(\d{1,3}\.?\d*)([NSWE])")


def eval_frac(value: Ratio) -> float:
    pass


def gps_to_decimal(values: tuple[Ratio, Ratio, Ratio]) -> float | None:
    pass


def _parse_coord_numeric(coord: str, ref: str | None) -> float | None:
    pass


def _parse_coord_adobe(coord: str) -> float | None:
    """
    Parse Adobe coordinate format: <degrees,fractionalminutes[NSEW]>
    """
    pass


def _parse_coord(coord: str | None, ref: str | None) -> float | None:
    pass


def _parse_iso(dtstr: str) -> datetime.datetime | None:
    pass


def strptime_alternative_formats(
    dtstr: str, formats: list[str]
) -> datetime.datetime | None:
    pass


def parse_timestr_as_timedelta(timestr: str) -> datetime.timedelta | None:
    pass


def parse_time_ratios_as_timedelta(
    time_tuple: list[Ratio],
) -> datetime.timedelta | None:
    pass


def parse_gps_datetime(
    dtstr: str,
    default_tz: datetime.timezone | None = datetime.timezone.utc,
) -> datetime.datetime | None:
    pass


def parse_gps_datetime_separately(
    datestr: str,
    timestr: str,
    default_tz: datetime.timezone | None = datetime.timezone.utc,
) -> datetime.datetime | None:
    """
    Parse GPSDateStamp and GPSTimeStamp and return the corresponding datetime object in GMT.

    Valid examples:
    - "2021:08:02" "07:57:06"
    - "2022:06:10" "17:35:52.269367"
    - "2022:06:10" "17:35:52.269367Z"
    """
    pass


def parse_datetimestr_with_subsec_and_offset(
    dtstr: str, subsec: str | None = None, tz_offset: str | None = None
) -> datetime.datetime | None:
    """
    Convert dtstr "YYYY:mm:dd HH:MM:SS[.sss]" to a datetime object.
    It handles time "24:00:00" as "00:00:00" of the next day.
    Subsec "123" will be parsed as seconds 0.123 i.e microseconds 123000 and added to the datetime object.
    """
    pass


def make_valid_timezone_offset(delta: datetime.timedelta) -> datetime.timedelta:
    # otherwise: ValueError: offset must be a timedelta strictly between -timedelta(hours=24)
    # and timedelta(hours=24), not datetime.timedelta(days=1)
    pass


_FIELD_TYPE = T.TypeVar("_FIELD_TYPE", int, float, str)


class ExifReadABC(abc.ABC):
    @abc.abstractmethod
    def extract_altitude(self) -> float | None:
        raise NotImplementedError

    @abc.abstractmethod
    def extract_capture_time(self) -> datetime.datetime | None:
        raise NotImplementedError

    @abc.abstractmethod
    def extract_direction(self) -> float | None:
        raise NotImplementedError

    @abc.abstractmethod
    def extract_lon_lat(self) -> tuple[float, float] | None:
        raise NotImplementedError

    @abc.abstractmethod
    def extract_make(self) -> str | None:
        raise NotImplementedError

    @abc.abstractmethod
    def extract_model(self) -> str | None:
        raise NotImplementedError

    @abc.abstractmethod
    def extract_width(self) -> int | None:
        raise NotImplementedError

    @abc.abstractmethod
    def extract_height(self) -> int | None:
        raise NotImplementedError

    @abc.abstractmethod
    def extract_orientation(self) -> int:
        raise NotImplementedError

    @abc.abstractmethod
    def extract_camera_uuid(self) -> str | None:
        raise NotImplementedError


class ExifReadFromXMP(ExifReadABC):
    def __init__(self, etree: et.ElementTree):
        self.etree = etree
        self._tags_or_attrs: dict[str, str] = {}
        for description in self.etree.iterfind(
            ".//rdf:Description", namespaces=XMP_NAMESPACES
        ):
            for k, v in description.items():
                self._tags_or_attrs[k] = v
            for child in description:
                if child.text is not None:
                    self._tags_or_attrs[child.tag] = child.text

    def extract_altitude(self) -> float | None:
        pass

    def _extract_exif_datetime(
        self, dt_tag: str, subsec_tag: str, offset_tag: str
    ) -> datetime.datetime | None:
        pass

    def extract_exif_datetime(self) -> datetime.datetime | None:
        pass

    def extract_gps_datetime(self) -> datetime.datetime | None:
        """
        Extract timestamp from GPS field.
        """
        pass

    def extract_capture_time(self) -> datetime.datetime | None:
        pass

    def extract_direction(self) -> float | None:
        pass

    def extract_lon_lat(self) -> tuple[float, float] | None:
        pass

    def extract_make(self) -> str | None:
        pass

    def extract_model(self) -> str | None:
        pass

    def extract_width(self) -> int | None:
        pass

    def extract_height(self) -> int | None:
        pass

    def extract_orientation(self) -> int:
        pass

    def extract_camera_uuid(self) -> str | None:
        """
        Extract camera unique identifier from serial number tags in XMP.
        Builds a composite ID from body and lens serial numbers.
        """
        pass

    def _extract_alternative_fields(
        self,
        fields: T.Iterable[str],
        field_type: type[_FIELD_TYPE],
    ) -> _FIELD_TYPE | None:
        """
        Extract a value for a list of ordered fields.
        Return the value of the first existed field in the list
        """
        pass


def extract_xmp_efficiently(fp) -> str | None:
    """
    Extract XMP metadata from a JPEG file efficiently by reading only necessary chunks.

    Args:
        image_path (str): Path to the JPEG image file

    Returns:
        str: Formatted XML string containing XMP metadata, or None if no XMP data found
    """
    pass


class ExifReadFromEXIF(ExifReadABC):
    """
    EXIF class for reading exif from an image
    """

    def __init__(self, path_or_stream: Path | T.BinaryIO) -> None:
        """
        Initialize EXIF object with FILE as filename or fileobj
        """
        if isinstance(path_or_stream, Path):
            with path_or_stream.open("rb") as fp:
                try:
                    # Turn off details and debug for performance reasons
                    self.tags = exifread.process_file(fp, details=False, debug=False)
                except Exception as ex:
                    LOG.warning("Error reading EXIF from %s: %s", path_or_stream, ex)
                    self.tags = {}

        else:
            try:
                # Turn off details and debug for performance reasons
                self.tags = exifread.process_file(
                    path_or_stream, details=False, debug=False
                )
            except Exception as ex:
                LOG.warning("Error reading EXIF: %s", ex)
                self.tags = {}

    def extract_altitude(self) -> float | None:
        """
        Extract altitude
        """
        pass

    def extract_gps_datetime(self) -> datetime.datetime | None:
        """
        Extract timestamp from GPS field.
        """
        pass

    def _extract_exif_datetime(
        self, dt_tag: str, subsec_tag: str, offset_tag: str
    ) -> datetime.datetime | None:
        pass

    def extract_exif_datetime(self) -> datetime.datetime | None:
        # EXIF DateTimeOriginal: 0x9003 (date/time when original image was taken)
        # EXIF SubSecTimeOriginal: 0x9291 (fractional seconds for DateTimeOriginal)
        # EXIF OffsetTimeOriginal: 0x9011 (time zone for DateTimeOriginal)
        pass

    def extract_capture_time(self) -> datetime.datetime | None:
        """
        Extract capture time from EXIF DateTime tags
        """
        pass

    def extract_direction(self) -> float | None:
        """
        Extract image direction (i.e. compass, heading, bearing)
        """
        pass

    def extract_lon_lat(self) -> tuple[float, float] | None:
        pass

    def extract_make(self) -> str | None:
        """
        Extract camera make
        """
        pass

    def extract_model(self) -> str | None:
        """
        Extract camera model
        """
        pass

    def extract_width(self) -> int | None:
        """
        Extract image width in pixels
        """
        pass

    def extract_height(self) -> int | None:
        """
        Extract image height in pixels
        """
        pass

    def extract_orientation(self) -> int:
        """
        Extract image orientation
        """
        pass

    def extract_camera_uuid(self) -> str | None:
        """
        Extract camera unique identifier from serial number EXIF tags.
        Builds a composite ID from body and lens serial numbers.
        """
        pass

    def _extract_alternative_fields(
        self,
        fields: T.Iterable[str],
        field_type: type[_FIELD_TYPE],
    ) -> _FIELD_TYPE | None:
        """
        Extract a value for a list of ordered fields.
        Return the value of the first existed field in the list
        """
        pass

    def extract_application_notes(self) -> str | None:
        pass


class ExifRead(ExifReadFromEXIF):
    """
    Extract properties from EXIF first and then XMP
    NOTE: For performance reasons, XMP is only extracted if EXIF does not contain the required fields
    """

    def __init__(self, path_or_stream: Path | T.BinaryIO) -> None:
        super().__init__(path_or_stream)
        self._path_or_stream = path_or_stream
        self._xml_extracted: bool = False
        self._cached_xml: ExifReadFromXMP | None = None

    def _xmp_with_reason(self, reason: str) -> ExifReadFromXMP | None:
        pass

    def _extract_xmp(self) -> ExifReadFromXMP | None:
        pass

    def extract_altitude(self) -> float | None:
        pass

    def extract_capture_time(self) -> datetime.datetime | None:
        pass

    def extract_lon_lat(self) -> tuple[float, float] | None:
        pass

    def extract_make(self) -> str | None:
        pass

    def extract_model(self) -> str | None:
        pass

    def extract_width(self) -> int | None:
        pass

    def extract_height(self) -> int | None:
        pass

    def extract_camera_uuid(self) -> str | None:
        pass
