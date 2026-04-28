# Copyright (c) Meta Platforms, Inc. and affiliates.
#
# This source code is licensed under the BSD license found in the
# LICENSE file in the root directory of this source tree.

import logging
import typing as T

from .. import constants, geo
from ..telemetry import GPSPoint
from . import gps_filter

"""
This module was originally used for GoPro GPS data (GPMF) filtering,
but it now can be used for any GPS data with fixes, precisions, and ground speeds.
"""

LOG = logging.getLogger(__name__)


def remove_outliers(
    sequence: T.Sequence[GPSPoint],
) -> T.Sequence[GPSPoint]:
    pass


def remove_noisy_points(
    sequence: T.Sequence[GPSPoint],
) -> T.Sequence[GPSPoint]:
    pass
