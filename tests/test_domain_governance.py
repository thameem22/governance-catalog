from __future__ import annotations

from app.core.auth import CurrentUser


async def _seed_domain_with_private_dataset(client):
    domain = (
        await client.post(
            "/api/v1/domains",
            json={"slug": "claims", "name": "Claims Domain", "description": "demo"},
        )
    ).json()
    product = (
        await client.post(
            f"/api/v1/domains/{domain['id']}/data-products",
            json={"slug": "claims-360", "name": "Claims 360", "status": "published"},
        )
    ).json()
    asset = (
        await client.post(
            f"/api/v1/domains/{domain['id']}/assets",
            json={
                "slug": "claims-pg",
                "name": "Claims Postgres",
                "asset_type": "postgres",
                "connection_meta": {"host": "db.internal", "database": "claims", "schema": "public"},
            },
        )
    ).json()
    dataset = (
        await client.post(
            f"/api/v1/domains/{domain['id']}/datasets",
            json={
                "slug": "open-claims",
                "title": "Open Claims",
                "is_private": True,
                "status": "published",
                "data_product_id": product["id"],
                "tags": ["claims", "pii"],
            },
        )
    ).json()
    mapping = (
        await client.post(
            f"/api/v1/domains/{domain['id']}/mappings",
            json={
                "logical_type": "dataset",
                "logical_id": dataset["id"],
                "logical_path": "claim_id",
                "data_asset_id": asset["id"],
                "physical_path": "public.claims.claim_id",
            },
        )
    ).json()
    component = (
        await client.post(
            f"/api/v1/domains/{domain['id']}/data-products/{product['id']}/components",
            json={
                "name": "Claims output",
                "component_role": "output",
                "dataset_id": dataset["id"],
                "data_asset_id": asset["id"],
            },
        )
    ).json()
    return domain, product, asset, dataset, mapping, component


async def test_domain_owner_registers_full_stack(client):
    domain, product, asset, dataset, mapping, component = await _seed_domain_with_private_dataset(
        client
    )
    assert domain["slug"] == "claims"
    assert product["name"] == "Claims 360"
    assert asset["asset_type"] == "postgres"
    assert dataset["is_private"] is True
    assert mapping["physical_path"] == "public.claims.claim_id"
    assert component["component_role"] == "output"

    catalog = await client.get("/api/v1/catalog/datasets")
    assert catalog.status_code == 200
    assert catalog.json() == []


async def test_access_request_and_grant(as_user, consumer):
    # Owner creates private dataset
    domain, _product, _asset, dataset, _mapping, _component = await _seed_domain_with_private_dataset(
        as_user
    )

    # Consumer cannot read
    as_user.switch_user(consumer)
    denied = await as_user.get(f"/api/v1/datasets/{dataset['id']}")
    assert denied.status_code == 403

    req = await as_user.post(
        "/api/v1/access/requests",
        json={"dataset_id": dataset["id"], "message": "Need for analytics"},
    )
    assert req.status_code == 201
    request_id = req.json()["id"]

    # Owner accepts
    as_user.switch_user(CurrentUser(sub="owner-1", name="Owner"))
    accepted = await as_user.post(f"/api/v1/access/requests/{request_id}/accept")
    assert accepted.status_code == 200
    assert accepted.json()["status"] == "accepted"

    grants = await as_user.get(f"/api/v1/access/datasets/{dataset['id']}/grants")
    assert grants.status_code == 200
    assert any(g["grantee_sub"] == "consumer-1" for g in grants.json())

    # Consumer can read
    as_user.switch_user(consumer)
    ok = await as_user.get(f"/api/v1/datasets/{dataset['id']}")
    assert ok.status_code == 200
    assert ok.json()["id"] == dataset["id"]

    status = await as_user.get(f"/api/v1/access/datasets/{dataset['id']}/status")
    assert status.json()["has_access"] is True

    # Domain list filters by access
    listed = await as_user.get(f"/api/v1/domains/{domain['id']}/datasets")
    assert any(d["id"] == dataset["id"] for d in listed.json())


async def test_reference_product_and_api_asset(client):
    domain = (
        await client.post(
            "/api/v1/domains",
            json={"slug": "ref-data", "name": "Reference Data"},
        )
    ).json()
    ref = (
        await client.post(
            f"/api/v1/domains/{domain['id']}/reference-products",
            json={"slug": "country-codes", "name": "Country Codes"},
        )
    ).json()
    await client.post(
        f"/api/v1/domains/{domain['id']}/assets",
        json={
            "slug": "geo-api",
            "name": "Geo API",
            "asset_type": "api",
            "connection_meta": {"endpoint_url": "https://api.example/geo"},
        },
    )
    ds = await client.post(
        f"/api/v1/domains/{domain['id']}/datasets",
        json={
            "slug": "iso-countries",
            "title": "ISO Countries",
            "is_private": False,
            "status": "published",
            "reference_product_id": ref["id"],
        },
    )
    assert ds.status_code == 201
    catalog = await client.get("/api/v1/catalog/datasets")
    assert any(d["slug"] == "iso-countries" for d in catalog.json())
