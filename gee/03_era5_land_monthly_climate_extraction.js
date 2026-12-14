// ============================================================================
// Script 03: ERA5-Land Monthly Reanalysis Extraction (1984-01 to 2026-11)
// Study Area: Alau Dam Reservoir ROI ([13.2150, 11.6540] to [13.3150, 11.7440])
// ============================================================================

var roi = ee.Geometry.Rectangle([13.2150, 11.6540, 13.3150, 11.7440]);

var era5 = ee.ImageCollection('ECMWF/ERA5_LAND/MONTHLY_AGGR')
  .filterBounds(roi)
  .filterDate('1984-01-01', '2026-12-01')
  .select([
    'total_precipitation_sum',
    'temperature_2m',
    'dewpoint_temperature_2m',
    'u_component_of_wind_10m',
    'v_component_of_wind_10m',
    'surface_net_solar_radiation_sum',
    'surface_solar_radiation_downwards_sum'
  ]);

var extractEra5 = function(img) {
  var date = ee.Date(img.get('system:time_start'));
  var stats = img.reduceRegion({
    reducer: ee.Reducer.mean(),
    geometry: roi,
    scale: 11132,
    maxPixels: 1e8
  });

  return ee.Feature(null, stats).set({
    'date': date.format('YYYY-MM-dd'),
    'year': date.get('year'),
    'month': date.get('month')
  });
};

var era5Table = era5.map(extractEra5);

Export.table.toDrive({
  collection: era5Table,
  description: 'Alau_Dam_ERA5_Land_Monthly_1984_2026',
  fileFormat: 'CSV'
});
