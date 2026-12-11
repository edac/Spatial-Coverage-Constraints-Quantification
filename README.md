This repository contains the supporting Python files for the paper:

# Quantifying Spatial Coverage Constraints on the Effective Temporal Resolution of Satellite Imagery

The workflow estimates the **minimum temporal coverage window (MTCW)**: the minimum number of consecutive days of imagery required to achieve complete (100%) coverage of an area of interest (AOI) in every temporal interval of a study period. It is demonstrated with PlanetScope imagery acquired over the Sevilleta National Wildlife Refuge in New Mexico, USA, in 2020: 12,276 images over a 366-day study period (January 1 to December 31, 2020) and an AOI of about 447,968 hectares. The same workflow can be applied to other study areas, years and constellations.

## Two coverage measures are supported:

- **General ground coverage:** the union of the valid-data footprints of all available images. A valid-data footprint excludes no-data areas, unlike a bounding box.

- **Clear-pixel ground coverage:** the same workflow applied to the clear-pixel mask (for PlanetScope, UDM2 Band 1), giving coverage free of UDM2-identified cloud, shadow, snow and haze. Clear-pixel filtering is one example of an image quality criterion; view angle, instrument or acquisition time could be applied in the same way.

## Temporal Window:

The temporal window (window size) is the number of consecutive days over which imagery is combined. Each window size is evaluated over a set of temporal intervals, defined by two methods:

- **Fixed-interval method:** consecutive, non-overlapping intervals (for example, with a four-day window, days 1–4, 5–8 and so on). A two-day window gives 183 intervals over 366 days, and an eight-day window gives 46.

- **Rolling-interval method:** overlapping intervals that advance the window by one day while keeping the window size constant (days 1–4, 2–5, 3–6 and so on). It evaluates every possible consecutive window, so it captures coverage that does not line up with fixed-interval boundaries.

In both methods, intervals are defined by their start dates within the study period. Intervals that start near the end of the study period are extended beyond it when needed to keep the full window size (for example, the last four-day interval runs from December 30, 2020, to January 2, 2021).
