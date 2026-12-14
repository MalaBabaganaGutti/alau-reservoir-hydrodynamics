// ============================================================================
// Script 01: JRC Global Surface Water Monthly Extraction (1984-03 to 2021-12)
// Study Area: Alau Dam Reservoir, Maiduguri, Borno State, Nigeria
// ROI Bounds: [13.2150, 11.6540] to [13.3150, 11.7440] (108.96 km2)
// ============================================================================

var roi = ee.Geometry.Rectangle([13.2150, 11.6540, 13.3150, 11.7440]);
Map.centerObject(roi, 12);
Map.addLayer(roi, {color: 'red'}, 'Alau Dam Study ROI (108.96 km2)');

var jrcMonthly = ee.ImageCollection('JRC/GSW1_4/MonthlyHistory')
  .filterBounds(roi)
  .filterDate('1984-03-01', '2022-01-01');

var roiAreaKm2 = ee.Number(roi.area(1)).divide(1e6);

var extractMonthlyWater = function(img) {
  var date = ee.Date(img.get('system:time_start'));
  var year = date.get('year');
  var month = date.get('month');

  // JRC MonthlyHistory classes: 0 = No data, 1 = Not water, 2 = Water
  var validMask = img.gt(0);
  var waterMask = img.eq(2);

  var validArea = ee.Image.pixelArea().updateMask(validMask).reduceRegion({
    reducer: ee.Reducer.sum(),
    geometry: roi,
    scale: 30,
    maxPixels: 1e9
  }).getNumber('area').divide(1e6);

  var waterArea = ee.Image.pixelArea().updateMask(waterMask).reduceRegion({
    reducer: ee.Reducer.sum(),
    geometry: roi,
    scale: 30,
    maxPixels: 1e9
  }).getNumber('area').divide(1e6);

  var validObsPct = validArea.divide(roiAreaKm2).multiply(100);

  return ee.Feature(null, {
    'date': date.format('YYYY-MM-dd'),
    'year': year,
    'month': month,
    'valid_obs_pct': validObsPct,
    'water_area_km2': waterArea
  });
};

var jrcTable = jrcMonthly.map(extractMonthlyWater);
print('Sample JRC Feature:', jrcTable.first());

Export.table.toDrive({
  collection: jrcTable,
  description: 'Alau_Dam_JRC_Monthly_1984_2021',
  fileFormat: 'CSV'
});
