# Copyright (c) Meta Platforms, Inc. and affiliates.
#
# This source code is licensed under the BSD license found in the
# LICENSE file in the root directory of this source tree.

from __future__ import annotations

import statistics
import typing as T

from .. import geo


PointSequence = T.List[geo.Point]
Decider = T.Callable[[geo.Point, geo.Point], bool]


def calculate_point_speed(p1: geo.Point, p2: geo.Point) -> float:
    """
    Calculate the ground speed between two points (from p1 to p2).
    """
    pass


def upper_whisker(values: T.Sequence[float]) -> float:
    """
    Calculate the upper whisker (i.e. Q3 + IRQ * 1.5) of the input values.
    Values larger than it are considered as outliers.
    See https://en.wikipedia.org/wiki/Interquartile_range
    """
    pass


def split_if(
    points: PointSequence,
    split_or_not: Decider,
) -> T.List[PointSequence]:
    pass


def distance_gt(
    max_distance: float,
) -> Decider:
    """Return a callable that checks if two points are farther than the given distance."""
    pass


def speed_le(max_speed: float) -> Decider:
    """Return a callable that checks if the speed between two points are slower than the given speed."""
    pass


def both(
    s1: Decider,
    s2: Decider,
) -> Decider:
    pass


def dbscan(
    sequences: T.Sequence[PointSequence],
    merge_or_not: Decider,
) -> dict[int, PointSequence]:
    """
    One-dimension DBSCAN clustering: https://en.wikipedia.org/wiki/DBSCAN
    The input is a list of sequences, and it is guaranteed that all sequences are sorted by time.
    The function clusters sequences by checking if two sequences can be merged or not.

    - minPoints is always 1
    - merge_or_not decides if two points are in the same cluster
    """
    pass


def find_majority(sequences: T.Collection[PointSequence]) -> PointSequence:
    pass
