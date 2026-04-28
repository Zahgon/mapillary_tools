# Copyright (c) Meta Platforms, Inc. and affiliates.
#
# This source code is licensed under the BSD license found in the
# LICENSE file in the root directory of this source tree.

import argparse
import inspect
from pathlib import Path

from .. import constants
from ..sample_video import sample_video
from .process import bold_text


class Command:
    name = "sample_video"
    help = "sample video into images"

    def add_basic_arguments(self, parser: argparse.ArgumentParser):
        pass

    def run(self, vars_args: dict):
        video_import_path: Path = vars_args["video_import_path"]
        import_path = vars_args["import_path"]
        if import_path is None:
            if video_import_path.is_dir():
                import_path = video_import_path.joinpath(
                    constants.SAMPLED_VIDEO_FRAMES_FILENAME
                )
            else:
                import_path = video_import_path.resolve().parent.joinpath(
                    constants.SAMPLED_VIDEO_FRAMES_FILENAME
                )
            vars_args["import_path"] = import_path

        sample_video(
            **(
                {
                    k: v
                    for k, v in vars_args.items()
                    if k in inspect.getfullargspec(sample_video).args
                }
            )
        )
