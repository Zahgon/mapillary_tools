# Copyright (c) Meta Platforms, Inc. and affiliates.
#
# This source code is licensed under the BSD license found in the
# LICENSE file in the root directory of this source tree.

from __future__ import annotations

import dataclasses
import datetime
import json
import logging
import re
import typing as T

import pynmea2

from . import telemetry
from .mp4 import simple_mp4_parser as sparser


LOG = logging.getLogger(__name__)
NMEA_LINE_REGEX = re.compile(
    rb"""
    ^\s*
    \[(\d+)\] # Timestamp
    \s*
    (\$\w{5}.*) # NMEA message
    \s*
    (\[\d+\])? # Strange timestamp
    \s*$
    """,
    re.X,
)


@dataclasses.dataclass
class BlackVueInfo:
    # None and [] are equivalent here. Use None as default because:
    # ValueError: mutable default <class 'list'> for field gps is not allowed: use default_factory
    gps: list[telemetry.GPSPoint] | None = None
    make: str = "BlackVue"
    model: str = ""


def extract_blackvue_info(fp: T.BinaryIO) -> BlackVueInfo | None:
    pass


def _extract_camera_model_from_cprt(cprt_bytes: bytes) -> str:
    """
    >>> _extract_camera_model_from_cprt(b' {"model":"DR900X Plus","ver":0.918,"lang":"English","direct":1,"psn":"","temp":34,"GPS":1}')
    'DR900X Plus'
    >>> _extract_camera_model_from_cprt(b' Pittasoft Co., Ltd.;DR900S-1CH;1.008;English;1;D90SS1HAE00661;T69;')
    'DR900S-1CH'
    """
    pass


def _compute_timezone_offset_from_rmc(
    epoch_sec: float, message: pynmea2.NMEASentence
) -> float | None:
    """
    Compute timezone offset from an RMC message which has full date+time.

    Returns the offset to add to camera epoch to get correct UTC time,
    or None if this message doesn't have the required datetime.
    """
    pass


def _compute_timezone_offset_from_time_only(
    epoch_sec: float, message: pynmea2.NMEASentence
) -> float | None:
    """
    Compute timezone offset from GGA/GLL which only have time (no date).

    Uses the date from camera epoch and replaces the time with NMEA time assuming camera date is correct.
    Handles day boundary when camera and GPS times differ by more than 12 hours.
    """
    pass


def _parse_nmea_lines(
    gps_data: bytes,
) -> T.Iterator[tuple[int, pynmea2.NMEASentence]]:
    """Parse NMEA lines from GPS data, yielding (epoch_ms, message) tuples."""
    pass


def _detect_timezone_offset(
    parsed_lines: list[tuple[float, pynmea2.NMEASentence]],
) -> float:
    """
    Detect timezone offset between camera clock and GPS time.

    Tries RMC messages first (most reliable - has full date+time),
    then falls back to GGA/GLL (less reliable - time only, no date).
    Returns 0.0 if no offset could be determined.
    """
    pass


def _parse_gps_box(gps_data: bytes) -> list[telemetry.GPSPoint]:
    """
    >>> list(_parse_gps_box(b"[1623057074211]$GPGGA,202530.00,5109.0262,N,11401.8407,W,5,40,0.5,1097.36,M,-17.00,M,18,TSTR*61"))
    [GPSPoint(time=1623097530.0, lat=51.150436666666664, lon=-114.03067833333333, alt=1097.36, angle=None, epoch_time=1623097530.0, fix=<GPSFix.FIX_3D: 3>, precision=None, ground_speed=None)]

    >>> list(_parse_gps_box(b"[1629874404069]$GNGGA,175322.00,3244.53126,N,11710.97811,W,1,12,0.84,17.4,M,-34.0,M,,*45"))
    [GPSPoint(time=1629914002.0, lat=32.742187666666666, lon=-117.1829685, alt=17.4, angle=None, epoch_time=1629914002.0, fix=<GPSFix.FIX_3D: 3>, precision=None, ground_speed=None)]

    >>> list(_parse_gps_box(b"[1629874404069]$GNGLL,4404.14012,N,12118.85993,W,001037.00,A,A*67"))
    [GPSPoint(time=1629850237.0, lat=44.069002, lon=-121.31433216666667, alt=None, angle=None, epoch_time=1629850237.0, fix=None, precision=None, ground_speed=None)]

    >>> list(_parse_gps_box(b"[1629874404069]$GNRMC,001031.00,A,4404.13993,N,12118.86023,W,0.146,,100117,,,A*7B"))
    [GPSPoint(time=1484007031.0, lat=44.06899883333333, lon=-121.31433716666666, alt=None, angle=None, epoch_time=1484007031.0, fix=None, precision=None, ground_speed=None)]

    >>> list(_parse_gps_box(b"[1623057074211]$GPVTG,,T,,M,0.078,N,0.144,K,D*28[1623057075215]"))
    []
    """
    pass
