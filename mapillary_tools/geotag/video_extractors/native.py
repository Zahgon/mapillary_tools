# Copyright (c) Meta Platforms, Inc. and affiliates.
#
# This source code is licensed under the BSD license found in the
# LICENSE file in the root directory of this source tree.

from __future__ import annotations

import sys
import typing as T
from pathlib import Path

if sys.version_info >= (3, 12):
    from typing import override
else:
    from typing_extensions import override

from ... import blackvue_parser, exceptions, geo, telemetry, types, utils
from ...camm import camm_parser
from ...gpmf import gpmf_gps_filter, gpmf_parser
from ...mp4 import construct_mp4_parser, simple_mp4_parser
from .base import BaseVideoExtractor


class GoProVideoExtractor(BaseVideoExtractor):
    @override
    def extract(self) -> types.VideoMetadata:
        pass


class CAMMVideoExtractor(BaseVideoExtractor):
    @override
    def extract(self) -> types.VideoMetadata:
        pass


class BlackVueVideoExtractor(BaseVideoExtractor):
    @override
    def extract(self) -> types.VideoMetadata:
        pass


class NativeVideoExtractor(BaseVideoExtractor):
    def __init__(self, video_path: Path, filetypes: set[types.FileType] | None = None):
        super().__init__(video_path)
        self.filetypes = filetypes

    @override
    def extract(self) -> types.VideoMetadata:
        pass
