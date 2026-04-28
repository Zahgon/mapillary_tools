# Copyright (c) Meta Platforms, Inc. and affiliates.
#
# This source code is licensed under the BSD license found in the
# LICENSE file in the root directory of this source tree.

from __future__ import annotations

import datetime
import logging
import typing as T
import xml.etree.ElementTree as ET
from pathlib import Path

from . import exif_read
from .utils import sanitize_serial


EXIFTOOL_NAMESPACES: dict[str, str] = {
    "Adobe": "http://ns.exiftool.org/APP14/Adobe/1.0/",
    "Apple": "http://ns.exiftool.org/MakerNotes/Apple/1.0/",
    "Canon": "http://ns.exiftool.org/MakerNotes/Canon/1.0/",
    "Composite": "http://ns.exiftool.org/Composite/1.0/",
    "ExifIFD": "http://ns.exiftool.org/EXIF/ExifIFD/1.0/",
    "ExifTool": "http://ns.exiftool.org/ExifTool/1.0/",
    "File": "http://ns.exiftool.org/File/1.0/",
    "FLIR": "http://ns.exiftool.org/APP1/FLIR/1.0/",
    "FujiFilm": "http://ns.exiftool.org/MakerNotes/FujiFilm/1.0/",
    "GPS": "http://ns.exiftool.org/EXIF/GPS/1.0/",
    "GoPro": "http://ns.exiftool.org/APP6/GoPro/1.0/",
    "ICC-chrm": "http://ns.exiftool.org/ICC_Profile/ICC-chrm/1.0/",
    "ICC-header": "http://ns.exiftool.org/ICC_Profile/ICC-header/1.0/",
    "ICC-meas": "http://ns.exiftool.org/ICC_Profile/ICC-meas/1.0/",
    "ICC-view": "http://ns.exiftool.org/ICC_Profile/ICC-view/1.0/",
    "ICC_Profile": "http://ns.exiftool.org/ICC_Profile/ICC_Profile/1.0/",
    "IFD0": "http://ns.exiftool.org/EXIF/IFD0/1.0/",
    "IFD1": "http://ns.exiftool.org/EXIF/IFD1/1.0/",
    "IPTC": "http://ns.exiftool.org/IPTC/IPTC/1.0/",
    "InteropIFD": "http://ns.exiftool.org/EXIF/InteropIFD/1.0/",
    "JFIF": "http://ns.exiftool.org/JFIF/JFIF/1.0/",
    "Kodak": "http://ns.exiftool.org/MakerNotes/Kodak/1.0/",
    "Leica": "http://ns.exiftool.org/MakerNotes/Leica/1.0/",
    "MPF0": "http://ns.exiftool.org/MPF/MPF0/1.0/",
    "MPImage1": "http://ns.exiftool.org/MPF/MPImage1/1.0/",
    "MPImage2": "http://ns.exiftool.org/MPF/MPImage2/1.0/",
    "Nikon": "http://ns.exiftool.org/MakerNotes/Nikon/1.0/",
    "Olympus": "http://ns.exiftool.org/MakerNotes/Olympus/1.0/",
    "Panasonic": "http://ns.exiftool.org/MakerNotes/Panasonic/1.0/",
    "Pentax": "http://ns.exiftool.org/MakerNotes/Pentax/1.0/",
    "Photoshop": "http://ns.exiftool.org/Photoshop/Photoshop/1.0/",
    "Ricoh": "http://ns.exiftool.org/MakerNotes/Ricoh/1.0/",
    "Samsung": "http://ns.exiftool.org/MakerNotes/Samsung/1.0/",
    "Sigma": "http://ns.exiftool.org/MakerNotes/Sigma/1.0/",
    "Sony": "http://ns.exiftool.org/MakerNotes/Sony/1.0/",
    "System": "http://ns.exiftool.org/File/System/1.0/",
    "XMP-GAudio": "http://ns.exiftool.org/XMP/XMP-GAudio/1.0/",
    "XMP-GImage": "http://ns.exiftool.org/XMP/XMP-GImage/1.0/",
    "XMP-GPano": "http://ns.exiftool.org/XMP/XMP-GPano/1.0/",
    "XMP-aux": "http://ns.exiftool.org/XMP/XMP-aux/1.0/",
    "XMP-crs": "http://ns.exiftool.org/XMP/XMP-crs/1.0/",
    "XMP-dc": "http://ns.exiftool.org/XMP/XMP-dc/1.0/",
    "XMP-exif": "http://ns.exiftool.org/XMP/XMP-exif/1.0/",
    "XMP-exifEX": "http://ns.exiftool.org/XMP/XMP-exifEX/1.0/",
    "XMP-photoshop": "http://ns.exiftool.org/XMP/XMP-photoshop/1.0/",
    "XMP-tiff": "http://ns.exiftool.org/XMP/XMP-tiff/1.0/",
    "XMP-x": "http://ns.exiftool.org/XMP/XMP-x/1.0/",
    "XMP-xmp": "http://ns.exiftool.org/XMP/XMP-xmp/1.0/",
    "XMP-xmpMM": "http://ns.exiftool.org/XMP/XMP-xmpMM/1.0/",
    "XMP-xmpNote": "http://ns.exiftool.org/XMP/XMP-xmpNote/1.0/",
    "XMP-drone-dji": "http://ns.exiftool.org/XMP/XMP-drone-dji/1.0/",
    "DJI": "http://ns.exiftool.org/MakerNotes/DJI/1.0/",
    "rdf": "http://www.w3.org/1999/02/22-rdf-syntax-ns#",
}


