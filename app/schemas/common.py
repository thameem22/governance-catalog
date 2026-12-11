from __future__ import annotations

from typing import Literal

AssetType = Literal[
    "postgres",
    "api",
    "file",
    "s3",
    "kafka",
    "warehouse",
    "lake",
    "other",
]

ProductStatus = Literal["draft", "published", "deprecated", "retired"]
DatasetStatus = Literal["draft", "published", "archived"]
ComponentRole = Literal["input", "output", "transform", "quality", "contract", "other"]
LogicalType = Literal["dataset", "data_product", "reference_product", "field", "other"]
MemberRole = Literal["owner", "steward", "viewer"]
AccessStatusLiteral = Literal["pending", "accepted", "rejected", "revoked"]
