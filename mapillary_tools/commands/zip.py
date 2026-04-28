# Copyright (c) Meta Platforms, Inc. and affiliates.
#
# This source code is licensed under the BSD license found in the
# LICENSE file in the root directory of this source tree.

import argparse
import inspect
from pathlib import Path

from ..upload import zip_images


class Command:
    name = "zip"
    help = "zip images into sequences"

    def add_basic_arguments(self, parser: argparse.ArgumentParser):
        pass

    def run(self, vars_args: dict):
        zip_images(
            **(
                {
                    k: v
                    for k, v in vars_args.items()
                    if k in inspect.getfullargspec(zip_images).args
                }
            )
        )