LOG = logging.getLogger(__name__)
DESCRIPTION_TAG = "rdf:Description"
_FIELD_TYPE = T.TypeVar("_FIELD_TYPE", int, float, str)


def expand_tag(ns_tag: str, namespaces: dict[str, str]) -> str:
    try:
        ns, tag = ns_tag.split(":", maxsplit=2)
    except ValueError:
        raise ValueError(f"Invalid tag {ns_tag}")
    return "{" + namespaces[ns] + "}" + tag


_EXPANDED_ABOUT_TAG = expand_tag("rdf:about", EXIFTOOL_NAMESPACES)


def canonical_path(path: Path) -> str:
    return str(path.resolve().as_posix())


def find_rdf_description_path(element: ET.Element) -> Path | None:
    about = element.get(_EXPANDED_ABOUT_TAG)
    if about is None:
        return None
    return Path(about)


def index_rdf_description_by_path_from_xml_element(
    element: ET.Element,
) -> dict[str, ET.Element]:
    rdf_description_by_path: dict[str, ET.Element] = {}

    elements = element.iterfind(DESCRIPTION_TAG, namespaces=EXIFTOOL_NAMESPACES)
    for element in elements:
        path = find_rdf_description_path(element)
        if path is not None:
            rdf_description_by_path[canonical_path(path)] = element

    return rdf_description_by_path


class ExifToolRead(exif_read.ExifReadABC):
    """
    Read exif from ExifTool XML output
    """

    def __init__(
        self,
        etree: ET.ElementTree,
    ) -> None:
        self.etree = etree

    def extract_altitude(self) -> float | None:
        """
        Extract altitude
        """
        pass

    def _extract_gps_datetime(
        self, date_tags: T.Sequence[str], time_tags: T.Sequence[str]
    ) -> datetime.datetime | None:
        """
        Extract timestamp from GPS field.
        """
        pass

    def extract_gps_datetime(self) -> datetime.datetime | None:
        """
        Extract timestamp from GPS field.
        """
        pass

    def extract_gps_datetime_from_xmp(self) -> datetime.datetime | None:
        """
        Extract timestamp from XMP GPS field.
        """
        pass

    def _extract_exif_datetime(
        self,
        dt_tags: T.Sequence[str],
        subsec_tags: T.Sequence[str],
        offset_tags: T.Sequence[str],
    ) -> datetime.datetime | None:
        pass

    def extract_exif_datetime_from_xmp(self) -> datetime.datetime | None:
        # EXIF DateTimeOriginal: 0x9003 (date/time when original image was taken)
        # EXIF SubSecTimeOriginal: 0x9291 (fractional seconds for DateTimeOriginal)
        # EXIF OffsetTimeOriginal: 0x9011 (time zone for DateTimeOriginal)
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

    def _extract_lon_lat(
        self, lon_tag: str, lat_tag: str
    ) -> tuple[float, float] | None:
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
        Extract camera UUID from serial numbers.
        Returns a composite ID from body serial and lens serial if available.
        """
        pass

    def _extract_alternative_fields(
        self,
        fields: T.Sequence[str],
        field_type: type[_FIELD_TYPE],
    ) -> _FIELD_TYPE | None:
        pass
