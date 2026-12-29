# Remote sensing and Google Earth Engine

**Last verified:** 2026-10-25  
**Legend:** Verified / Partly verified / Seed-only / Unverified. This guide is methodological advice; institution-specific and legal claims require dated primary sources.

## Table of contents

- [Frame the question](#frame-the-question)
- [Processing workflow](#processing-workflow)
- [Classification and validation](#classification-and-validation)
- [Limits and responsible use](#limits-and-responsible-use)

## Frame the question

Remote sensing infers surface properties from sensor measurements. Google Earth Engine (GEE) provides a cloud platform for working with large Earth-observation collections. Neither a satellite index nor a classified image is ground truth. Define the phenomenon, spatial and temporal scale, sensor, expected error and independent validation source.

## Processing workflow

1. Select a sensor and product for the question; check pixel size, revisit interval, bands, processing level and licence.
2. Define the region and dates; inspect cloud, shadow, snow, haze, missing scenes and seasonal comparability.
3. Apply documented masks and compositing; retain the script, collection identifier and parameters.
4. Calculate indices or features only with named bands, units and interpretation limits.
5. For classification, separate training and validation data, use a sampling design, report class-wise metrics and inspect errors on the map.
6. Compare dates only after checking sensor and phenology differences; publish uncertainty and validation limits.

## Classification and validation

Report confusion matrix, producer's and user's accuracy (or equivalent recall/precision), sample design and class prevalence. Overall accuracy can hide poor performance in a rare class. Validation points must be independent of training and appropriate to the map's date and scale. Field observations, high-resolution imagery and administrative data each have their own positional and temporal errors.

## Limits and responsible use

Normalized Difference Vegetation Index (NDVI) is commonly written as (NIR - Red) / (NIR + Red), where NIR and Red are near-infrared and red reflectance. It indicates a spectral contrast associated with vegetation, not tree species, health or ecosystem function by itself. Built-up indices likewise require local interpretation.

Use GEE responsibly: cite datasets and scripts, respect terms, avoid exposing sensitive household locations and do not upload private data without authorization. For urban heat, land surface temperature is not pedestrian air temperature or thermal comfort. Pair it with calibrated ground observations and exposure context.

**Common mistakes:** comparing a cloudy single date with a seasonal composite; interpreting NDVI as canopy inventory; using a high-resolution basemap as label truth without date checks; confusing pixel count with population exposure.
