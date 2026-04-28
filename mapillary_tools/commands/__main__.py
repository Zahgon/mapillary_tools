# Copyright (c) Meta Platforms, Inc. and affiliates.
#
# This source code is licensed under the BSD license found in the
# LICENSE file in the root directory of this source tree.

import argparse
import enum
import logging
import sys
from pathlib import Path

import requests

from .. import api_v4, constants, exceptions, VERSION
from ..upload import log_exception
from ..utils import configure_logger, get_app_name
from . import (
    authenticate,
    process,
    process_and_upload,
    sample_video,
    upload,
    video_process,
    video_process_and_upload,
    zip,
)

mapillary_tools_commands = [
    process,
    upload,
    sample_video,
    video_process,
    authenticate,
    process_and_upload,
    video_process_and_upload,
    zip,
]


# Root logger of mapillary_tools (not including third-party libraries)
LOG = logging.getLogger(get_app_name())


# Handle shared arguments/options here
def add_general_arguments(parser, command):
    pass


def _log_params(argvars: dict) -> None:
    pass


def main():
    pass


if __name__ == "__main__":
    main()
