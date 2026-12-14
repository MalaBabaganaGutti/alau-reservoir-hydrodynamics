// ============================================================================
// Script 02: Sentinel-1 C-Band SAR Monthly Composite Extraction (2017-2026)
// Study Area: Alau Dam Reservoir, Maiduguri, Borno State, Nigeria
// ============================================================================

var roi = ee.Geometry.Rectangle([13.2150, 11.6540, 13.3150, 11.7440]);
var waterThresholdDb = -16.0; // VV backscatter screening threshold (dB)

var s1Collection = ee.ImageCollection('COPERNICUS/S1_GRD')
  .filterBounds(roi)
  .filterDate('2017-01-01', '2027-01-01')
  .filter(ee.Filter.eq('instrumentMode', 'IW'))
  .filter(ee.Filter.listContains('transmitterReceiverPolarisation', 'VV'))
  .select('VV');

var years = ee.List.sequence(2017, 2026);
var months = ee.List.sequence(1, 12);

var monthlyFeatures = years.map(function(y) {
  return months.map(function(m) {
    var start = ee.Date.fromYMD(y, m, 1);
    var end = start.advance(1, 'month');
    var subset = s1Collection.filterDate(start, end);
    var count = subset.size();

    var medianComp = subset.median().focal_median(30, 'circle', 'meters');
    var waterMask = medianComp.lt(waterThresholdDb);

    var areaKm2 = ee.Algorithms.If(
      count.gt(0),
      ee.Image.pixelArea().updateMask(waterMask).reduceRegion({
        reducer: ee.Reducer.sum(),
        geometry: roi,
        scale: 10,
        maxPixels: 1e9
      }).getNumber('area').divide(1e6),
      null
    );

    return ee.Feature(null, {
      'date': start.format('YYYY-MM-dd'),
      'year': y,
      'month': m,
      's1_scene_count': count,
      's1_water_area_km2': areaKm2
    });
  });
}).flatten();

var s1Table = ee.FeatureCollection(monthlyFeatures);

Export.table.toDrive({
  collection: s1Table,
  description: 'Alau_Dam_Sentinel1_SAR_2017_2026',
  fileFormat: 'CSV'
});
