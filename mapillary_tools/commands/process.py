# Copyright (c) Meta Platforms, Inc. and affiliates.
#
# This source code is licensed under the BSD license found in the
# LICENSE file in the root directory of this source tree.

from __future__ import annotations

import argparse
import inspect
from pathlib import Path

from .. import constants, types
from ..process_geotag_properties import (
    DEFAULT_GEOTAG_SOURCE_OPTIONS,
    process_finalize,
    process_geotag_properties,
    SourceType,
)
from ..process_sequence_properties import process_sequence_properties


def bold_text(text: str) -> str:
    pass


class Command:
    name = "process"
    help = "process images and videos"

    def add_basic_arguments(self, parser: argparse.ArgumentParser):
        pass

    def run(self, vars_args: dict):
        metadatas = process_geotag_properties(
            **(
                {
                    k: v
                    for k, v in vars_args.items()
                    if k in inspect.getfullargspec(process_geotag_properties).args
                }
            ),
        )

        metadatas = process_sequence_properties(
            metadatas=metadatas,
            **(
                {
                    k: v
                    for k, v in vars_args.items()
                    if k in inspect.getfullargspec(process_sequence_properties).args
                }
            ),
        )

        metadatas = process_finalize(
            metadatas=metadatas,
            **(
                {
                    k: v
                    for k, v in vars_args.items()
                    if k in inspect.getfullargspec(process_finalize).args
                }
            ),
        )

        # running video_process will pass the metadatas to the upload command
        vars_args["_metadatas_from_process"] = metadatas
