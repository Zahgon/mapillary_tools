# Copyright (c) Meta Platforms, Inc. and affiliates.
#
# This source code is licensed under the BSD license found in the
# LICENSE file in the root directory of this source tree.

import inspect

from .. import constants
from ..authenticate import fetch_user_items
from ..upload import upload
from .process import bold_text


class Command:
    name = "upload"
    help = "Upload processed data to Mapillary"

    @staticmethod
    def add_common_upload_options(group):
        pass

    def add_basic_arguments(self, parser):
        pass

    def run(self, vars_args: dict):
        if "user_items" not in vars_args:
            user_items_args = {
                k: v
                for k, v in vars_args.items()
                if k in inspect.getfullargspec(fetch_user_items).args
            }
            vars_args["user_items"] = fetch_user_items(**user_items_args)

        upload(
            **{
                k: v
                for k, v in vars_args.items()
                if k in inspect.getfullargspec(upload).args
            }
        )
