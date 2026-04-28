# Copyright (c) Meta Platforms, Inc. and affiliates.
#
# This source code is licensed under the BSD license found in the
# LICENSE file in the root directory of this source tree.

from __future__ import annotations

import sys
import typing as T
from pathlib import Path
from xml.etree import ElementTree as ET

if sys.version_info >= (3, 12):
    from typing import override
else:
    from typing_extensions import override

from ... import exceptions, exiftool_read_video, geo, telemetry, types, utils
from ...gpmf import gpmf_gps_filter
from .base import BaseVideoExtractor


class VideoExifToolExtractor(BaseVideoExtractor):
    def __init__(self, video_path: Path, element: ET.Element):
        super().__init__(video_path)
        self.element = element

    @override
    def extract(self) -> types.VideoMetadata:
        pass
