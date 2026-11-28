# Built-in Plugins Reference

This fork deploys one plugin, **Alaska Geoportal**, and it is the only one
in `plugins/`. The generic CKAN, ArcGIS Hub and Socrata plugins of upstream
OpenContext are not in this repo; they remain in
[CityOfBoston/OpenContext](https://github.com/CityOfBoston/OpenContext).

## Alaska Geoportal Plugin (`alaska_geoportal`)

Statewide access to the State of Alaska Geoportal (Alaska Geospatial
Office / DNR ArcGIS Online org `soa-dnr`). 14 read-only tools; the full
list with one-line descriptions is in the [README](../README.md#tools-14-all-read-only).

### Configuration

```yaml
plugins:
  alaska_geoportal:
    enabled: true
    portal_base_url: "https://soa-dnr.maps.arcgis.com/sharing/rest"
    org_id: "7HDiw78fcUiM2BWn"
    gallery_group_ids:                # ArcGIS group ids searched as a union
      - "a5055ea72899425c8cc4e01b32658a45"
      - "18028130a7a14132bd922bcd830f27c6"
      # ... see config-alaska-geoportal.yaml for the verified full list
    partner_orgs:                     # Alaska orgs also allowed (never federal)
      - org_id: "fX5IGselyy1TirdY"
        name: "Matanuska-Susitna Borough"
        hosts: ["maps.matsugov.us"]   # optional on-prem servers, exact match
    city_name: "State of Alaska"
    gallery_url: "https://gis.data.alaska.gov/search"
    timeout: 20                       # must stay below aws.lambda_timeout
```

`gallery_group_ids` entries must be 32-character hex ArcGIS group ids.
The verified org and group ids, and the reasoning for which groups are
included, are in [ALASKA_SOURCES.md](ALASKA_SOURCES.md).

### Behaviour worth knowing

- Items owned by `org_id` or by any `partner_orgs` entry are queryable;
  federal-partner layers in the catalog are listed by search but refused
  on query ([SECURITY.md](SECURITY.md)).
- Service URLs must be on an allowed org's ArcGIS Online tenant, on
  `*.alaska.gov` (DNR / DGGS / DEC / DCRA / ADF&G servers), or on a
  partner's declared `hosts`.
- Search results carry the publishing agency in brackets for partner
  layers.
- Web Mercator `Shape__Area` is corrected per feature by `cos²(lat)`;
  EPSG:3338 areas pass through as true square metres.
- Every query response carries data-freshness and coverage caveats; the
  coverage check is statewide and antimeridian-aware.
- WHERE clauses go through the shared validator in
  `arcgis_hub/where_validator.py`, in the opencontext-arcgis-hub package (keyword denylist, identifier check
  against the layer schema, `CAST(field AS <type>)` allowed).

### Example

```
find_gis_content(topic="forestry roads")
get_layer_schema(item_id="f3298e00f4fa40fdb0d443bb61dcfee3")
aggregate_by_polygon(source_item_id="f3298e00f4fa40fdb0d443bb61dcfee3",
                     aggregation_item_id="72868306fe0648d49cd653bcdf22ea0e",
                     group_by_field="NAME", sum_fields=["SegmentLengthMiles"])
```

`aggregate_by_polygon` reads at most 5,000 source features. This layer
has more (6,144 on 2026-11-28), so the call above returns partial rows
and says so; for one borough use `spatial_query_polygon` with
`filter_item_id` / `filter_where` instead.

## Custom Plugins

To serve a different source, write a custom plugin (one plugin per
deployment). See [Custom Plugins Guide](CUSTOM_PLUGINS.md) for instructions.

## Examples

`config-alaska-geoportal.yaml` is the complete, deployed configuration for
this fork; `config-example.yaml` is a short annotated version of it.
